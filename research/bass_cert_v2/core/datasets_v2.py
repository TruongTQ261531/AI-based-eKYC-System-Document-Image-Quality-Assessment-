"""License-Hygienic, Zero-Leakage Dataset Loaders for BASS-Cert V2 (All 5 Axes).

Clean-license corpus boundaries:
  - Axis 1 (Primary eKYC): MIDV-500 (CC-BY/PD) + MIDV-2019 (CC-BY/PD) + MIDV-2020 (CC-BY-SA-2.5, local only).
  - Axis 1 (External Transfer 1 - Receipts): CORD-v2 (naver-clova-ix/cord-v2, CC-BY-4.0).
  - Axis 1 & 2 (External Transfer 2 - Forms & Non-Latin ZH/JA):
      FUNSD (nielsr/funsd, Non-Commercial Research local only),
      XFUND (doc-analysis/XFUND, CC-BY-NC-SA-4.0 local only).
  - STRICTLY EXCLUDED (HOLD): SROIE, WildReceipt, MC-OCR 2021, BID.

Split discipline: 0% overlap on (doc_id, clip_id, template_id, vendor_id) across dev/cal/confirmation.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import re
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

from .contracts import classify_field_structure, normalize_field_text
from .sd_vgs import estimate_char_height

CACHE_ROOT = Path(os.environ.get("BASS_CERT_CACHE_DIR", str(Path.home() / ".cache" / "bass_cert_v2")))
os.environ.setdefault("HF_HOME", str(CACHE_ROOT / "huggingface"))
os.environ.setdefault("HF_DATASETS_CACHE", str(CACHE_ROOT / "huggingface" / "datasets"))


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _pil_to_bgr(pil_img) -> np.ndarray:
    if isinstance(pil_img, dict) and pil_img.get("bytes"):
        from PIL import Image
        pil_img = Image.open(io.BytesIO(pil_img["bytes"]))
    arr = np.asarray(pil_img.convert("RGB"), dtype=np.uint8)
    return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)


def load_midv2020_split(
    repo_root: Path,
    split_name: str = "confirmation",
    max_docs_per_type: Optional[int] = None,
) -> Tuple[List[Dict[str, Any]], List[np.ndarray]]:
    """Load MIDV-2020 real paired captures with explicit `author_key` labels across 10 doc types.

    Template-disjoint split across the 10 MIDV-2020 document types:
      - dev (3 types):          alb_id, esp_id, svk_id
      - cal (2 types):          est_id, fin_id
      - confirmation (5 types): aze_passport, grc_passport, lva_passport, rus_internalpassport, srb_passport
    Guarantees 0% overlap on doc_id, clip_id, template_id, AND vendor_id!
    """
    type_splits = {
        "dev": {"alb_id", "esp_id", "svk_id"},
        "cal": {"est_id", "fin_id"},
        "confirmation": {"aze_passport", "grc_passport", "lva_passport", "rus_internalpassport", "srb_passport"},
    }
    if split_name not in type_splits:
        raise ValueError(f"Unknown split_name: {split_name}")
    allowed = type_splits[split_name]

    roster_p = repo_root / "research/evidence_contract/local/g13/confirmatory/roster.json"
    roster = json.loads(roster_p.read_text(encoding="utf-8"))
    cap_dir = repo_root / "research/evidence_contract/local/g13/confirmatory/captures"

    records: List[Dict[str, Any]] = []
    crops: List[np.ndarray] = []
    seen_per_type: Dict[str, int] = {}

    for entry in roster:
        dtype = entry.get("document_type", "")
        if dtype not in allowed:
            continue
        if max_docs_per_type is not None and seen_per_type.get(dtype, 0) >= max_docs_per_type:
            continue

        rel = entry.get("image_path", "")
        # Resolve exact repo-relative path FIRST (never match by filename alone, e.g. '42.jpg' collides across countries!)
        img_p = repo_root / rel
        if not img_p.exists():
            img_p = cap_dir / rel
        if not img_p.exists():
            continue
        img = cv2.imread(str(img_p), cv2.IMREAD_COLOR)
        if img is None:
            continue
        seen_per_type[dtype] = seen_per_type.get(dtype, 0) + 1
        H, W = img.shape[:2]
        pid = str(entry.get("physical_document_id", f"{dtype}_{seen_per_type[dtype]}"))
        cap_cond = str(entry.get("capture_condition") or entry.get("capture_modality") or "photo")
        doc_id = f"m20_{pid}_{cap_cond}_{seen_per_type[dtype]}"

        for fi, fld in enumerate(entry.get("fields", [])):
            akey = str(fld.get("author_key", f"f{fi}"))
            val = normalize_field_text(fld.get("value", ""))
            if len(val) < 2 or len(val) > 48:
                continue
            quad = fld.get("quad")
            if not quad or len(quad) < 4:
                continue
            pts = np.asarray(quad, dtype=np.float32)
            x0, y0 = float(pts[:, 0].min()), float(pts[:, 1].min())
            x1, y1 = float(pts[:, 0].max()), float(pts[:, 1].max())
            bh = max(4.0, y1 - y0)
            pad = 0.14 * bh
            ix0, iy0 = max(0, int(x0 - pad)), max(0, int(y0 - pad))
            ix1, iy1 = min(W, int(x1 + pad)), min(H, int(y1 + pad))
            if ix1 - ix0 < 10 or iy1 - iy0 < 8:
                continue
            crop = img[iy0:iy1, ix0:ix1].copy()
            s_slice, c_type = classify_field_structure(akey)
            stratum = "critical_id" if s_slice in ("checksum_invariant", "structured_no_checksum") else "auxiliary_free_text"
            records.append({
                "idx": len(records),
                "dataset": "midv2020",
                "split": split_name,
                "doc_id": doc_id,
                "clip_id": f"m20_{pid}",
                "template_id": f"m20_{dtype}",
                "vendor_id": f"m20_{dtype}",
                "language": "cyrillic" if dtype in ("rus_internalpassport", "srb_passport") else ("greek" if dtype == "grc_passport" else "latin"),
                "quality_label": cap_cond,
                "field_id": f"{doc_id}__{akey}_{fi}",
                "field_key": akey,
                "gt_text": val,
                "structure_slice": s_slice,
                "contract_type": c_type,
                "stratum": stratum,
                "h_char": round(float(estimate_char_height(crop)), 2),
                "crop_h": int(crop.shape[0]),
                "crop_w": int(crop.shape[1]),
            })
            crops.append(crop)

    return records, crops


def load_cord_v2_split(
    hf_split: str = "test",
    max_docs: int = 100,
    max_fields_per_doc: int = 14,
) -> Tuple[List[Dict[str, Any]], List[np.ndarray]]:
    """Load CORD-v2 (CC-BY-4.0) receipts via HuggingFace `naver-clova-ix/cord-v2`.

    Official splits (`train`, `validation`, `test`) are strictly document-disjoint.
    Maps:
      - monetary `total_price` / `subtotal` / `cashprice` / `tax_price` / `price` -> `structured_no_checksum` (`amount_total`, no cryptographic checksum)
      - `menu.nm` / `total.total_etc` / `total.menuqty_cnt` -> `free_text` (Axis-5 free-text transfer test!)
    """
    from datasets import load_dataset

    pq_dir = CACHE_ROOT / "datasets" / "parquet"
    pq_map = {
        "test": pq_dir / "cord_v2_test.parquet",
        "validation": pq_dir / "cord_v2_validation.parquet",
    }
    local_pq = pq_map.get(hf_split)
    if local_pq is not None and local_pq.exists() and local_pq.stat().st_size > 1_000_000:
        ds = load_dataset("parquet", data_files=str(local_pq), split="train")
    else:
        ds = load_dataset("naver-clova-ix/cord-v2", split=hf_split)
    records: List[Dict[str, Any]] = []
    crops: List[np.ndarray] = []

    n_take = min(len(ds), max_docs)
    for di in range(n_take):
        item = ds[di]
        img = _pil_to_bgr(item["image"])
        H, W = img.shape[:2]
        gt_obj = json.loads(item["ground_truth"])
        valid_lines = gt_obj.get("valid_line", [])
        doc_id = f"cord_{hf_split}_{di:04d}"

        added = 0
        for li, line in enumerate(valid_lines):
            if added >= max_fields_per_doc:
                break
            cat = str(line.get("category", "other"))
            words = line.get("words", [])
            if not words:
                continue
            txt = normalize_field_text(" ".join(str(w.get("text", "")) for w in words))
            if len(txt) < 2 or len(txt) > 48:
                continue
            xs, ys = [], []
            for w in words:
                q = w.get("quad", {})
                for k in ("x1", "x2", "x3", "x4"):
                    if k in q:
                        xs.append(float(q[k]))
                for k in ("y1", "y2", "y3", "y4"):
                    if k in q:
                        ys.append(float(q[k]))
            if not xs or not ys:
                continue
            x0, x1 = min(xs), max(xs)
            y0, y1 = min(ys), max(ys)
            bh = max(4.0, y1 - y0)
            pad = 0.14 * bh
            ix0, iy0 = max(0, int(x0 - pad)), max(0, int(y0 - pad))
            ix1, iy1 = min(W, int(x1 + pad)), min(H, int(y1 + pad))
            if ix1 - ix0 < 10 or iy1 - iy0 < 8:
                continue
            crop = img[iy0:iy1, ix0:ix1].copy()
            s_slice, c_type = classify_field_structure(cat)
            stratum = "critical_id" if s_slice in ("checksum_invariant", "structured_no_checksum") else "auxiliary_free_text"
            records.append({
                "idx": len(records),
                "dataset": "cord_v2",
                "split": hf_split,
                "doc_id": doc_id,
                "clip_id": doc_id,
                "template_id": f"cord_receipt_{di:04d}",
                "vendor_id": f"cord_receipt_{di:04d}",
                "language": "latin_id",
                "quality_label": "real_receipt",
                "field_id": f"{doc_id}__{cat}_{li}",
                "field_key": cat,
                "gt_text": txt,
                "structure_slice": s_slice,
                "contract_type": c_type,
                "stratum": stratum,
                "h_char": round(float(estimate_char_height(crop)), 2),
                "crop_h": int(crop.shape[0]),
                "crop_w": int(crop.shape[1]),
            })
            crops.append(crop)
            added += 1

    return records, crops


def load_funsd_split(
    hf_split: str = "test",
    max_docs: int = 50,
    max_fields_per_doc: int = 16,
) -> Tuple[List[Dict[str, Any]], List[np.ndarray]]:
    """Load FUNSD (Non-Commercial Research local only) scanned English forms via `nielsr/funsd`."""
    from datasets import load_dataset

    local_pq = CACHE_ROOT / "datasets" / "parquet" / f"funsd_{hf_split}.parquet"
    if local_pq.exists() and local_pq.stat().st_size > 500_000:
        ds = load_dataset("parquet", data_files=str(local_pq), split="train")
    else:
        ds = load_dataset("nielsr/funsd", split=hf_split)
    records: List[Dict[str, Any]] = []
    crops: List[np.ndarray] = []

    n_take = min(len(ds), max_docs)
    for di in range(n_take):
        item = ds[di]
        img = _pil_to_bgr(item["image"])
        H, W = img.shape[:2]
        words = item.get("words", [])
        bboxes = item.get("bboxes", [])
        doc_id = f"funsd_{hf_split}_{item.get('id', di)}"

        added = 0
        for wi, (wtxt, box) in enumerate(zip(words, bboxes)):
            if added >= max_fields_per_doc:
                break
            txt = normalize_field_text(wtxt)
            if len(txt) < 3 or len(txt) > 36:
                continue
            # FUNSD bboxes in nielsr/funsd are normalized 0..1000
            x0, y0, x1, y1 = [float(v) for v in box]
            px0, py0 = int(x0 * W / 1000.0), int(y0 * H / 1000.0)
            px1, py1 = int(x1 * W / 1000.0), int(y1 * H / 1000.0)
            bh = max(4.0, float(py1 - py0))
            pad = int(0.14 * bh)
            ix0, iy0 = max(0, px0 - pad), max(0, py0 - pad)
            ix1, iy1 = min(W, px1 + pad), min(H, py1 + pad)
            if ix1 - ix0 < 12 or iy1 - iy0 < 8:
                continue
            crop = img[iy0:iy1, ix0:ix1].copy()
            # Infer static schema (dates/numeric IDs vs free text)
            from .contracts import validate_calendar_date, validate_numeric_id
            if validate_calendar_date(txt):
                s_slice, c_type = ("structured_no_checksum", "date")
            elif validate_numeric_id(txt, min_digits=5):
                s_slice, c_type = ("structured_no_checksum", "numeric_id")
            else:
                s_slice, c_type = ("free_text", "free_text")
            stratum = "critical_id" if s_slice != "free_text" else "auxiliary_free_text"
            records.append({
                "idx": len(records),
                "dataset": "funsd",
                "split": hf_split,
                "doc_id": doc_id,
                "clip_id": doc_id,
                "template_id": doc_id,
                "vendor_id": doc_id,
                "language": "en_latin",
                "quality_label": "scanned_form",
                "field_id": f"{doc_id}__w{wi}",
                "field_key": f"form_word_{c_type}",
                "gt_text": txt,
                "structure_slice": s_slice,
                "contract_type": c_type,
                "stratum": stratum,
                "h_char": round(float(estimate_char_height(crop)), 2),
                "crop_h": int(crop.shape[0]),
                "crop_w": int(crop.shape[1]),
            })
            crops.append(crop)
            added += 1

    return records, crops


def load_xfund_nonlatin_split(
    lang: str = "zh",
    split_name: str = "val",
    max_docs: int = 40,
    max_fields_per_doc: int = 12,
) -> Tuple[List[Dict[str, Any]], List[np.ndarray]]:
    """Download & load XFUND official GitHub release (CC-BY-NC-SA-4.0, local research only) for ZH/JA non-Latin axis."""
    xf_dir = CACHE_ROOT / "datasets" / "xfund" / lang
    xf_dir.mkdir(parents=True, exist_ok=True)
    ann_file = xf_dir / f"{lang}.{split_name}.json"
    img_zip = xf_dir / f"{lang}.{split_name}.zip"

    base_url = "https://github.com/doc-analysis/XFUND/releases/download/v1.0"
    if not ann_file.exists():
        urllib.request.urlretrieve(f"{base_url}/{lang}.{split_name}.json", str(ann_file))
    if not img_zip.exists():
        urllib.request.urlretrieve(f"{base_url}/{lang}.{split_name}.zip", str(img_zip))

    ann = json.loads(ann_file.read_text(encoding="utf-8"))
    docs = ann.get("documents", [])
    records: List[Dict[str, Any]] = []
    crops: List[np.ndarray] = []

    with zipfile.ZipFile(img_zip, "r") as zf:
        z_names = {Path(n).name: n for n in zf.namelist()}
        for di, doc in enumerate(docs[:max_docs]):
            fname = Path(doc["img"]["fname"]).name
            zkey = z_names.get(fname)
            if not zkey:
                continue
            raw_bytes = zf.read(zkey)
            arr = np.frombuffer(raw_bytes, dtype=np.uint8)
            img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            if img is None:
                continue
            H, W = img.shape[:2]
            doc_id = f"xfund_{lang}_{split_name}_{doc.get('id', di)}"
            added = 0
            for item in doc.get("document", []):
                if added >= max_fields_per_doc:
                    break
                txt = normalize_field_text(item.get("text", ""), preserve_case=False)
                if len(txt) < 2 or len(txt) > 36:
                    continue
                box = item.get("box", [])
                if len(box) != 4:
                    continue
                x0, y0, x1, y1 = [int(v) for v in box]
                bh = max(4.0, float(y1 - y0))
                pad = int(0.14 * bh)
                ix0, iy0 = max(0, x0 - pad), max(0, y0 - pad)
                ix1, iy1 = min(W, x1 + pad), min(H, y1 + pad)
                if ix1 - ix0 < 12 or iy1 - iy0 < 10:
                    continue
                crop = img[iy0:iy1, ix0:ix1].copy()
                records.append({
                    "idx": len(records),
                    "dataset": f"xfund_{lang}",
                    "split": split_name,
                    "doc_id": doc_id,
                    "clip_id": doc_id,
                    "template_id": doc_id,
                    "vendor_id": doc_id,
                    "language": lang,
                    "quality_label": "multilingual_form",
                    "field_id": f"{doc_id}__it{item.get('id', added)}",
                    "field_key": str(item.get("label", "other")),
                    "gt_text": txt,
                    "structure_slice": "free_text",
                    "contract_type": "free_text",
                    "stratum": "auxiliary_free_text",
                    "h_char": round(float(estimate_char_height(crop)), 2),
                    "crop_h": int(crop.shape[0]),
                    "crop_w": int(crop.shape[1]),
                })
                crops.append(crop)
                added += 1

    return records, crops
