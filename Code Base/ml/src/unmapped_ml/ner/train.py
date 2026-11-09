"""Fine-tune M1 (token classification). Run on a GPU (Kaggle/Colab):

    pip install -e ".[nlp]"
    python -m unmapped_ml.ner.train --config m1_ner

Input JSONL rows: {"tokens": [...], "tags": ["O","B-PLACE",...]}
"""

from __future__ import annotations

import argparse
import json

import numpy as np

from unmapped_ml.config import load_config
from unmapped_ml.paths import ROOT


def main() -> None:
    from datasets import load_dataset
    from seqeval.metrics import classification_report, f1_score
    from transformers import (
        AutoModelForTokenClassification,
        AutoTokenizer,
        DataCollatorForTokenClassification,
        EarlyStoppingCallback,
        Trainer,
        TrainingArguments,
    )

    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="m1_ner")
    cfg = load_config(ap.parse_args().config)
    labels: list[str] = cfg["labels"]
    l2i = {l: i for i, l in enumerate(labels)}
    tc = cfg["train"]

    ds = load_dataset("json", data_files={k: str(ROOT / v) for k, v in cfg["data"].items()})
    tok = AutoTokenizer.from_pretrained(cfg["model_name"])

    def encode(batch):
        enc = tok(batch["tokens"], is_split_into_words=True, truncation=True, max_length=tc["max_length"])
        all_labels = []
        for i, tags in enumerate(batch["tags"]):
            word_ids, prev, row = enc.word_ids(i), None, []
            for w in word_ids:
                row.append(-100 if w is None or w == prev else l2i[tags[w]])
                prev = w
            all_labels.append(row)
        enc["labels"] = all_labels
        return enc

    ds = ds.map(encode, batched=True, remove_columns=ds["train"].column_names)
    model = AutoModelForTokenClassification.from_pretrained(
        cfg["model_name"], num_labels=len(labels), id2label=dict(enumerate(labels)), label2id=l2i
    )

    def to_tags(preds, refs):
        p_out, r_out = [], []
        for p_row, r_row in zip(preds, refs, strict=True):
            p_out.append([labels[p] for p, r in zip(p_row, r_row, strict=True) if r != -100])
            r_out.append([labels[r] for r in r_row if r != -100])
        return p_out, r_out

    def metrics(ev):
        preds = np.argmax(ev.predictions, axis=-1)
        p, r = to_tags(preds, ev.label_ids)
        return {"f1": f1_score(r, p)}

    args = TrainingArguments(
        output_dir=str(ROOT / cfg["output_dir"]),
        learning_rate=tc["learning_rate"],
        per_device_train_batch_size=tc["batch_size"],
        per_device_eval_batch_size=tc["batch_size"],
        num_train_epochs=tc["epochs"],
        weight_decay=tc["weight_decay"],
        warmup_ratio=tc["warmup_ratio"],
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        seed=tc["seed"],
        report_to="none",
    )
    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=ds["train"],
        eval_dataset=ds["dev"],
        data_collator=DataCollatorForTokenClassification(tok),
        compute_metrics=metrics,
        callbacks=[EarlyStoppingCallback(tc["early_stopping_patience"])],
    )
    trainer.train()
    out = trainer.predict(ds["test"])
    p, r = to_tags(np.argmax(out.predictions, axis=-1), out.label_ids)
    report = classification_report(r, p, output_dict=True)
    (ROOT / cfg["output_dir"] / "test_report.json").write_text(json.dumps(report, indent=2, default=float))
    trainer.save_model(str(ROOT / cfg["output_dir"] / "best"))
    tok.save_pretrained(str(ROOT / cfg["output_dir"] / "best"))
    print(classification_report(r, p))


if __name__ == "__main__":
    main()
