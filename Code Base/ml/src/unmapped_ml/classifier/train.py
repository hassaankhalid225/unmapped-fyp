"""Train M2 (multi-task XLM-R ⊕ tabular). GPU recommended (Kaggle/Colab).

    unmapped-ml train-m2                       # configs/m2_classifier.yaml
    unmapped-ml train-m2 --text-only           # ablation: no tabular features
Outputs <output_dir>/: best/, test_report.json, onnx/{model.onnx, model.int8.onnx, ...}.
"""

from __future__ import annotations

import argparse
import json
import shutil
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn

from unmapped_ml.classifier.baseline import evaluate
from unmapped_ml.classifier.features import CLASSES, TABULAR
from unmapped_ml.classifier.model import HiddenSpotNet
from unmapped_ml.config import load_config
from unmapped_ml.ner.data import read_rows
from unmapped_ml.paths import ROOT, artifact_path
from unmapped_ml.torch_utils import EarlyStopping, device, linear_warmup, llrd_param_groups, set_seed


class M2Dataset(torch.utils.data.Dataset):
    def __init__(
        self, rows, tok, max_length: int, mean: np.ndarray, std: np.ndarray, weights: dict | None
    ) -> None:
        self.rows = rows
        enc = tok(
            [r["mention"] for r in rows],
            [r["context"] for r in rows],
            truncation="only_second",
            max_length=max_length,
        )
        tab = (np.asarray([r["tabular"] for r in rows], dtype=np.float32) - mean) / std
        self.items = [
            {
                "input_ids": enc["input_ids"][i],
                "tabular": tab[i],
                "label": CLASSES.index(r["label"]),
                "worthy": float(r["worthy"]),
                "weight": (weights or {}).get(r.get("label_source", ""), 1.0),
            }
            for i, r in enumerate(rows)
        ]

    def __len__(self) -> int:
        return len(self.items)

    def __getitem__(self, i: int) -> dict:
        return self.items[i]


def collate(pad_id: int):
    def fn(batch):
        t = max(len(b["input_ids"]) for b in batch)
        ids = torch.full((len(batch), t), pad_id, dtype=torch.long)
        attn = torch.zeros((len(batch), t), dtype=torch.long)
        for i, b in enumerate(batch):
            ids[i, : len(b["input_ids"])] = torch.tensor(b["input_ids"])
            attn[i, : len(b["input_ids"])] = 1
        return {
            "input_ids": ids,
            "attention_mask": attn,
            "tabular": torch.tensor(np.stack([b["tabular"] for b in batch])),
            "label": torch.tensor([b["label"] for b in batch]),
            "worthy": torch.tensor([b["worthy"] for b in batch]),
            "weight": torch.tensor([b["weight"] for b in batch]),
        }

    return fn


@torch.no_grad()
def predict(model, ds, pad_id, bs=64) -> tuple[np.ndarray, np.ndarray]:
    model.eval()
    dev = next(model.parameters()).device
    ps, ws = [], []
    for b in torch.utils.data.DataLoader(ds, batch_size=bs, collate_fn=collate(pad_id)):
        logits, w = model(b["input_ids"].to(dev), b["attention_mask"].to(dev), b["tabular"].to(dev))
        ps.append(torch.softmax(logits.float(), -1).cpu().numpy())
        ws.append(torch.sigmoid(w.float()).cpu().numpy())
    return np.concatenate(ps), np.concatenate(ws)


def run(cfg: dict, *, exclude_sources: set[str], max_train: int | None, export: bool) -> dict:
    from sklearn.metrics import f1_score
    from transformers import AutoTokenizer

    tc = cfg["train"]
    set_seed(tc["seed"])
    out_dir = artifact_path(cfg["output_dir"])
    data = {k: read_rows(ROOT / v) for k, v in cfg["data"].items()}
    data["train"] = [r for r in data["train"] if r["label_source"] not in exclude_sources][
        : max_train or None
    ]
    tab = np.asarray([r["tabular"] for r in data["train"]], dtype=np.float32)
    mean, std = tab.mean(0), tab.std(0) + 1e-6
    tok = AutoTokenizer.from_pretrained(cfg["model_name"], use_fast=True)
    pad_id = tok.pad_token_id or 0
    sw = cfg.get("source_weights", {})
    ds = {
        k: M2Dataset(v, tok, tc["max_length"], mean, std, sw if k == "train" else None)
        for k, v in data.items()
    }

    dev_ = device()
    model = HiddenSpotNet(
        cfg["model_name"], len(TABULAR), len(CLASSES), dropout=tc["dropout"], use_tabular=cfg["use_tabular"]
    ).to(dev_)
    opt = torch.optim.AdamW(
        llrd_param_groups(model, encoder_attr="encoder", lr=tc["learning_rate"], head_lr=tc["head_learning_rate"],
                          decay=tc["layer_decay"], weight_decay=tc["weight_decay"])
    )  # fmt: skip
    loader = torch.utils.data.DataLoader(
        ds["train"], batch_size=tc["batch_size"], shuffle=True, collate_fn=collate(pad_id)
    )
    sched = linear_warmup(opt, max(1, len(loader) * tc["epochs"]), tc["warmup_ratio"])
    counts = np.bincount([it["label"] for it in ds["train"].items], minlength=len(CLASSES)).astype(float)
    cw = torch.tensor(counts.sum() / (len(CLASSES) * np.maximum(counts, 1)), dtype=torch.float32, device=dev_)
    ce = nn.CrossEntropyLoss(weight=cw, label_smoothing=tc["label_smoothing"], reduction="none")
    bce = nn.BCEWithLogitsLoss(reduction="none")
    use_amp = tc.get("fp16", True) and dev_.type == "cuda"
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)
    stopper, history, best_dir = EarlyStopping(tc["early_stopping_patience"]), [], out_dir / "best"
    not_place = CLASSES.index("not_a_place")

    for epoch in range(tc["epochs"]):
        model.train()
        t0, total = time.time(), 0.0
        for b in loader:
            b = {k: v.to(dev_) for k, v in b.items()}
            with torch.autocast(device_type=dev_.type, dtype=torch.float16, enabled=use_amp):
                logits, w_logit = model(b["input_ids"], b["attention_mask"], b["tabular"])
            is_place = (b["label"] != not_place).float()
            loss_vec = ce(logits.float(), b["label"]) + tc["worthy_loss_weight"] * is_place * bce(
                w_logit.float(), b["worthy"]
            )
            loss = (loss_vec * b["weight"]).sum() / b["weight"].sum()
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            nn.utils.clip_grad_norm_(model.parameters(), tc["max_grad_norm"])
            scaler.step(opt)
            scaler.update()
            opt.zero_grad(set_to_none=True)
            sched.step()
            total += loss.item()
        probs, _ = predict(model, ds["dev"], pad_id)
        y = [CLASSES.index(r["label"]) for r in data["dev"]]
        f1 = float(
            f1_score(y, probs.argmax(1), average="macro", labels=list(range(len(CLASSES))), zero_division=0)
        )
        improved, stop = stopper.step(f1)
        history.append(
            {
                "epoch": epoch + 1,
                "train_loss": total / max(1, len(loader)),
                "dev_macro_f1": f1,
                "secs": time.time() - t0,
            }
        )
        print(json.dumps(history[-1]))
        if improved:
            best_dir.mkdir(parents=True, exist_ok=True)
            torch.save(model.state_dict(), best_dir / "model.pt")
        if stop:
            break

    model.load_state_dict(torch.load(best_dir / "model.pt", map_location=dev_))
    tok.save_pretrained(str(best_dir))
    model.encoder.config.save_pretrained(str(best_dir))
    meta = {
        "model_name": cfg["model_name"], "classes": list(CLASSES), "tabular": list(TABULAR), "use_tabular": cfg["use_tabular"],
        "tab_mean": mean.tolist(), "tab_std": std.tolist(), "max_length": tc["max_length"], "dropout": tc["dropout"],
    }  # fmt: skip
    (best_dir / "m2_config.json").write_text(json.dumps(meta), encoding="utf-8")
    probs, worthy = predict(model, ds["test"], pad_id)
    result = {
        "model": evaluate(data["test"], probs, worthy),
        "history": history,
        "n": {k: len(v) for k, v in data.items()},
    }
    if export and cfg.get("export_onnx", True):
        result["onnx"] = export_onnx(
            model.cpu(), tok, best_dir, out_dir / "onnx", quantize=cfg.get("quantize_int8", True)
        )
    (out_dir / "test_report.json").write_text(json.dumps(result, indent=2, default=float), encoding="utf-8")
    from unmapped_ml.registry import evaluated_without_gold, register

    register(
        "m2_classifier",
        out_dir,
        metrics={"test_macro_f1": result["model"]["macro_f1"]},
        extra={"backbone": cfg["model_name"], "synthetic": evaluated_without_gold(data["test"])},
    )
    print(json.dumps({"test_macro_f1": result["model"]["macro_f1"]}))
    return result


def export_onnx(model: HiddenSpotNet, tok, best_dir: Path, dst: Path, *, quantize: bool) -> dict:
    import onnxruntime as ort

    model.eval()
    dst.mkdir(parents=True, exist_ok=True)
    s = tok(["Zero Point"], ["Malam Jabba se 20 min upar [ Zero Point ] gaye"], return_tensors="pt")
    tab = torch.zeros((1, len(TABULAR)))
    path = dst / "model.onnx"
    kw = {
        "input_names": ["input_ids", "attention_mask", "tabular"],
        "output_names": ["class_logits", "worthy_logit"],
        "dynamic_axes": {"input_ids": {0: "b", 1: "t"}, "attention_mask": {0: "b", 1: "t"}, "tabular": {0: "b"},
                         "class_logits": {0: "b"}, "worthy_logit": {0: "b"}},
        "opset_version": 17,
    }  # fmt: skip
    args = (s["input_ids"], s["attention_mask"], tab)
    try:
        torch.onnx.export(model, args, str(path), dynamo=False, **kw)
    except TypeError:
        torch.onnx.export(model, args, str(path), **kw)
    for name in ("m2_config.json", "tokenizer.json"):
        if (best_dir / name).exists():
            shutil.copy(best_dir / name, dst / name)
    with torch.no_grad():
        ref = model(*args)[0].numpy()
    feeds = {"input_ids": args[0].numpy(), "attention_mask": args[1].numpy(), "tabular": tab.numpy()}
    out = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"]).run(None, feeds)[0]
    info = {"parity_max_abs_diff": float(np.abs(out - ref).max())}
    if quantize:
        from onnxruntime.quantization import QuantType, quantize_dynamic

        quantize_dynamic(str(path), str(dst / "model.int8.onnx"), weight_type=QuantType.QInt8)
        info["int8"] = str(dst / "model.int8.onnx")
    return info


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="m2_classifier")
    ap.add_argument("--model-name")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--epochs", type=int)
    ap.add_argument("--text-only", action="store_true")
    ap.add_argument("--exclude-sources", nargs="*", default=[])
    ap.add_argument("--max-train", type=int)
    ap.add_argument("--output-dir")
    ap.add_argument("--no-export", action="store_true")
    a = ap.parse_args()
    cfg = load_config(a.config)
    if a.model_name:
        cfg["model_name"] = a.model_name
    if a.seed is not None:
        cfg["train"]["seed"] = a.seed
    if a.epochs is not None:
        cfg["train"]["epochs"] = a.epochs
    if a.text_only:
        cfg["use_tabular"] = False
    if a.output_dir:
        cfg["output_dir"] = a.output_dir
    run(cfg, exclude_sources=set(a.exclude_sources), max_train=a.max_train, export=not a.no_export)


if __name__ == "__main__":
    main()
