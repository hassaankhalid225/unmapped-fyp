"""ML adapters: fallbacks without artifacts, and real M4/M5 models via the registry."""

from datetime import datetime
from pathlib import Path

import pytest

from app.core.config import settings
from app.ml import adapters


@pytest.fixture
def artifacts(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "ml_artifacts_dir", str(tmp_path))
    adapters.travel_time_corrector.cache_clear()
    adapters.visit_duration_predictor.cache_clear()
    yield tmp_path
    adapters.travel_time_corrector.cache_clear()
    adapters.visit_duration_predictor.cache_clear()


def test_fallbacks_without_artifacts(artifacts):
    tt = adapters.travel_time_corrector()
    assert tt.version == "fallback"
    assert tt.correct([[0, 100], [100, 0]], [[0, 1000], [1000, 0]], "public") == [[0, 135], [135, 0]]
    vd = adapters.visit_duration_predictor()
    assert vd.predict("lake", None) == 75 and vd.predict("lake", 30) == 30
    status = adapters.model_status()
    assert status["serving"] == {"m4_travel_time": "fallback", "m5_visit_duration": "fallback"}


def test_trained_models_are_served(artifacts, monkeypatch):
    pytest.importorskip("lightgbm")
    pytest.importorskip("unmapped_ml")
    monkeypatch.setenv("UNMAPPED_ML_ARTIFACTS", str(artifacts))
    from unmapped_ml.config import load_config
    from unmapped_ml.registry import register
    from unmapped_ml.tabular.lgbm import save
    from unmapped_ml.travel_time import train as m4
    from unmapped_ml.visit_duration import train as m5

    b4, s4, met4 = m4.train(m4.synthetic(800), load_config("m4_travel_time"))
    save(b4, s4, artifacts / "tabular", metrics=met4, extra={"min_factor": 0.8, "max_factor": 4.0})
    register("m4_travel_time", artifacts / "tabular" / "m4_travel_time.txt", artifacts=artifacts)
    b5, s5, met5 = m5.train(m5.synthetic(800), load_config("m5_visit_duration"))
    save(b5, s5, artifacts / "tabular", metrics=met5)
    register("m5_visit_duration", artifacts / "tabular" / "m5_visit_duration.txt", artifacts=artifacts)

    tt = adapters.travel_time_corrector()
    assert tt.version.startswith("m4_travel_time-")
    secs = tt.correct(
        [[0, 1800], [1800, 0]], [[0, 30000], [30000, 0]], "car", points=[(34.78, 72.36), (34.80, 72.57)],
        when=datetime(2025, 7, 6, 12),
    )  # fmt: skip
    assert secs[0][0] == 0 and 1800 * 0.8 <= secs[0][1] <= 1800 * 4
    vd = adapters.visit_duration_predictor()
    assert vd.version.startswith("m5_visit_duration-")
    assert 10 <= vd.predict("lake", 45, access_difficulty=3, when=datetime(2025, 7, 6, 10)) <= 360
    assert adapters.model_status()["registered"]["m4_travel_time"]["version"] == tt.version


def test_synthetic_travel_model_never_promises_a_faster_drive_than_the_fallback():
    pytest.importorskip("unmapped_ml")

    class Fast:
        def predict(self, x):
            return [-0.2] * len(x)

    points, when = [(34.78, 72.36), (34.80, 72.57)], datetime(2027, 1, 15, 10)
    args = ([[0, 1000], [1000, 0]], [[0, 9000], [9000, 0]], "car")
    meta = {"features": ["osrm_s"]}
    real = adapters.TravelTimeCorrector(Fast(), meta).correct(*args, points=points, when=when)
    synthetic = adapters.TravelTimeCorrector(Fast(), {**meta, "synthetic": True}).correct(
        *args, points=points, when=when
    )
    assert real[0][1] == 818 and synthetic == adapters.TravelTimeCorrector().correct(*args)


def test_committed_models_load(monkeypatch, artifacts):
    pytest.importorskip("lightgbm")
    repo = Path(__file__).parents[4] / "ml" / "artifacts"
    if not (repo / "registry.json").exists():
        pytest.skip("ml/artifacts is not in this checkout")
    monkeypatch.setattr(settings, "ml_artifacts_dir", str(repo))
    assert adapters.travel_time_corrector().version.startswith("m4_travel_time-")
    assert adapters.visit_duration_predictor().version.startswith("m5_visit_duration-")


@pytest.mark.parametrize("configured", [None, "", "1234", "ChangeMe123"])
def test_demo_admin_password_never_works_in_production(configured):
    from scripts.seed import DEMO_PASSWORDS, resolve_admin_password

    locked = resolve_admin_password(configured, "production")
    assert locked not in DEMO_PASSWORDS and len(locked) >= 32
    assert resolve_admin_password("a-real-password", "production") == "a-real-password"
    assert resolve_admin_password(None, "local") == "1234"
