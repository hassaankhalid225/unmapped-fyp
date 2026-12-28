"""Paper baselines for M1: BiLSTM-CRF and the zero-/few-shot LLM (no network, no download)."""

import json

import pytest

from unmapped_ml.data.synthetic import Generator
from unmapped_ml.ner.bio import LABELS, example_from_spans

torch = pytest.importorskip("torch")
from unmapped_ml.ner import bilstm, llm

TYPES = ["PLACE", "ANCHOR", "ROUTE_HINT"]
TEXT = "Kalami dost Kalam se 20 min upar Zero Point gaye, Kalam wapis"


def _rows(n: int, source: str = "synthetic") -> list[dict]:
    return [
        example_from_spans(
            p["text"], [tuple(s) for s in p["spans"]], id=p["id"], script=p["script"], label_source=source
        )
        for p in Generator(seed=0).corpus(n)
    ]


def test_bilstm_learns_and_reports(tmp_path):
    rows = _rows(160)
    paths = {}
    for name, part in (("train", rows[:120]), ("dev", rows[120:140]), ("test", rows[140:])):
        paths[name] = str(tmp_path / f"{name}.jsonl")
        with open(paths[name], "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in part)
    cfg = bilstm.load_config("m1_bilstm")
    cfg["data"], cfg["output_dir"] = paths, str(tmp_path / "out")
    cfg["train"].update(epochs=8, batch_size=16, learning_rate=0.005)
    result = bilstm.run(cfg, exclude_sources=set())
    assert result["history"][-1]["train_loss"] < result["history"][0]["train_loss"]
    assert result["model"]["overall"]["f1"] > 0.3 and result["synthetic"] is True
    assert len((tmp_path / "out" / "test_predictions.jsonl").read_text(encoding="utf-8").splitlines()) == 20


def test_bilstm_prediction_does_not_depend_on_the_batch():
    rows = _rows(12)
    vocab = bilstm.Vocab.build(rows, 1)
    torch.manual_seed(0)
    m = {"word_dim": 8, "char_dim": 6, "char_filters": 5, "hidden": 8, "dropout": 0.0}
    model = bilstm.BiLSTMCRF(len(vocab.words), len(vocab.chars), LABELS, m)
    assert bilstm.predict(model, rows, vocab, 12) == bilstm.predict(model, rows, vocab, 1)


def test_llm_answer_is_matched_to_whole_words_and_inventions_are_dropped():
    answer = """Here you go: [{"text": "kalam", "label": "ANCHOR"}, {"text": "20 min upar", "label": "ROUTE_HINT"},
      {"text": "Zero Point", "label": "place"}, {"text": "Kalam", "label": "ANCHOR"},
      {"text": "Mahodand Lake", "label": "PLACE"}, {"text": "dost", "label": "PERSON"}]"""
    spans, missing, valid = llm.parse_answer(answer, TEXT, TYPES)
    assert [(TEXT[s:e], lab) for s, e, lab in spans] == [
        ("Kalam", "ANCHOR"), ("20 min upar", "ROUTE_HINT"), ("Zero Point", "PLACE"), ("Kalam", "ANCHOR"),
    ]  # fmt: skip
    assert spans[0][0] == TEXT.index("Kalam se") and missing == 1 and valid
    assert llm.parse_answer("no places", TEXT, TYPES) == ([], 0, False)
    assert llm.parse_answer("[]", TEXT, TYPES) == ([], 0, True)


def test_llm_examples_prefer_gold_and_answers_are_cached(tmp_path):
    train = [*_rows(20), *_rows(8, "gold")]
    examples = llm.pick_examples(train, 5, seed=1)
    assert len(examples) == 5 and {e["label_source"] for e in examples} == {"gold"}
    calls = []

    def perfect(messages):
        calls.append(messages)
        return llm._answer(next(r for r in rows if r["text"] == messages[-1]["content"]))

    rows = _rows(15)
    args = (rows, perfect, examples, TYPES, tmp_path / "responses.jsonl", "fake")
    preds, stats = llm.tag_rows(*args)
    assert preds == [r["tags"] for r in rows] and stats == {"invalid_json": 0, "phrases_not_in_post": 0}
    n = len(calls)
    assert llm.tag_rows(*args)[0] == preds and len(calls) == n


def test_api_retries_rate_limits_but_stops_on_a_bad_key():
    httpx = pytest.importorskip("httpx")
    codes = [429, 200, 401]

    def handler(request):
        assert request.headers["authorization"] == "Bearer k"
        return httpx.Response(codes.pop(0), json={"choices": [{"message": {"content": "[]"}}]})

    cfg = {"base_url": "http://llm.test/v1", "model": "m", "timeout_s": 1, "max_retries": 2}
    client = httpx.Client(transport=httpx.MockTransport(handler))
    chat = llm.api_chat(cfg, 10, "k", client=client, sleep=lambda s: None)
    assert chat([]) == "[]"
    with pytest.raises(httpx.HTTPStatusError):
        chat([])
