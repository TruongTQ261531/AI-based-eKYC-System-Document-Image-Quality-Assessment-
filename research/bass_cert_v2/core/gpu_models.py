"""GPU/CPU Batched OCR & VLM Model Wrappers for Transition Classes T1-T4 (BASS-Cert V2).

All checkpoints are strictly license-audited (Apache-2.0 / MIT):
  - T1 (Version Upgrade):      PP-OCRv4 -> PP-OCRv5 -> PP-OCRv6 (Apache-2.0, local ONNX)
  - T2 (Cross-Architecture):   CRNN -> PARSeq (baudm/parseq, Apache-2.0);
                               PP-OCRv5 -> TrOCR-base-printed (MIT);
                               EasyOCR (ResNet+BiLSTM) -> PP-OCRv5 / PARSeq
  - T3 (OCR -> VLM):           PP-OCRv5 -> PaddleOCR-VL 0.9B (Apache-2.0)
  - T4 (Compression/Quant):    PARSeq -> PARSeq-tiny (Apache-2.0);
                               TrOCR-base FP16 -> Dynamic INT8

Includes standardized warm-up, torch.cuda.synchronize(), and peak VRAM telemetry for Gate G-J1.
"""
from __future__ import annotations

import hashlib
import math
import os
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image

from .contracts import normalize_field_text

# Route all heavy model caches outside Git (configurable via BASS_CERT_CACHE_DIR)
DEFAULT_CACHE_ROOT = Path(os.environ.get("BASS_CERT_CACHE_DIR", str(Path.home() / ".cache" / "bass_cert_v2")))
os.environ.setdefault("HF_HOME", str(DEFAULT_CACHE_ROOT / "huggingface"))
os.environ.setdefault("TORCH_HOME", str(DEFAULT_CACHE_ROOT / "torch"))


def _bgr_to_pil_rgb(crop: np.ndarray) -> Image.Image:
    if crop.ndim == 2:
        rgb = cv2.cvtColor(crop, cv2.COLOR_GRAY2RGB)
    else:
        rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
    return Image.fromarray(rgb)


def _model_param_sha256(model) -> str:
    """Deterministic fingerprint of a loaded PyTorch model checkpoint (architecture + sampled tensors)."""
    h = hashlib.sha256()
    h.update(type(model).__name__.encode("utf-8"))
    for name, p in sorted(model.state_dict().items()):
        h.update(name.encode("utf-8"))
        if not hasattr(p, "shape"):
            h.update(str(type(p).__name__).encode("utf-8"))
            continue
        h.update(str(tuple(p.shape)).encode("utf-8"))
        arr = p.dequantize().detach().float().cpu().reshape(-1) if getattr(p, "is_quantized", False) else p.detach().float().cpu().reshape(-1)
        if arr.numel() > 0:
            # Fingerprint first 16, middle 16, last 16 values for fast deterministic hash
            n = arr.numel()
            idxs = sorted({0, n // 2, max(0, n - 1)} | set(range(min(16, n))))
            h.update(arr[idxs].numpy().tobytes())
    return h.hexdigest()


class GPURecognizerWrapper:
    """Uniform batched interface returning (pred_text, confidence) + exact wall-clock & VRAM stats."""

    def __init__(
        self,
        name: str,
        license_spdx: str,
        transition_class: str,
        fn: Callable[[List[np.ndarray]], List[Tuple[str, float]]],
        checkpoint_sha256: str,
        device: str,
    ):
        self.name = name
        self.license_spdx = license_spdx
        self.transition_class = transition_class
        self._fn = fn
        self.checkpoint_sha256 = checkpoint_sha256
        self.device = device

    def predict_batch(self, crops: List[np.ndarray]) -> List[Tuple[str, float]]:
        return self._fn(crops)

    def benchmark_batch(self, crops: List[np.ndarray], warmup: int = 8) -> Dict[str, Any]:
        """Standardized iso-compute benchmark with warm-up, CUDA sync, and peak VRAM tracking."""
        import torch
        use_cuda = self.device.startswith("cuda") and torch.cuda.is_available()
        if crops:
            w_crops = crops[: min(warmup, len(crops))]
            _ = self._fn(w_crops)
            if use_cuda:
                torch.cuda.synchronize()
                torch.cuda.reset_peak_memory_stats()

        t0 = time.perf_counter()
        outs = self._fn(crops)
        if use_cuda:
            torch.cuda.synchronize()
        dt = time.perf_counter() - t0
        peak_vram_mb = float(torch.cuda.max_memory_allocated() / (1024 ** 2)) if use_cuda else 0.0
        n = max(1, len(crops))
        return {
            "model": self.name,
            "device": self.device,
            "n_crops": len(crops),
            "total_wall_sec": round(dt, 4),
            "ms_per_crop": round(1000.0 * dt / n, 3),
            "throughput_crops_per_sec": round(len(crops) / max(dt, 1e-6), 2),
            "peak_vram_mb": round(peak_vram_mb, 2),
            "outputs": outs,
        }


def load_parseq_family(variant: str = "parseq", device: str = "cuda", batch_size: int = 64) -> GPURecognizerWrapper:
    """Load baudm/parseq hub models: 'crnn', 'parseq', 'parseq_tiny', 'abinet' (Apache-2.0)."""
    import torch
    from torchvision import transforms as T

    dev = device if (device.startswith("cuda") and torch.cuda.is_available()) else "cpu"
    model = torch.hub.load("baudm/parseq", variant, pretrained=True, trust_repo=True).eval().to(dev)
    img_size = tuple(model.hparams.img_size)
    tf = T.Compose([
        T.Resize(img_size, T.InterpolationMode.BICUBIC),
        T.ToTensor(),
        T.Normalize(0.5, 0.5),
    ])
    ckpt_sha = _model_param_sha256(model)

    @torch.inference_mode()
    def fn(crops: List[np.ndarray]) -> List[Tuple[str, float]]:
        if not crops:
            return []
        out: List[Tuple[str, float]] = []
        for s in range(0, len(crops), batch_size):
            chunk = crops[s: s + batch_size]
            batch = torch.stack([tf(_bgr_to_pil_rgb(c)) for c in chunk], dim=0).to(dev)
            logits = model(batch)
            probs = logits.softmax(-1)
            labels, confs = model.tokenizer.decode(probs)
            for lbl, cf_t in zip(labels, confs):
                # Sequence word confidence = geometric mean (product^(1/L)) or mean of token probs
                c_arr = cf_t.detach().float().cpu().numpy()
                if c_arr.size > 0:
                    # Exclude EOS token if longer than label
                    use = c_arr[: max(1, len(lbl))]
                    conf_val = float(np.mean(use))
                else:
                    conf_val = 0.0
                out.append((normalize_field_text(lbl), conf_val if math.isfinite(conf_val) else 0.0))
        return out

    t_cls = "T4_Compression" if "tiny" in variant else "T2_CrossArch"
    return GPURecognizerWrapper(
        name=f"parseq_{variant}",
        license_spdx="Apache-2.0",
        transition_class=t_cls,
        fn=fn,
        checkpoint_sha256=ckpt_sha,
        device=dev,
    )


def load_trocr_printed(quantized_int8: bool = False, device: str = "cuda", batch_size: int = 24, max_new_tokens: int = 32) -> GPURecognizerWrapper:
    """Load microsoft/trocr-base-printed (MIT) in FP16 GPU or Dynamic INT8 CPU (T2 / T4)."""
    import torch
    from transformers import TrOCRProcessor, VisionEncoderDecoderModel

    model_id = "microsoft/trocr-base-printed"
    processor = TrOCRProcessor.from_pretrained(model_id)
    if quantized_int8:
        dev = "cpu"
        model = VisionEncoderDecoderModel.from_pretrained(model_id).eval()
        model = torch.ao.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)
        name = "trocr_base_printed_int8"
        t_cls = "T4_Quantization"
        bs = min(batch_size, 8)
    else:
        dev = device if (device.startswith("cuda") and torch.cuda.is_available()) else "cpu"
        dtype = torch.float16 if dev.startswith("cuda") else torch.float32
        model = VisionEncoderDecoderModel.from_pretrained(model_id, torch_dtype=dtype).eval().to(dev)
        name = "trocr_base_printed_fp16" if dev.startswith("cuda") else "trocr_base_printed_fp32"
        t_cls = "T2_CrossArch"
        bs = batch_size

    ckpt_sha = _model_param_sha256(model)

    @torch.inference_mode()
    def fn(crops: List[np.ndarray]) -> List[Tuple[str, float]]:
        if not crops:
            return []
        out: List[Tuple[str, float]] = []
        for s in range(0, len(crops), bs):
            chunk = [_bgr_to_pil_rgb(c) for c in crops[s: s + bs]]
            px = processor(images=chunk, return_tensors="pt").pixel_values
            if dev.startswith("cuda"):
                px = px.to(dev, dtype=torch.float16)
            else:
                px = px.to(dev)
            gen = model.generate(
                px,
                max_new_tokens=max_new_tokens,
                return_dict_in_generate=True,
                output_scores=True,
            )
            texts = processor.batch_decode(gen.sequences, skip_special_tokens=True)
            # Compute mean max-token softmax confidence across generated tokens
            if gen.scores:
                step_max = torch.stack([sc.float().softmax(-1).max(dim=-1).values for sc in gen.scores], dim=1)
                confs = step_max.mean(dim=1).detach().cpu().tolist()
            else:
                confs = [0.0] * len(texts)
            for txt, cf in zip(texts, confs):
                out.append((normalize_field_text(txt), float(cf) if math.isfinite(float(cf)) else 0.0))
        return out

    return GPURecognizerWrapper(
        name=name,
        license_spdx="MIT",
        transition_class=t_cls,
        fn=fn,
        checkpoint_sha256=ckpt_sha,
        device=dev,
    )


def load_paddleocr_vl(device: str = "cuda", max_new_tokens: int = 48) -> GPURecognizerWrapper:
    """Load PaddlePaddle/PaddleOCR-VL (0.9B, Apache-2.0) on RTX 3050 6GB GPU in BF16/FP16 (T3 OCR->VLM)."""
    import torch
    from transformers import AutoModelForCausalLM, AutoProcessor

    model_id = "PaddlePaddle/PaddleOCR-VL"
    dev = device if (device.startswith("cuda") and torch.cuda.is_available()) else "cpu"
    dtype = torch.bfloat16 if (dev.startswith("cuda") and torch.cuda.is_bf16_supported()) else (torch.float16 if dev.startswith("cuda") else torch.float32)

    processor = AutoProcessor.from_pretrained(model_id, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        trust_remote_code=True,
        torch_dtype=dtype,
    ).eval().to(dev)
    ckpt_sha = _model_param_sha256(model)

    @torch.inference_mode()
    def fn(crops: List[np.ndarray]) -> List[Tuple[str, float]]:
        if not crops:
            return []
        out: List[Tuple[str, float]] = []
        for c in crops:
            pil = _bgr_to_pil_rgb(c)
            # Pad very tiny crops cleanly so VLM vision patch encoder never errors
            if pil.width < 28 or pil.height < 28:
                pil = pil.resize((max(28, pil.width * 2), max(28, pil.height * 2)), Image.BICUBIC)
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "image", "image": pil},
                        {"type": "text", "text": "OCR:"},
                    ],
                }
            ]
            inputs = processor.apply_chat_template(
                messages,
                tokenize=True,
                add_generation_prompt=True,
                return_dict=True,
                return_tensors="pt",
            ).to(dev)
            in_len = inputs["input_ids"].shape[1]
            gen = model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                return_dict_in_generate=True,
                output_scores=True,
            )
            new_tokens = gen.sequences[0][in_len:]
            txt = processor.decode(new_tokens, skip_special_tokens=True).strip()
            if gen.scores:
                step_max = [float(sc[0].float().softmax(-1).max().item()) for sc in gen.scores]
                cf = float(np.mean(step_max)) if step_max else 0.0
            else:
                cf = 0.0
            out.append((normalize_field_text(txt), cf if math.isfinite(cf) else 0.0))
        return out

    return GPURecognizerWrapper(
        name="paddleocr_vl_0_9b",
        license_spdx="Apache-2.0",
        transition_class="T3_OCR_to_VLM",
        fn=fn,
        checkpoint_sha256=ckpt_sha,
        device=dev,
    )
