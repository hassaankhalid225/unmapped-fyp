"""Export M1 to ONNX (+ dynamic int8 quantisation) for CPU serving, with a parity check.

    python -m unmapped_ml.ner.export --best artifacts/m1_ner/best --out artifacts/m1_ner
Produces <out>/onnx/{model.onnx, model.int8.onnx, tokenizer.json, ner_config.json}.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import numpy as np


def export_onnx(best_dir: Path, out_dir: Path, *, quantize: bool = True, opset: int = 17) -> dict:
    import torch

    from unmapped_ml.ner.model import SubwordLogits
    from unmapped_ml.ner.train import load

    model, tok = load(Path(best_dir))
    model.eval()
    wrapper = SubwordLogits(model).eval()
    dst = Path(out_dir) / "onnx"
    dst.mkdir(parents=True, exist_ok=True)
    sample = tok(["Malam Jabba se 20 min upar Zero Point gaye"], return_tensors="pt")
    onnx_path = dst / "model.onnx"
    export_kw = {
        "input_names": ["input_ids", "attention_mask"],
        "output_names": ["logits"],
        "dynamic_axes": {
            "input_ids": {0: "b", 1: "t"},
            "attention_mask": {0: "b", 1: "t"},
            "logits": {0: "b", 1: "t"},
        },
        "opset_version": opset,
    }
    try:
        torch.onnx.export(
            wrapper,
            (sample["input_ids"], sample["attention_mask"]),
            str(onnx_path),
            dynamo=False,
            **export_kw,
        )
    except TypeError:  # older torch without the `dynamo` flag
        torch.onnx.export(
            wrapper, (sample["input_ids"], sample["attention_mask"]), str(onnx_path), **export_kw
        )

    for name in ("ner_config.json", "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json"):
        if (Path(best_dir) / name).exists():
            shutil.copy(Path(best_dir) / name, dst / name)

    import onnxruntime as ort

    with torch.no_grad():
        ref = wrapper(sample["input_ids"], sample["attention_mask"]).numpy()
    feeds = {"input_ids": sample["input_ids"].numpy(), "attention_mask": sample["attention_mask"].numpy()}
    out = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"]).run(None, feeds)[0]
    info = {"onnx": str(onnx_path), "parity_max_abs_diff": float(np.abs(out - ref).max())}
    if quantize:
        from onnxruntime.quantization import QuantType, quantize_dynamic

        q_path = dst / "model.int8.onnx"
        quantize_dynamic(str(onnx_path), str(q_path), weight_type=QuantType.QInt8)
        q_out = ort.InferenceSession(str(q_path), providers=["CPUExecutionProvider"]).run(None, feeds)[0]
        info.update(
            onnx_int8=str(q_path),
            int8_argmax_agreement=float((q_out.argmax(-1) == ref.argmax(-1)).mean()),
            size_mb={"fp32": onnx_path.stat().st_size / 2**20, "int8": q_path.stat().st_size / 2**20},
        )
    (dst / "export_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(json.dumps(info, indent=2))
    return info


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--best", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-quantize", action="store_true")
    a = ap.parse_args()
    export_onnx(Path(a.best), Path(a.out), quantize=not a.no_quantize)


if __name__ == "__main__":
    main()
