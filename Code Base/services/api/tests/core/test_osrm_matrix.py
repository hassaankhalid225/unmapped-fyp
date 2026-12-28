"""OSRM matrix + M4: the correction uses the trip date, and cached times never outlive a model."""

from datetime import datetime

import pytest

from app.core.config import settings
from app.integrations import osrm
from app.planner.models import GeoPoint

POINTS = [GeoPoint(34.78, 72.36), GeoPoint(34.80, 72.57)]


class FakeCorrector:
    def __init__(self, version: str, factor: int) -> None:
        self.version, self.factor, self.whens = version, factor, []

    def correct(self, seconds, meters, vehicle, *, points=None, when=None):
        self.whens.append(when)
        return [[s * self.factor for s in row] for row in seconds]


@pytest.fixture
def osrm_stub(monkeypatch):
    store: dict = {}

    class Response:
        def raise_for_status(self) -> None: ...

        def json(self) -> dict:
            return {"durations": [[0, 100], [100, 0]], "distances": [[0, 1000], [1000, 0]]}

    class Client:
        async def get(self, *args, **kwargs) -> Response:
            return Response()

    async def cache_get(key):
        return store.get(key)

    async def cache_set(key, value, ttl_s):
        store[key] = value

    monkeypatch.setattr(settings, "osrm_url", "http://osrm.test")
    monkeypatch.setattr(osrm, "http_client", Client)
    monkeypatch.setattr(osrm, "cache_get", cache_get)
    monkeypatch.setattr(osrm, "cache_set", cache_set)

    def use(corrector: FakeCorrector) -> FakeCorrector:
        monkeypatch.setattr(osrm, "travel_time_corrector", lambda: corrector)
        return corrector

    return use


async def test_new_model_version_does_not_reuse_cached_times(osrm_stub):
    when = datetime(2026, 7, 4, 10)
    osrm_stub(FakeCorrector("fallback", 1))
    assert (await osrm.build_matrix(POINTS, "car", when=when)).seconds[0][1] == 100
    osrm_stub(FakeCorrector("m4-new", 2))
    assert (await osrm.build_matrix(POINTS, "car", when=when)).seconds[0][1] == 200


async def test_correction_uses_the_trip_date_and_caches_per_season(osrm_stub):
    c = osrm_stub(FakeCorrector("m4", 1))
    july, january = datetime(2026, 7, 4, 10), datetime(2027, 1, 9, 10)
    await osrm.build_matrix(POINTS, "car", when=july)
    await osrm.build_matrix(POINTS, "car", when=july)  # cached
    await osrm.build_matrix(POINTS, "car", when=january)
    assert c.whens == [july, january]
