"""M1 serving: ONNX Runtime + `tokenizers` + NumPy Viterbi (no PyTorch needed).

Falls back to the labelling-function extractor when no trained artifact exists, so
the discovery pipeline always runs. Every result carries `model_version`.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

from unmapped_ml.geocode.gazetteer import Gazetteer
from unmapped_ml.ner.bio import Span, tags_to_char_spans
from unmapped_ml.ner.crf import viterbi_numpy
from unmapped_ml.ner.weak_labeler import weak_spans
from unmapped_ml.text.tokenize import tokenize


@dataclass(slots=True)
class NERResult:
    spans: list[Span]
    model_version: str


class OnnxNER:
    def __init__(self, onnx_dir: Path, version: str = "m1") -> None:
        import onnxruntime as ort
        from tokenizers import Tokenizer

        onnx_dir = Path(onnx_dir)
        model_file = onnx_dir / "model.int8.onnx"
        if not model_file.exists():
            model_file = onnx_dir / "model.onnx"
        self.session = ort.InferenceSession(str(model_file), providers=["CPUExecutionProvider"])
        self.meta = json.loads((onnx_dir / "ner_config.json").read_text(encoding="utf-8"))
        self.labels: list[str] = self.meta["labels"]
        self.tok = Tokenizer.from_file(str(onnx_dir / "tokenizer.json"))
        self.tok.enable_truncation(max_length=self.meta.get("max_length", 256))
        self.tok.no_padding()
        crf = self.meta.get("crf")
        self.crf = (
            tuple(np.asarray(crf[k], dtype=np.float32) for k in ("start", "trans", "end")) if crf else None
        )
        self.version = version

    def tags(self, words: list[str]) -> list[str]:
        if not words:
            return []
        enc = self.tok.encode(words, is_pretokenized=True)
        first: dict[int, int] = {}
        for pos, w in enumerate(enc.word_ids):
            if w is not None and w not in first:
                first[w] = pos
        if not first:
            return ["O"] * len(words)
        ids = np.asarray([enc.ids], dtype=np.int64)
        logits = self.session.run(None, {"input_ids": ids, "attention_mask": np.ones_like(ids)})[0][0]
        kept = max(first) + 1
        index, last = [], 0
        for i in range(kept):
            last = first.get(i, last)
            index.append(last)
        em = logits[index]
        path = viterbi_numpy(em, *self.crf) if self.crf else em.argmax(-1).tolist()
        return [self.labels[i] for i in path] + ["O"] * (len(words) - kept)

    def __call__(self, text: str) -> NERResult:
        toks = tokenize(text)
        return NERResult(tags_to_char_spans(text, toks, self.tags([t.text for t in toks])), self.version)


class SpotExtractor:
    """Model when available, labelling functions otherwise."""

    def __init__(self, gazetteer: Gazetteer, onnx_dir: Path | None = None, version: str = "m1") -> None:
        self.gaz = gazetteer
        self.model: OnnxNER | None = None
        if onnx_dir is not None and (Path(onnx_dir) / "ner_config.json").exists():
            self.model = OnnxNER(Path(onnx_dir), version)

    @property
    def version(self) -> str:
        return self.model.version if self.model else "rules_v2"

    def __call__(self, text: str) -> NERResult:
        if self.model is not None:
            return self.model(text)
        return NERResult(weak_spans(text, self.gaz), "rules_v2")


@lru_cache
def default_onnx_dir() -> Path | None:
    from unmapped_ml.paths import ARTIFACTS
    from unmapped_ml.registry import load_registry

    entry = load_registry().get("m1_ner")
    if entry:
        d = ARTIFACTS / entry["path"] / "onnx"
        return d if d.exists() else None
    d = ARTIFACTS / "m1_ner" / "onnx"
    return d if d.exists() else None
