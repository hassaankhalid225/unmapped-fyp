"""M1 baseline: word + character-CNN BiLSTM-CRF trained from scratch (Research/06, E1).

    unmapped-ml train-ner-bilstm                 # config: configs/m1_bilstm.yaml, CPU is enough
    unmapped-ml train-ner-bilstm --seed 43

Uses the same rows, source weights, CRF and scoring as M1, so the two are comparable.
Word vectors start random: no public pre-trained vectors cover Roman Urdu and Urdu script
together. It is a paper baseline only and is not registered for serving.
"""

from __future__ import annotations

import argparse
import json
import time
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

import torch
from torch import nn

from unmapped_ml.config import load_config
from unmapped_ml.ner.crf import make_crf
from unmapped_ml.ner.data import read_rows
from unmapped_ml.ner.evaluate import report
from unmapped_ml.paths import ROOT, artifact_path
from unmapped_ml.registry import evaluated_without_gold
from unmapped_ml.torch_utils import EarlyStopping, device, set_seed

PAD, UNK = 0, 1
MAX_CHARS = 30


class Vocab:
    """Word and character ids, built from the training rows only."""

    def __init__(self, words: list[str], chars: list[str]) -> None:
        self.words, self.chars = words, chars
        self._w = {w: i + 2 for i, w in enumerate(words)}
        self._c = {c: i + 2 for i, c in enumerate(chars)}

    @classmethod
    def build(cls, rows: Sequence[dict], min_word_freq: int) -> Vocab:
        w = Counter(t.lower() for r in rows for t in r["tokens"])
        c = Counter(ch for r in rows for t in r["tokens"] for ch in t)
        return cls(sorted(k for k, n in w.items() if n >= min_word_freq), sorted(c))

    def word(self, token: str) -> int:
        return self._w.get(token.lower(), UNK)

    def char_ids(self, token: str) -> list[int]:
        return [self._c.get(ch, UNK) for ch in token[:MAX_CHARS]]


class BiLSTMCRF(nn.Module):
    def __init__(self, n_words: int, n_chars: int, labels: Sequence[str], m: dict) -> None:
        super().__init__()
        self.labels = list(labels)
        self.word_emb = nn.Embedding(n_words + 2, m["word_dim"], padding_idx=PAD)
        self.char_emb = nn.Embedding(n_chars + 2, m["char_dim"], padding_idx=PAD)
        self.char_cnn = nn.Conv1d(m["char_dim"], m["char_filters"], kernel_size=3, padding=1)
        self.dropout = nn.Dropout(m["dropout"])
        self.lstm = nn.LSTM(
            m["word_dim"] + m["char_filters"], m["hidden"], batch_first=True, bidirectional=True
        )
        self.out = nn.Linear(2 * m["hidden"], len(labels))
        self.crf = make_crf(labels)

    def emissions(self, words: torch.Tensor, chars: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        b, t, c = chars.shape
        ch = self.char_cnn(self.char_emb(chars.view(b * t, c)).transpose(1, 2))
        # padding characters must not win the max, or a word's vector would depend on its batch
        ch = ch.masked_fill(chars.view(b * t, 1, c) == PAD, -1e4).amax(2).view(b, t, -1)
        ch = ch * mask.unsqueeze(-1)
        x = self.dropout(torch.cat([self.word_emb(words), ch], dim=-1))
        packed = nn.utils.rnn.pack_padded_sequence(
            x, mask.sum(1).cpu(), batch_first=True, enforce_sorted=False
        )
        h, _ = nn.utils.rnn.pad_packed_sequence(self.lstm(packed)[0], batch_first=True, total_length=t)
        return self.out(self.dropout(h))


def batches(
    rows: Sequence[dict], vocab: Vocab, labels: Sequence[str], size: int, order: Sequence[int], sw: dict
):
    l2i = {lab: i for i, lab in enumerate(labels)}
    for k in range(0, len(order), size):
        part = [rows[i] for i in order[k : k + size]]
        t = max(len(r["tokens"]) for r in part)
        c = max(min(MAX_CHARS, len(w)) for r in part for w in r["tokens"])
        words = torch.zeros((len(part), t), dtype=torch.long)
        chars = torch.zeros((len(part), t, c), dtype=torch.long)
        tags = torch.zeros((len(part), t), dtype=torch.long)
        mask = torch.zeros((len(part), t), dtype=torch.bool)
        for i, r in enumerate(part):
            for j, (w, tag) in enumerate(zip(r["tokens"], r["tags"], strict=True)):
                ids = vocab.char_ids(w)
                words[i, j], tags[i, j], mask[i, j] = vocab.word(w), l2i[tag], True
                chars[i, j, : len(ids)] = torch.tensor(ids)
        weight = torch.tensor([sw.get(r.get("label_source", ""), 1.0) for r in part])
        yield words, chars, tags, mask, weight


def predict(model: BiLSTMCRF, rows: Sequence[dict], vocab: Vocab, size: int = 128) -> list[list[str]]:
    model.eval()
    dev = next(model.parameters()).device
    out: list[list[str]] = []
    with torch.no_grad():
        for words, chars, _, mask, _ in batches(rows, vocab, model.labels, size, range(len(rows)), {}):
            em = model.emissions(words.to(dev), chars.to(dev), mask.to(dev))
            out += [[model.labels[i] for i in p] for p in model.crf.decode(em, mask)]
    return out


def run(cfg: dict, *, exclude_sources: set[str]) -> dict:
    tc, labels = cfg["train"], cfg["labels"]
    set_seed(tc["seed"])
    out_dir = artifact_path(cfg["output_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = {k: [r for r in read_rows(ROOT / v) if r["tokens"]] for k, v in cfg["data"].items()}
    rows["train"] = [r for r in rows["train"] if r.get("label_source") not in exclude_sources]
    vocab = Vocab.build(rows["train"], cfg["model"]["min_word_freq"])
    model = BiLSTMCRF(len(vocab.words), len(vocab.chars), labels, cfg["model"]).to(device())
    dev = next(model.parameters()).device
    opt = torch.optim.AdamW(model.parameters(), lr=tc["learning_rate"], weight_decay=tc["weight_decay"])
    stopper, history = EarlyStopping(tc["early_stopping_patience"]), []

    for epoch in range(tc["epochs"]):
        model.train()
        t0, total, n = time.time(), 0.0, 0
        order = torch.randperm(len(rows["train"])).tolist()
        for batch in batches(
            rows["train"], vocab, labels, tc["batch_size"], order, cfg.get("source_weights", {})
        ):
            words, chars, tags, mask, w = (x.to(dev) for x in batch)
            nll = model.crf.nll(model.emissions(words, chars, mask), tags, mask)
            loss = (nll * w).sum() / w.sum()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), tc["max_grad_norm"])
            opt.step()
            total, n = total + loss.item(), n + 1
        f1 = report(rows["dev"], predict(model, rows["dev"], vocab), ci=False)["overall"]["f1"]
        improved, stop = stopper.step(f1)
        history.append(
            {"epoch": epoch + 1, "train_loss": total / max(1, n), "dev_f1": f1, "secs": time.time() - t0}
        )
        print(json.dumps(history[-1]))
        if improved:
            torch.save(model.state_dict(), out_dir / "model.pt")
        if stop:
            break

    (out_dir / "vocab.json").write_text(
        json.dumps({"words": vocab.words, "chars": vocab.chars}, ensure_ascii=False), encoding="utf-8"
    )
    model.load_state_dict(torch.load(out_dir / "model.pt", map_location=dev))
    preds = predict(model, rows["test"], vocab)
    result = {
        "model": report(rows["test"], preds),
        "synthetic": evaluated_without_gold(rows["test"]),
        "history": history,
        "config": {**cfg, "exclude_sources": sorted(exclude_sources)},
        "n": {k: len(v) for k, v in rows.items()},
        "n_parameters": sum(p.numel() for p in model.parameters()),
    }
    write_report(out_dir, result, rows["test"], preds)
    return result


def write_report(out_dir: Path, result: dict, rows: Sequence[dict], preds: Sequence[Sequence[str]]) -> None:
    """Same files as M1, so error analysis and significance tests can read every system."""
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "test_report.json").write_text(json.dumps(result, indent=2, default=float), encoding="utf-8")
    with open(out_dir / "test_predictions.jsonl", "w", encoding="utf-8") as f:
        for r, p in zip(rows, preds, strict=True):
            row = {"id": r["id"], "tokens": r["tokens"], "gold": r["tags"], "pred": list(p)}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    note = "  (no gold test data: smoke test, never report)" if result["synthetic"] else ""
    print(json.dumps(result["model"]["overall"], default=float) + note)


def main() -> None:
    ap = argparse.ArgumentParser(description="M1 baseline: BiLSTM-CRF")
    ap.add_argument("--config", default="m1_bilstm")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--epochs", type=int)
    ap.add_argument("--exclude-sources", nargs="*", default=[])
    ap.add_argument("--output-dir")
    a = ap.parse_args()
    cfg = load_config(a.config)
    for key, val in (("seed", a.seed), ("epochs", a.epochs)):
        if val is not None:
            cfg["train"][key] = val
    if a.output_dir:
        cfg["output_dir"] = a.output_dir
    run(cfg, exclude_sources=set(a.exclude_sources))


if __name__ == "__main__":
    main()
