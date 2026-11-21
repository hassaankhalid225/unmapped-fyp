"""M1 network: multilingual transformer encoder -> word-level emissions -> (CRF | softmax).

Emissions are computed per sub-word, then gathered at each word's *first* sub-word,
so the CRF runs over words (BIO is defined over words; Research/05). The ONNX graph
exports only `input_ids, attention_mask -> subword logits`; word gathering and
Viterbi run in NumPy at serving time (ner/infer.py).
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import torch
from torch import nn
from transformers import AutoConfig, AutoModel

from unmapped_ml.ner.crf import make_crf


class SpotNER(nn.Module):
    def __init__(
        self,
        model_name: str,
        labels: Sequence[str],
        *,
        use_crf: bool = True,
        dropout: float = 0.1,
        class_weights: Sequence[float] | None = None,
        config: Any | None = None,
    ) -> None:
        super().__init__()
        self.labels = list(labels)
        self.encoder = (
            AutoModel.from_config(config) if config is not None else AutoModel.from_pretrained(model_name)
        )
        hidden = self.encoder.config.hidden_size
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Linear(hidden, len(labels))
        self.crf = make_crf(labels) if use_crf else None
        w = torch.tensor(class_weights, dtype=torch.float32) if class_weights else None
        self.register_buffer("class_weights", w if w is not None else torch.ones(len(labels)))

    @classmethod
    def config_for(cls, model_name: str) -> Any:
        return AutoConfig.from_pretrained(model_name)

    def subword_logits(self, input_ids: torch.Tensor, attention_mask: torch.Tensor) -> torch.Tensor:
        h = self.encoder(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state
        return self.classifier(self.dropout(h))

    def word_emissions(self, input_ids, attention_mask, word_index) -> torch.Tensor:
        logits = self.subword_logits(input_ids, attention_mask)
        idx = word_index.unsqueeze(-1).expand(-1, -1, logits.size(-1))
        return logits.gather(1, idx)

    def forward(
        self,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor,
        word_index: torch.Tensor,
        word_mask: torch.Tensor,
        labels: torch.Tensor | None = None,
        sample_weight: torch.Tensor | None = None,
    ) -> dict[str, Any]:
        em = self.word_emissions(input_ids, attention_mask, word_index)
        out: dict[str, Any] = {"emissions": em}
        if labels is not None:
            w = sample_weight if sample_weight is not None else torch.ones(em.size(0), device=em.device)
            if self.crf is not None:
                per_seq = self.crf.nll(em, labels.clamp(min=0), word_mask)
                out["loss"] = (per_seq * w).sum() / w.sum()
            else:
                ce = nn.functional.cross_entropy(
                    em.reshape(-1, em.size(-1)).float(),
                    labels.clamp(min=0).reshape(-1),
                    weight=self.class_weights,
                    reduction="none",
                ).view_as(labels)
                tok_w = word_mask.float() * w.unsqueeze(1)
                out["loss"] = (ce * tok_w).sum() / tok_w.sum().clamp(min=1.0)
        return out

    @torch.no_grad()
    def decode(self, emissions: torch.Tensor, word_mask: torch.Tensor) -> list[list[int]]:
        if self.crf is not None:
            return self.crf.decode(emissions, word_mask)
        pred = emissions.argmax(-1).cpu().tolist()
        lens = word_mask.sum(1).tolist()
        return [p[: int(n)] for p, n in zip(pred, lens, strict=True)]


class SubwordLogits(nn.Module):
    """Thin wrapper exported to ONNX."""

    def __init__(self, model: SpotNER) -> None:
        super().__init__()
        self.model = model

    def forward(self, input_ids: torch.Tensor, attention_mask: torch.Tensor) -> torch.Tensor:
        return self.model.subword_logits(input_ids, attention_mask)
