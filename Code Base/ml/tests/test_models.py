"""Model layer: CRF, M2 baseline + fallbacks, tabular trainers, registry, pipeline.

Transformer fine-tuning runs end-to-end only with RUN_SLOW=1 (CPU is slow); the
CRF maths and ONNX-free serving logic are always tested.
"""

import itertools
import json
import os
from datetime import datetime
from functools import partial

import numpy as np
import pytest

from unmapped_ml.classifier.baseline import M2Baseline, evaluate
from unmapped_ml.classifier.features import CLASSES, TABULAR, build_rows, mention_key
from unmapped_ml.classifier.infer import HiddenSpotScorer
from unmapped_ml.config import load_config
from unmapped_ml.credibility.infer import CredibilityScorer
from unmapped_ml.data.synthetic import Generator
from unmapped_ml.geocode.gazetteer import GazEntry, Gazetteer
from unmapped_ml.ner.bio import LABELS
from unmapped_ml.ner.crf import allowed_transitions, viterbi_numpy
from unmapped_ml.travel_time.features import od_features, to_seconds
from unmapped_ml.visit_duration.features import to_minutes, visit_features

GAZ = Gazetteer(
    [GazEntry("Malam Jabba", 34.7997, 72.5717, "town"), GazEntry("Mingora", 34.7795, 72.3625, "town")]
)


def test_bio_constraints_forbid_invalid_transitions():
    start, trans = allowed_transitions(LABELS)
    i = {lab: k for k, lab in enumerate(LABELS)}
    assert not start[i["I-PLACE"]] and start[i["B-PLACE"]]
    assert not trans[i["O"], i["I-PLACE"]] and not trans[i["B-ANCHOR"], i["I-PLACE"]]
    assert trans[i["B-PLACE"], i["I-PLACE"]] and trans[i["I-PLACE"], i["I-PLACE"]]


def test_viterbi_matches_brute_force():
    rng = np.random.default_rng(0)
    n_tags, t_len = 3, 4
    em, start, trans, end = (
        rng.normal(size=(t_len, n_tags)),
        rng.normal(size=n_tags),
        rng.normal(size=(n_tags, n_tags)),
        rng.normal(size=n_tags),
    )

    def score(path):
        s = start[path[0]] + em[0, path[0]] + end[path[-1]]
        return s + sum(trans[path[k - 1], path[k]] + em[k, path[k]] for k in range(1, t_len))

    best = max(itertools.product(range(n_tags), repeat=t_len), key=score)
    assert viterbi_numpy(em, start, trans, end) == list(best)


def test_torch_crf_nll_is_a_proper_log_likelihood():
    torch = pytest.importorskip("torch")
    from unmapped_ml.ner.crf import make_crf

    labels = ["O", "B-PLACE", "I-PLACE"]
    crf = make_crf(labels)
    with torch.no_grad():
        crf.trans.normal_()
    em = torch.randn(1, 3, 3)
    mask = torch.ones(1, 3, dtype=torch.bool)
    # probabilities of every valid path must sum to 1
    total = 0.0
    for path in itertools.product(range(3), repeat=3):
        nll = crf.nll(em, torch.tensor([path]), mask)
        total += float(torch.exp(-nll))
    assert abs(total - 1.0) < 1e-4
    assert crf.decode(em, mask)[0][0] != 2  # never starts with I-


def test_m2_features_link_scripts_and_baseline_learns():
    assert mention_key("Zero Point") == mention_key("زیرو پوائنٹ")
    rows = build_rows(Generator(seed=5).corpus(500), GAZ)
    assert {r["label"] for r in rows} <= set(CLASSES) and len(rows[0]["tabular"]) == len(TABULAR)
    train, test = rows[:350], rows[350:]
    model = M2Baseline().fit(train)
    probs, worthy = model.predict_proba(test)
    assert probs.shape == (len(test), 3) and np.allclose(probs.sum(1), 1)
    assert evaluate(test, probs, worthy)["macro_f1"] > 0.6


def test_m2_scorer_falls_back_to_heuristic():
    rows = build_rows(
        [
            {
                "id": "x",
                "text": "hidden quiet Zero Point, jeep track",
                "mentions": [{"start": 13, "end": 23, "text": "Zero Point"}],
            }
        ],
        GAZ,
    )
    pred = HiddenSpotScorer().predict(rows)[0]
    assert (
        pred.model_version == "heuristic_v1"
        and pred.label in CLASSES
        and abs(sum(pred.probs.values()) - 1) < 1e-6
    )


def test_tabular_trainers_and_serving_contract(tmp_path):
    from unmapped_ml.credibility import safety
    from unmapped_ml.credibility import train as m3
    from unmapped_ml.tabular.lgbm import predict_rows, save
    from unmapped_ml.travel_time import train as m4
    from unmapped_ml.visit_duration import train as m5

    booster, metrics = m3.train(m3.synthetic(500), load_config("m3_credibility"))
    assert metrics["auc"] > 0.8 and booster.calibration["x"]
    model_path = tmp_path / "m3.txt"
    m3.save(
        booster,
        m3.spec_from(load_config("m3_credibility")),
        tmp_path,
        metrics=metrics,
        extra={"calibration": booster.calibration},
    )
    scorer = CredibilityScorer(tmp_path / "m3_credibility.txt")
    p, contrib = scorer.score(m3.synthetic(1, seed=9).drop(columns=["is_real"]).iloc[0].to_dict())
    assert 0 <= p <= 1 and "distinct_authors" in contrib
    assert not model_path.exists()

    b4, spec4, met4 = m4.train(m4.synthetic(1500), load_config("m4_travel_time"))
    assert met4["mape_model"] < met4["mape_osrm"]
    save(b4, spec4, tmp_path, metrics=met4)
    meta = json.loads((tmp_path / "m4_travel_time.meta.json").read_text())
    when = datetime(2025, 7, 6, 12)
    row = od_features(1800, 30000, "public", when, (34.8, 72.4, 900.0), (34.9, 72.5, 2400.0))
    lr = float(predict_rows(b4, meta, [row])[0])
    assert 1800 * 0.8 <= to_seconds(1800, lr) <= 1800 * 4

    b5, _, met5 = m5.train(m5.synthetic(1500), load_config("m5_visit_duration"))
    assert met5["mae_min_model"] < met5["mae_min_category_median"]
    vf = visit_features("lake", access_difficulty=3, group_size=4, pace="relaxed", when=when)
    assert 10 <= to_minutes(float(b5.predict(np.asarray([[np.nan] * len(vf)]))[0])) <= 360

    _, _, met_s = safety.train(safety.synthetic(800), load_config("m3_credibility")["safety"])
    assert met_s["qwk"] > 0.5


def test_registry_records_versions(tmp_path):
    from unmapped_ml.registry import load_registry, register

    f = tmp_path / "x.txt"
    f.write_text("model")
    e = register("m9", f, metrics={"auc": 0.9}, artifacts=tmp_path)
    assert e["path"] == "x.txt" and len(e["sha256"]) == 64
    assert load_registry(tmp_path)["m9"]["metrics"]["auc"] == 0.9


@pytest.mark.parametrize(
    ("sources", "expected"),
    [([], True), (["synthetic"], True), (["gold", "synthetic"], True), (["gold", "gold"], False)],
)
def test_only_a_gold_test_set_counts_as_real(sources, expected):
    from unmapped_ml.registry import evaluated_without_gold

    assert evaluated_without_gold([{"label_source": s} for s in sources]) is expected


def test_m2_baseline_run_on_synthetic_data_is_flagged(tmp_path, monkeypatch):
    from unmapped_ml import registry
    from unmapped_ml.classifier import baseline
    from unmapped_ml.data.build import build

    build(gold=[], weak=[], synthetic=Generator(seed=0).corpus(200), gaz=GAZ, out_dir=tmp_path)
    cfg = load_config("m2_classifier")
    cfg["data"] = {k: str(tmp_path / f"m2_{k}.jsonl") for k in ("train", "dev", "test")}
    cfg["output_dir"] = str(tmp_path / "out")
    entries = {}
    monkeypatch.setattr(baseline, "load_config", lambda _: cfg)
    monkeypatch.setattr(registry, "register", lambda name, *_, extra, **__: entries.update({name: extra}))
    monkeypatch.setattr("sys.argv", ["train-m2-baseline"])
    baseline.main()
    assert entries["m2_baseline"]["synthetic"] is True


@pytest.mark.skipif(
    os.environ.get("RUN_SLOW") != "1", reason="set RUN_SLOW=1 to fine-tune a tiny transformer on CPU"
)
def test_ner_end_to_end_tiny_model(tmp_path, monkeypatch):
    pytest.importorskip("transformers")
    from unmapped_ml import registry
    from unmapped_ml.data.build import build
    from unmapped_ml.ner import train as ner_train
    from unmapped_ml.ner.infer import OnnxNER
    from unmapped_ml.testing import make_tiny_model

    data = tmp_path / "data"
    build(gold=[], weak=[], synthetic=Generator(seed=0).corpus(200), gaz=GAZ, out_dir=data)
    tiny = make_tiny_model(tmp_path / "tiny", [r["text"] for r in Generator(seed=0).corpus(200)])
    cfg = load_config("m1_ner")
    cfg["model_name"] = str(tiny)
    cfg["data"] = {k: str(data / f"ner_{k}.jsonl") for k in ("train", "dev", "test")}
    cfg["train"].update(epochs=1, batch_size=8)
    cfg["output_dir"] = str(tmp_path / "out")
    # paths.ARTIFACTS is read at import, so an env var set here would be ignored and this
    # tiny model would overwrite the real m1_ner registry entry
    art = tmp_path / "art"
    monkeypatch.setattr(registry, "register", partial(registry.register, artifacts=art))
    result = ner_train.run(cfg, exclude_sources=set(), max_train=80, export=True)
    assert result["onnx"]["parity_max_abs_diff"] < 1e-3
    assert registry.load_registry(art)["m1_ner"]["synthetic"] is True
    out = OnnxNER(tmp_path / "out" / "onnx")("Malam Jabba se 20 min upar Zero Point")
    assert isinstance(out.spans, list)
