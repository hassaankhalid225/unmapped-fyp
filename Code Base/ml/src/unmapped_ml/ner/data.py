"""Word-level NER rows -> sub-word tensors with a first-sub-word index per word."""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import torch


def read_rows(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def encode(tokenizer: Any, words: Sequence[str], max_length: int) -> tuple[list[int], list[int], int]:
    """-> (input_ids, first_subword_index_per_kept_word, n_kept_words).
    Words cut off by `max_length` are dropped (predicted as O)."""
    enc = tokenizer(list(words), is_split_into_words=True, truncation=True, max_length=max_length)
    first: dict[int, int] = {}
    for pos, w in enumerate(enc.word_ids()):
        if w is not None and w not in first:
            first[w] = pos
    kept = max(first) + 1 if first else 0
    # a word that tokenises to nothing (e.g. a lone variation selector) reuses the previous word's piece
    index, last = [], 0
    for i in range(kept):
        last = first.get(i, last)
        index.append(last)
    return enc["input_ids"], index, kept


class NERDataset(torch.utils.data.Dataset):
    """Each item keeps its source `row` so predictions map back for per-script reports."""

    def __init__(
        self,
        rows: Sequence[dict],
        tokenizer: Any,
        labels: Sequence[str],
        max_length: int,
        source_weights: dict[str, float] | None = None,
    ) -> None:
        l2i = {lab: i for i, lab in enumerate(labels)}
        self.items = []
        for r in rows:
            ids, index, kept = encode(tokenizer, r["tokens"], max_length)
            if kept == 0:
                continue
            self.items.append(
                {
                    "input_ids": ids,
                    "word_index": index,
                    "labels": [l2i.get(t, 0) for t in r["tags"][:kept]],
                    "weight": (source_weights or {}).get(r.get("label_source", ""), 1.0),
                    "row": r,
                }
            )

    def __len__(self) -> int:
        return len(self.items)

    def __getitem__(self, i: int) -> dict:
        return self.items[i]


def collate(pad_id: int):
    def fn(batch: list[dict]) -> dict[str, torch.Tensor]:
        t_max = max(len(b["input_ids"]) for b in batch)
        w_max = max(len(b["word_index"]) for b in batch)
        input_ids = torch.full((len(batch), t_max), pad_id, dtype=torch.long)
        attn = torch.zeros((len(batch), t_max), dtype=torch.long)
        word_index = torch.zeros((len(batch), w_max), dtype=torch.long)
        word_mask = torch.zeros((len(batch), w_max), dtype=torch.bool)
        labels = torch.full((len(batch), w_max), -100, dtype=torch.long)
        for i, b in enumerate(batch):
            n, w = len(b["input_ids"]), len(b["word_index"])
            input_ids[i, :n] = torch.tensor(b["input_ids"])
            attn[i, :n] = 1
            word_index[i, :w] = torch.tensor(b["word_index"])
            word_mask[i, :w] = True
            labels[i, :w] = torch.tensor(b["labels"])
        return {
            "input_ids": input_ids,
            "attention_mask": attn,
            "word_index": word_index,
            "word_mask": word_mask,
            "labels": labels,
            "sample_weight": torch.tensor([b["weight"] for b in batch], dtype=torch.float32),
        }

    return fn
