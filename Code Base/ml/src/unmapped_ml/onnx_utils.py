"""Shared ONNX helpers for the transformer models (M1, M2)."""

from __future__ import annotations

from pathlib import Path


def quantize_embeddings(src: Path, dst: Path) -> None:
    """int8 for the embedding table only (~1.06 GB -> ~0.5 GB for XLM-R base).

    Quantising the MatMul layers too gives 265 MB, but on real text M1 then lost about
    15% of its spans, while the synthetic test set hid the loss (F1 0.999).
    """
    from onnxruntime.quantization import QuantType, quantize_dynamic

    quantize_dynamic(str(src), str(dst), weight_type=QuantType.QInt8, op_types_to_quantize=["Gather"])
