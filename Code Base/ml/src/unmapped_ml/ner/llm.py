"""M1 baseline: zero-shot and few-shot LLM tagging (Research/06, E1). Nothing is trained.

    unmapped-ml eval-ner-llm --shots 0 --limit 50                      # local model, no key
    unmapped-ml eval-ner-llm --shots 5
    LLM_API_KEY=... unmapped-ml eval-ner-llm --backend api --model <id> --allow-upload

The LLM only copies phrases from the post and labels them. It never gives coordinates
(AGENTS.md §2.1). Phrases that are not in the post are dropped and counted. The `api` backend
sends post text to another company, so it needs --allow-upload; check the approved data plan
(Research/07) before using it on social-media posts.

Answers are cached in <output_dir>/<run>/responses.jsonl, so a stopped run continues.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import time
from collections.abc import Callable, Sequence
from pathlib import Path

from unmapped_ml.config import load_config
from unmapped_ml.ner.bilstm import write_report
from unmapped_ml.ner.bio import Span, spans_to_tags, tag_spans
from unmapped_ml.ner.data import read_rows
from unmapped_ml.ner.evaluate import report
from unmapped_ml.paths import ROOT, artifact_path
from unmapped_ml.registry import evaluated_without_gold
from unmapped_ml.text.tokenize import tokenize

Chat = Callable[[list[dict]], str]

SYSTEM = """You label travel posts about northern Pakistan. Posts mix Urdu, Roman Urdu and English.
Find every phrase of these three types:
- PLACE: the name of a specific spot someone can visit, named or informal (a viewpoint, lake, waterfall, meadow). Include words like point, lake, jheel, aabshar, top.
- ANCHOR: a well-known town, city or area used as a reference.
- ROUTE_HINT: a distance, travel time, direction or way of travelling.
Rules: copy each phrase exactly as written in the post, in the same script. Leave out small words such as se, ke, ka, the. Do not label people, brands or advertised hotels.
Answer with only a JSON list in the order of the post, for example [{"text": "...", "label": "PLACE"}]. If there is nothing to label, answer []."""


def _answer(row: dict) -> str:
    toks = tokenize(row["text"])
    items = [
        {"text": row["text"][toks[a].start : toks[b - 1].end], "label": lab}
        for a, b, lab in tag_spans(row["tags"])
    ]
    return json.dumps(items, ensure_ascii=False)


def pick_examples(train: Sequence[dict], k: int, seed: int) -> list[dict]:
    """Human-labelled rows when there are any, spread over the scripts."""
    pool = [r for r in train if r.get("label_source") == "gold"] or [
        r for r in train if r.get("label_source") == "synthetic"
    ]
    pool = [r for r in pool if any(t != "O" for t in r["tags"])]
    random.Random(seed).shuffle(pool)
    by_script: dict[str, list[dict]] = {}
    for r in pool:
        by_script.setdefault(r.get("script", "unknown"), []).append(r)
    out: list[dict] = []
    while len(out) < k and any(by_script.values()):
        for rows in by_script.values():
            if rows and len(out) < k:
                out.append(rows.pop())
    return out


def build_messages(text: str, examples: Sequence[dict]) -> list[dict]:
    msgs = [{"role": "system", "content": SYSTEM}]
    for ex in examples:
        msgs += [{"role": "user", "content": ex["text"]}, {"role": "assistant", "content": _answer(ex)}]
    return [*msgs, {"role": "user", "content": text}]


def parse_answer(answer: str, text: str, labels: Sequence[str]) -> tuple[list[Span], int, bool]:
    """-> (spans, phrases not found in the post, answer was valid JSON).

    A repeated phrase takes the next free occurrence; an occurrence is never used twice."""
    m = re.search(r"\[.*\]", answer, re.DOTALL)
    try:
        items = json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        items = None
    if not isinstance(items, list):
        return [], 0, False
    spans: list[Span] = []
    missing = 0
    for it in items:
        phrase = str(it.get("text") or "").strip() if isinstance(it, dict) else ""
        label = str(it.get("label") or "").upper() if isinstance(it, dict) else ""
        if not phrase or label not in labels:
            continue
        # whole words only: "Kalam" must not match inside "Kalami"
        pattern = re.compile(rf"(?<!\w){re.escape(phrase)}(?!\w)", re.IGNORECASE)
        for hit in pattern.finditer(text):
            if all(hit.end() <= s or hit.start() >= e for s, e, _ in spans):
                spans.append((hit.start(), hit.end(), label))
                break
        else:
            missing += 1
    return sorted(spans), missing, True


def local_chat(cfg: dict, max_new_tokens: int) -> Chat:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    from unmapped_ml.torch_utils import device

    tok = AutoTokenizer.from_pretrained(cfg["model"])
    model = AutoModelForCausalLM.from_pretrained(cfg["model"], torch_dtype="auto").to(device()).eval()

    def chat(messages: list[dict]) -> str:
        enc = tok.apply_chat_template(
            messages, add_generation_prompt=True, return_tensors="pt", return_dict=True
        ).to(model.device)
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False)
        return tok.decode(out[0, enc["input_ids"].shape[1] :], skip_special_tokens=True)

    return chat


def api_chat(cfg: dict, max_new_tokens: int, key: str, *, client=None, sleep=time.sleep) -> Chat:
    import httpx

    client = client or httpx.Client(timeout=cfg["timeout_s"])
    url = cfg["base_url"].rstrip("/") + "/chat/completions"

    def chat(messages: list[dict]) -> str:
        body = {
            "model": cfg["model"],
            "messages": messages,
            "temperature": 0,
            "max_tokens": max_new_tokens,
        }
        for attempt in range(cfg["max_retries"] + 1):
            last = attempt == cfg["max_retries"]
            try:
                r = client.post(url, json=body, headers={"Authorization": f"Bearer {key}"})
            except httpx.TransportError:
                if last:
                    raise
            else:
                if r.status_code != 429 and r.status_code < 500:
                    r.raise_for_status()  # a wrong key or model must stop the run, not score 0
                    return r.json()["choices"][0]["message"].get("content") or ""
                if last:
                    r.raise_for_status()
            sleep(min(60, 2 ** (attempt + 1)))
        raise RuntimeError("unreachable")

    return chat


def tag_rows(
    rows: Sequence[dict], chat: Chat, examples: Sequence[dict], labels: Sequence[str], cache: Path, model: str
) -> tuple[list[list[str]], dict]:
    cache.parent.mkdir(parents=True, exist_ok=True)
    seen: dict[str, str] = {}
    if cache.exists():
        for line in cache.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            seen[row["key"]] = row["answer"]
    preds, stats = [], {"invalid_json": 0, "phrases_not_in_post": 0}
    with open(cache, "a", encoding="utf-8") as f:
        for r in rows:
            messages = build_messages(r["text"], examples)
            key = hashlib.sha256(json.dumps([model, messages], ensure_ascii=False).encode()).hexdigest()
            if key not in seen:
                seen[key] = chat(messages)
                f.write(
                    json.dumps({"key": key, "id": r["id"], "answer": seen[key]}, ensure_ascii=False) + "\n"
                )
                f.flush()
            spans, missing, valid = parse_answer(seen[key], r["text"], labels)
            stats["invalid_json"] += not valid
            stats["phrases_not_in_post"] += missing
            preds.append(spans_to_tags(tokenize(r["text"]), spans))
    return preds, stats


def main() -> None:
    ap = argparse.ArgumentParser(description="M1 baseline: zero-shot / few-shot LLM")
    ap.add_argument("--config", default="m1_llm")
    ap.add_argument("--backend", choices=["local", "api"])
    ap.add_argument("--model")
    ap.add_argument("--base-url")
    ap.add_argument("--shots", type=int, default=0, help="number of examples in the prompt (0 = zero-shot)")
    ap.add_argument("--limit", type=int, help="first N test rows only (quick check)")
    ap.add_argument(
        "--allow-upload", action="store_true", help="confirm that post text may leave this machine"
    )
    ap.add_argument("--output-dir")
    a = ap.parse_args()
    cfg = load_config(a.config)
    backend = a.backend or cfg["backend"]
    bc = {**cfg[backend], **({"model": a.model} if a.model else {})}
    if a.base_url:
        bc["base_url"] = a.base_url
    if not bc["model"]:
        raise SystemExit("choose a model with --model")
    test = read_rows(ROOT / cfg["data"]["test"])[: a.limit]
    examples = pick_examples(read_rows(ROOT / cfg["data"]["train"]), a.shots, cfg["seed"]) if a.shots else []
    if backend == "api":
        if not a.allow_upload:
            raise SystemExit(
                f"this sends {len(test)} posts to {bc['base_url']}; add --allow-upload if that is approved"
            )
        key = os.environ.get("LLM_API_KEY")
        if not key:
            raise SystemExit("set LLM_API_KEY")
        chat = api_chat(bc, bc["max_new_tokens"], key)
    else:
        chat = local_chat(bc, bc["max_new_tokens"])
    name = re.sub(r"[^\w.-]+", "_", bc["model"]) + f"_{a.shots}shot"
    out_dir = artifact_path(a.output_dir or cfg["output_dir"]) / name
    preds, stats = tag_rows(test, chat, examples, cfg["labels"], out_dir / "responses.jsonl", bc["model"])
    result = {
        "model": report(test, preds),
        "synthetic": evaluated_without_gold(test),
        "answers": stats,
        "config": {
            "backend": backend,
            "model": bc["model"],
            "shots": a.shots,
            "example_ids": [e["id"] for e in examples],
            "limit": a.limit,
            "system_prompt": SYSTEM,
        },
        "n": {"test": len(test)},
    }
    write_report(out_dir, result, test, preds)
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
