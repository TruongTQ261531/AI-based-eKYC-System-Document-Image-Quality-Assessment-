"""Inventory local resources and optionally check author FTP control metadata."""
import argparse
import ftplib
from importlib.metadata import version
import json
from pathlib import Path
import shutil

from ekyc.config import Settings
from research.g13_acquire import LICENSE_SHA, README_SHA
from research.neural_baseline import MODEL_SHA
from research.recovery_assets import LATIN_SHA, WHEEL_SHA
from .qualification import ASSETS, HERE, PANELS, ROOT, WEIGHTS, digest, records
from .run_modular import LOCAL, MRZ


AUTHOR = "smartengines.com"
ARCHIVES = {"photo.tar": 4002467840, "scan_upright.tar": 1149143040, "templates.tar": 863293440}


def ftp_metadata():
    # SIZE and REST are control messages. No transfer command is issued.
    try:
        with ftplib.FTP(AUTHOR, timeout=12) as ftp:
            ftp.login()
            ftp.voidcmd("TYPE I")
            sizes = {name: ftp.size("/midv-2020/dataset/" + name) for name in ARCHIVES}
            restart = ftp.sendcmd("REST 0").startswith("350")
        return {"status": "VERIFIED" if sizes == ARCHIVES and restart else "MISMATCH",
                "host": AUTHOR, "sizes_bytes": sizes, "restart_accepted": restart, "archive_payload_bytes": 0}
    except (OSError, ftplib.Error) as exc:
        return {"status": "UNVERIFIED", "host": AUTHOR, "error_type": type(exc).__name__,
                "error": str(exc), "archive_payload_bytes": 0}


def inspect(probe=False):
    archived = json.loads((HERE / "g13_11_lineage_aggregate.json").read_bytes())
    panel_counts = {}
    total = 0
    for panel, (_, rapid, count, _) in PANELS.items():
        captures = records(panel)
        sizes = [Path(c["image_path"]).stat().st_size for c in captures]
        present = sum(1 for i in range(count) if (rapid / f"{i:03d}_predicted.json").is_file()
                      and (ROOT / "pp-v6-medium" / panel / f"{i:03d}.json").is_file())
        panel_counts[panel] = {"physical_ids": count // 2, "image_files": len(sizes),
                              "image_bytes": sum(sizes), "paired_reader_cache_count": present}
        total += sum(sizes)
    upstream = Path("research/cache/upstream")
    historical_files = json.loads((PANELS["dev30"][1] / "run.json").read_bytes())["files"]
    ckpt = Settings().quality_model
    pinned = {
        upstream / "rapidocr-1.4.4.whl": WHEEL_SHA,
        upstream / "latin_PP-OCRv5_rec_mobile.onnx": LATIN_SHA,
        Path("research/cache/docaligner/fastvit_sa24.onnx"): MODEL_SHA,
        ckpt: historical_files[ckpt.name],
        **{ASSETS / name: h for name, h in WEIGHTS.items()},
    }
    artifacts = {}
    for p, h in pinned.items():
        present = p.is_file()
        artifacts[p.name] = {"pinned_sha256": h, "verified": present and digest(p) == h,
                             "bytes": p.stat().st_size if present else None}
    source = LOCAL.parent / "d10_20261123"
    receipts = {key: digest(source / ("ftp-midv2020-" + key + ".txt")) == value
                for key, value in (("license", LICENSE_SHA), ("readme", README_SHA))}
    search = (Path("research/data"), LOCAL.parent)
    full = {name: sum(1 for root in search for p in root.rglob(name) if p.stat().st_size == size)
            for name, size in ARCHIVES.items()}
    prefixes = (Path("research/data/midv2020/head.bin"), Path("research/data/midv2020/template_head.bin"),
                LOCAL / "scan_head.bin")
    return {
        "cached_panels": panel_counts,
        "development_capture_bytes": total,
        "free_disk_bytes_at_check": shutil.disk_usage(Path.cwd()).free,
        "full_archives_in_checked_cache_roots": full,
        "annotation_prefix_bytes": {"photo": prefixes[0].stat().st_size, "template": prefixes[1].stat().st_size,
                                    "scan": prefixes[2].stat().st_size},
        "author_archive_sizes_bytes_previously_verified": ARCHIVES,
        "source_entitlement_receipts_match_pins": receipts,
        "installed_versions": {**{p: version(p) for p in ("onnxruntime", "numpy", "scipy")},
                               "rapidocr_archive": "1.4.4",
                               "mrz": json.loads((MRZ / "package.json").read_bytes())["version"]},
        "assets": artifacts,
        "prior_exposed_ids": archived["exhaustive_exposed_ids_excluding_dev_panel"],
        "prospective_ids": archived["remaining_untouched_candidates"],
        "prospective_ids_roster_hash": archived["remaining_untouched_sha256"],
        "prospective_presence_note": "Full prospective image availability is unverified. Development images are local.",
        "acquisition_reuse": ["acquire_dev_panel.py", "../../g13_acquire.py"],
        "ftp_control_metadata": ftp_metadata() if probe else {"status": "SKIPPED", "archive_payload_bytes": 0},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe-ftp", action="store_true")
    print(json.dumps(inspect(parser.parse_args().probe_ftp), indent=2, sort_keys=True))
