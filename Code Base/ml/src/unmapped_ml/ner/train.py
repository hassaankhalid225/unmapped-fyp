"""Fine-tune M1 (XLM-R + CRF token classifier). Run on a GPU (Kaggle/Colab):

    unmapped-ml train-ner                                  # config: configs/m1_ner.yaml
    unmapped-ml train-ner --model-name google/muril-base-cased --seed 43   # ablation
    unmapped-ml train-ner --exclude-sources weak            # "without weak labels" row

Writes to <output_dir>/: best/ (weights, tokenizer, configs), test_report.json
(model + rule baseline on the same test set), test_predictions.jsonl, model.onnx.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch

from unmapped_ml.config import load_config
from unmapped_ml.ner.data import NERDataset, collate, read_rows
from unmapped_ml.ner.evaluate import report, rule_baseline
from unmapped_ml.ner.model import SpotNER
from unmapped_ml.paths import ROOT, artifact_path
from unmapped_ml.torch_utils import EarlyStopping, device, linear_warmup, llrd_param_groups, set_seed


def predict(model: SpotNER, ds: NERDataset, batch_size: int, pad_id: int) -> list[list[str]]:
    model.eval()
    dev = next(model.parameters()).device
    loader = torch.utils.data.DataLoader(ds, batch_size=batch_size, shuffle=False, collate_fn=collate(pad_id))
    out: list[list[str]] = []
    with torch.no_grad():
        for b in loader:
            b = {k: v.to(dev) for k, v in b.items()}
            em = model(b["input_ids"], b["attention_mask"], b["word_index"], b["word_mask"])["emissions"]
            out += [[model.labels[i] for i in path] for path in model.decode(em, b["word_mask"])]
    return out


def save(model: SpotNER, tokenizer, cfg: dict, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), out / "model.pt")
    tokenizer.save_pretrained(str(out))
    model.encoder.config.save_pretrained(str(out))
    meta = {
        "model_name": cfg["model_name"],
        "labels": model.labels,
        "use_crf": model.crf is not None,
        "max_length": cfg["train"]["max_length"],
        "dropout": cfg["train"]["dropout"],
    }
    if model.crf is not None:
        start, trans, end = (p.detach().cpu().numpy().tolist() for p in model.crf.params())
        meta["crf"] = {"start": start, "trans": trans, "end": end}
    (out / "ner_config.json").write_text(json.dumps(meta), encoding="utf-8")


def load(best_dir: Path) -> tuple[SpotNER, object]:
    from transformers import AutoConfig, AutoTokenizer

    meta = json.loads((best_dir / "ner_config.json").read_text(encoding="utf-8"))
    model = SpotNER(
        meta["model_name"],
        meta["labels"],
        use_crf=meta["use_crf"],
        dropout=meta["dropout"],
        config=AutoConfig.from_pretrained(str(best_dir)),
    )
    model.load_state_dict(torch.load(best_dir / "model.pt", map_location="cpu"))
    return model, AutoTokenizer.from_pretrained(str(best_dir))


def run(cfg: dict, *, exclude_sources: set[str], max_train: int | None, export: bool) -> dict:
    from transformers import AutoTokenizer

    tc = cfg["train"]
    set_seed(tc["seed"])
    out_dir = artifact_path(cfg["output_dir"])
    labels: list[str] = cfg["labels"]
    tok = AutoTokenizer.from_pretrained(cfg["model_name"], use_fast=True)
    pad_id = tok.pad_token_id or 0

    rows = {k: read_rows(ROOT / v) for k, v in cfg["data"].items()}
    rows["train"] = [r for r in rows["train"] if r.get("label_source") not in exclude_sources]
    if max_train:
        rows["train"] = rows["train"][:max_train]
    sw = cfg.get("source_weights", {})
    ds = {
        k: NERDataset(v, tok, labels, tc["max_length"], sw if k == "train" else None) for k, v in rows.items()
    }

    dev_ = device()
    model = SpotNER(cfg["model_name"], labels, use_crf=cfg.get("use_crf", True), dropout=tc["dropout"]).to(
        dev_
    )
    groups = llrd_param_groups(
        model,
        encoder_attr="encoder",
        lr=tc["learning_rate"],
        head_lr=tc["head_learning_rate"],
        decay=tc["layer_decay"],
        weight_decay=tc["weight_decay"],
    )
    opt = torch.optim.AdamW(groups)
    loader = torch.utils.data.DataLoader(
        ds["train"], batch_size=tc["batch_size"], shuffle=True, collate_fn=collate(pad_id)
    )
    steps = max(1, len(loader) * tc["epochs"] // tc["grad_accum"])
    sched = linear_warmup(opt, steps, tc["warmup_ratio"])
    use_amp = tc.get("fp16", True) and dev_.type == "cuda"
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)
    stopper = EarlyStopping(tc["early_stopping_patience"])
    history = []

    for epoch in range(tc["epochs"]):
        model.train()
        t0, total = time.time(), 0.0
        for step, b in enumerate(loader):
            b = {k: v.to(dev_) for k, v in b.items()}
            with torch.autocast(device_type=dev_.type, dtype=torch.float16, enabled=use_amp):
                loss = model(**b)["loss"] / tc["grad_accum"]
            scaler.scale(loss).backward()
            total += loss.item()
            if (step + 1) % tc["grad_accum"] == 0 or step + 1 == len(loader):
                scaler.unscale_(opt)
                torch.nn.utils.clip_grad_norm_(model.parameters(), tc["max_grad_norm"])
                scaler.step(opt)
                scaler.update()
                opt.zero_grad(set_to_none=True)
                sched.step()
        dev_rep = report(
            [it["row"] for it in ds["dev"].items], predict(model, ds["dev"], 64, pad_id), ci=False
        )
        f1 = dev_rep["overall"]["f1"]
        improved, stop = stopper.step(f1)
        history.append(
            {
                "epoch": epoch + 1,
                "train_loss": total / max(1, len(loader)),
                "dev_f1": f1,
                "secs": time.time() - t0,
            }
        )
        print(json.dumps(history[-1]))
        if improved:
            save(model, tok, cfg, out_dir / "best")
        if stop:
            break

    model, _ = load(out_dir / "best")
    model.to(dev_)
    test_rows = [it["row"] for it in ds["test"].items]
    preds = predict(model, ds["test"], 64, pad_id)
    result = {
        "model": report(test_rows, preds),
        "rule_baseline": report(test_rows, rule_baseline(test_rows, str(ROOT / cfg["gazetteer"]))),
        "history": history,
        "config": {**cfg, "exclude_sources": sorted(exclude_sources)},
        "n": {k: len(v) for k, v in ds.items()},
    }
    (out_dir / "test_report.json").write_text(json.dumps(result, indent=2, default=float), encoding="utf-8")
    with open(out_dir / "test_predictions.jsonl", "w", encoding="utf-8") as f:
        f.writelines(
            json.dumps(
                {"id": r["id"], "tokens": r["tokens"], "gold": r["tags"], "pred": p}, ensure_ascii=False
            )
            + "\n"
            for r, p in zip(test_rows, preds, strict=True)
        )
    if export and cfg.get("export_onnx", True):
        from unmapped_ml.ner.export import export_onnx

        result["onnx"] = export_onnx(out_dir / "best", out_dir, quantize=cfg.get("quantize_int8", True))
    from unmapped_ml.registry import evaluated_without_gold, register

    register(
        "m1_ner",
        out_dir,
        metrics={"test_f1": result["model"]["overall"]["f1"]},
        extra={"backbone": cfg["model_name"], "synthetic": evaluated_without_gold(test_rows)},
    )
    print(
        json.dumps(
            {"test_model": result["model"]["overall"], "test_rules": result["rule_baseline"]["overall"]},
            default=float,
        )
    )
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="m1_ner")
    ap.add_argument("--model-name")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--epochs", type=int)
    ap.add_argument("--batch-size", type=int)
    ap.add_argument("--no-crf", action="store_true")
    ap.add_argument("--exclude-sources", nargs="*", default=[])
    ap.add_argument("--max-train", type=int, help="subsample (smoke tests)")
    ap.add_argument("--output-dir")
    ap.add_argument("--no-export", action="store_true")
    a = ap.parse_args()
    cfg = load_config(a.config)
    if a.model_name:
        cfg["model_name"] = a.model_name
    for key, val in (("seed", a.seed), ("epochs", a.epochs), ("batch_size", a.batch_size)):
        if val is not None:
            cfg["train"][key] = val
    if a.no_crf:
        cfg["use_crf"] = False
    if a.output_dir:
        cfg["output_dir"] = a.output_dir
    np.seterr(all="ignore")
    run(cfg, exclude_sources=set(a.exclude_sources), max_train=a.max_train, export=not a.no_export)


if __name__ == "__main__":
    main()
