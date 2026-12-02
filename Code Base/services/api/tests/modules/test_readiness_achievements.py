"""Trip readiness rules (go / caution / no-go, packing list) and explorer achievements."""

from __future__ import annotations

from datetime import date

import pytest

from app.modules.trips.readiness import (
    AlertInfo,
    DayWeather,
    ReadinessInput,
    build_readiness,
    packing_list,
)
from app.modules.users.achievements import BADGES, LEVELS, ExplorerStats, evaluate
from app.modules.users.service import achievements_out

SUMMER = date(2027, 6, 10)
WINTER = date(2027, 1, 8)


def _inp(**kw) -> ReadinessInput:
    base = {"start_date": SUMMER, "days": 3, "people": 2, "vehicle_type": "car"}
    return ReadinessInput(**{**base, **kw})


def _keys(sections) -> set[str]:
    return {i.key for s in sections for i in s.items}


# --------------------------------------------------------------- verdicts
def test_clear_summer_trip_is_go():
    r = build_readiness(_inp(weather=[DayWeather(t_min=16, t_max=27, precip_mm=0, code=1)] * 3))
    assert r.verdict == "go"
    assert all(x.level == "info" for x in r.reasons)
    assert r.snow_expected is False and r.min_temp_c == 16


def test_danger_alert_always_wins():
    r = build_readiness(
        _inp(
            weather=[DayWeather(t_min=18, code=0)],
            alerts=[AlertInfo("Kalam road closed by landslide", "danger", "landslide")],
        )
    )
    assert r.verdict == "no_go"
    assert r.reasons[0].code == "alert_landslide" and "Kalam" in r.reasons[0].message


def test_warning_alert_is_caution():
    r = build_readiness(_inp(alerts=[AlertInfo("Fog on expressway", "warning", "weather_warning")]))
    assert r.verdict == "caution"


@pytest.mark.parametrize(
    ("vehicle", "verdict"), [("car", "no_go"), ("suv_4x4", "caution"), ("public", "caution")]
)
def test_heavy_snow_depends_on_vehicle(vehicle, verdict):
    r = build_readiness(
        _inp(start_date=WINTER, vehicle_type=vehicle, weather=[DayWeather(t_min=-6, code=75)])
    )
    assert r.verdict == verdict
    assert r.snow_expected


def test_severe_cold_warns_about_carbon_monoxide():
    r = build_readiness(_inp(start_date=WINTER, weather=[DayWeather(t_min=-12, code=3)]))
    msg = next(x.message for x in r.reasons if x.code == "severe_cold")
    assert "carbon monoxide" in msg
    assert any("exhaust" in t for t in r.safety_tips)


def test_heavy_rain_storm_rough_access_and_tier_c():
    r = build_readiness(
        _inp(
            weather=[DayWeather(t_min=14, precip_mm=48, code=95)],
            max_access_difficulty=5,
            has_tier_c=True,
        )
    )
    codes = {x.code for x in r.reasons}
    assert {"heavy_rain", "thunderstorm", "rough_access", "tier_c"} <= codes
    assert r.verdict == "caution"
    levels = [x.level for x in r.reasons]
    assert levels == sorted(levels, key={"no_go": 0, "caution": 1, "info": 2}.get)


def test_winter_motorbike_and_offline_hint():
    r = build_readiness(_inp(start_date=WINTER, vehicle_type="motorbike", hidden_spots=2))
    codes = {x.code for x in r.reasons}
    assert {"winter_motorbike", "short_days", "offline", "fuel"} <= codes


def test_no_forecast_still_gives_a_plan():
    r = build_readiness(_inp(vehicle_type="public"))
    assert r.verdict == "go" and r.min_temp_c is None
    assert "fuel" not in {x.code for x in r.reasons}  # not driving
    assert r.packing


# ---------------------------------------------------------------- packing
def test_packing_scales_with_group_and_days():
    secs = packing_list(_inp(days=4, people=3))
    socks = next(i for s in secs for i in s.items if i.key == "socks")
    assert socks.qty == (4 + 1) * 3
    keys = _keys(secs)
    assert {"cnic", "cash", "licence", "fuel_full", "power_bank"} <= keys
    assert "chains" not in keys and "thermals" not in keys


def test_packing_for_snow_by_car():
    keys = _keys(packing_list(_inp(start_date=WINTER, weather=[DayWeather(t_min=-4, code=73)])))
    assert {"thermals", "snow_boots", "chains", "antifreeze", "blanket", "shovel", "thermos"} <= keys


def test_packing_public_transport_has_no_vehicle_section():
    secs = packing_list(_inp(vehicle_type="public", categories=frozenset({"trail", "lake"})))
    assert "vehicle" not in {s.key for s in secs}
    keys = _keys(secs)
    assert "licence" not in keys and {"poles", "daypack", "change"} <= keys


def test_rain_gear_when_wet():
    keys = _keys(packing_list(_inp(weather=[DayWeather(t_min=15, precip_mm=22, code=63)])))
    assert "rain" in keys


# ----------------------------------------------------------- achievements
def test_new_user_has_no_badges():
    rep = evaluate(ExplorerStats())
    assert rep.earned == 0 and rep.total == len(BADGES)
    assert rep.level == LEVELS[0][1] and rep.next_level == LEVELS[1][1]
    assert rep.badges_to_next_level == LEVELS[1][0]


def test_progress_is_capped_and_levels_rise():
    stats = ExplorerStats(
        checkins=40,
        hidden_checkins=6,
        distinct_places=12,
        distinct_categories=5,
        distinct_regions=2,
        lakes=3,
        reviews=1,
        trips_planned=1,
    )
    rep = evaluate(stats)
    by_key = {b.rule.key: b for b in rep.badges}
    assert by_key["first_steps"].progress == 1  # capped at target
    assert by_key["pathfinder"].earned and not by_key["unmapped_legend"].earned
    assert by_key["unmapped_legend"].progress == 6
    assert rep.earned == 9
    assert rep.level == "Pathfinder"
    assert rep.next_level == "Mountain Sage" and rep.badges_to_next_level == 1


def test_badge_keys_unique_and_stats_exist():
    keys = [b.key for b in BADGES]
    assert len(keys) == len(set(keys))
    fields = set(ExplorerStats.__dataclass_fields__)
    assert all(b.stat in fields and b.target > 0 for b in BADGES)


def test_achievements_out_shape():
    out = achievements_out(ExplorerStats(reviews=10, submissions=1, approved_submissions=1))
    earned = {b.key for b in out.badges if b.earned}
    assert {"storyteller", "trusted_voice", "scout", "cartographer"} == earned
    assert out.stats["reviews"] == 10 and out.earned == 4
