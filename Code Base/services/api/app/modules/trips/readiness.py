"""Trip readiness: a go / caution / no-go check before leaving, and a packing list.

Pure rules over the trip's own data (forecast, hazard alerts, stops, vehicle, dates). No LLM,
no network. Hazard alerts always win over everything else (AGENTS.md §2.5).

Why this exists: in the January 2022 Murree snowstorm people died of cold and carbon monoxide
in stranded cars. Most of those deaths needed nothing more than a warning and the right kit.
All thresholds live in `READINESS` so they can be tuned in one place.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import Final, Literal

Verdict = Literal["go", "caution", "no_go"]
Level = Literal["info", "caution", "no_go"]


@dataclass(frozen=True, slots=True)
class Thresholds:
    cold_c: float = 8.0  # warm layers
    freezing_c: float = 0.0  # snow kit, antifreeze
    severe_cold_c: float = -8.0  # stranded-car risk
    rain_mm: float = 15.0  # rain gear
    heavy_rain_mm: float = 35.0  # landslide / flash-flood caution
    hard_access: int = 4  # access_difficulty that needs a 4x4
    winter_months: frozenset[int] = frozenset({12, 1, 2})


READINESS: Final = Thresholds()

# WMO weather codes (Open-Meteo).
SNOW_CODES: Final = frozenset({71, 73, 75, 77, 85, 86})
HEAVY_SNOW_CODES: Final = frozenset({75, 86})
STORM_CODES: Final = frozenset({95, 96, 99})
FREEZING_RAIN_CODES: Final = frozenset({56, 57, 66, 67})

FOUR_BY_FOUR: Final = "suv_4x4"
DRIVEN: Final = frozenset({"car", "suv_4x4", "motorbike"})
TRAIL_LIKE: Final = frozenset({"trail", "meadow", "adventure", "waterfall"})
WATER_LIKE: Final = frozenset({"lake", "waterfall"})


# ------------------------------------------------------------------ inputs
@dataclass(frozen=True, slots=True)
class DayWeather:
    t_min: float | None = None
    t_max: float | None = None
    precip_mm: float | None = None
    code: int | None = None


@dataclass(frozen=True, slots=True)
class AlertInfo:
    title: str
    severity: str  # info | warning | danger
    type: str


@dataclass(frozen=True, slots=True)
class ReadinessInput:
    start_date: date
    days: int
    people: int
    vehicle_type: str
    weather: Sequence[DayWeather] = ()
    alerts: Sequence[AlertInfo] = ()
    categories: frozenset[str] = frozenset()
    max_access_difficulty: int = 1
    has_tier_c: bool = False
    hidden_spots: int = 0


# ----------------------------------------------------------------- outputs
@dataclass(frozen=True, slots=True)
class Reason:
    level: Level
    code: str
    message: str


@dataclass(frozen=True, slots=True)
class PackItem:
    key: str
    label: str
    why: str | None = None
    qty: int | None = None
    essential: bool = False


@dataclass(frozen=True, slots=True)
class PackSection:
    key: str
    title: str
    items: list[PackItem] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class Readiness:
    verdict: Verdict
    headline: str
    reasons: list[Reason]
    packing: list[PackSection]
    safety_tips: list[str]
    min_temp_c: float | None
    snow_expected: bool


# --------------------------------------------------------------- helpers
def _months(start: date, days: int) -> set[int]:
    return {date.fromordinal(start.toordinal() + d).month for d in range(max(1, days))}


def _min(vals: Iterable[float | None]) -> float | None:
    xs = [v for v in vals if v is not None]
    return min(xs) if xs else None


def _max(vals: Iterable[float | None]) -> float | None:
    xs = [v for v in vals if v is not None]
    return max(xs) if xs else None


_RANK: Final[dict[Level, int]] = {"info": 0, "caution": 1, "no_go": 2}
_HEADLINES: Final[dict[Verdict, str]] = {
    "go": "Good to go. Conditions look fine for this trip.",
    "caution": "Go with care. Read the warnings below before you leave.",
    "no_go": "Do not travel on this plan right now. Re-route or change dates.",
}


# ------------------------------------------------------------------ rules
def assess(inp: ReadinessInput, t: Thresholds = READINESS) -> list[Reason]:
    """Every rule that fires, most serious first."""
    out: list[Reason] = []
    driven = inp.vehicle_type in DRIVEN
    not_4x4 = inp.vehicle_type != FOUR_BY_FOUR
    codes = {w.code for w in inp.weather if w.code is not None}
    t_min = _min(w.t_min for w in inp.weather)
    rain = _max(w.precip_mm for w in inp.weather)

    # 1. Official hazard alerts always override (AGENTS.md §2.5).
    for a in inp.alerts:
        if a.severity == "danger":
            out.append(Reason("no_go", f"alert_{a.type}", f"Danger alert on your route: {a.title}"))
        elif a.severity == "warning":
            out.append(Reason("caution", f"alert_{a.type}", f"Warning on your route: {a.title}"))

    # 2. Snow and ice.
    if codes & HEAVY_SNOW_CODES and not_4x4 and driven:
        out.append(
            Reason(
                "no_go",
                "heavy_snow_no_4x4",
                "Heavy snow is forecast. Hill-station entry is often closed in snow, and only 4x4 "
                "vehicles with chains should attempt the climb.",
            )
        )
    elif codes & SNOW_CODES:
        out.append(
            Reason(
                "caution",
                "snow",
                "Snow is forecast. Carry chains, start early, and turn back if traffic stops moving.",
            )
        )
    if codes & FREEZING_RAIN_CODES:
        out.append(
            Reason("caution", "black_ice", "Freezing rain is forecast. Expect black ice on shaded bends.")
        )
    if t_min is not None and t_min <= t.severe_cold_c:
        out.append(
            Reason(
                "caution",
                "severe_cold",
                f"Night temperatures near {round(t_min)}°C. Never sleep in a running car: snow "
                "can block the exhaust and fill the car with carbon monoxide.",
            )
        )

    # 3. Rain, storms, landslides.
    if rain is not None and rain >= t.heavy_rain_mm:
        out.append(
            Reason(
                "caution",
                "heavy_rain",
                f"Up to {round(rain)} mm of rain in a day. Landslides and flash floods are likely "
                "on mountain roads; avoid riverbanks and nullahs.",
            )
        )
    if codes & STORM_CODES:
        out.append(
            Reason("caution", "thunderstorm", "Thunderstorms are forecast. Stay off open ridges after noon.")
        )

    # 4. Vehicle and terrain.
    if inp.max_access_difficulty >= t.hard_access and inp.vehicle_type in {"car", "public"}:
        out.append(
            Reason(
                "caution",
                "rough_access",
                "Some stops have rough jeep tracks. Hire a local jeep there instead of taking a car.",
            )
        )
    months = _months(inp.start_date, inp.days)
    if inp.vehicle_type == "motorbike" and months & t.winter_months:
        out.append(
            Reason("caution", "winter_motorbike", "Motorbike travel in winter is risky on icy hill roads.")
        )
    if inp.has_tier_c:
        out.append(
            Reason(
                "caution",
                "tier_c",
                "Your plan includes a spot rated for experienced travellers only. Take a guide.",
            )
        )

    # 5. Helpful notes.
    if months & t.winter_months:
        out.append(
            Reason("info", "short_days", "Winter days are short. Plan to reach your stay before sunset.")
        )
    if inp.hidden_spots:
        out.append(
            Reason(
                "info",
                "offline",
                "Hidden spots often have no signal. Download this trip for offline use before you leave.",
            )
        )
    if driven:
        out.append(Reason("info", "fuel", "Fill the tank in the last big town; pumps are scarce higher up."))

    out.sort(key=lambda r: -_RANK[r.level])
    return out


def verdict_of(reasons: Sequence[Reason]) -> Verdict:
    worst = max((_RANK[r.level] for r in reasons), default=0)
    return "no_go" if worst == 2 else "caution" if worst == 1 else "go"


def packing_list(inp: ReadinessInput, t: Thresholds = READINESS) -> list[PackSection]:
    """A checklist that grows with the cold, the rain, the terrain and the group size."""
    days, people = max(1, inp.days), max(1, inp.people)
    driven = inp.vehicle_type in DRIVEN
    codes = {w.code for w in inp.weather if w.code is not None}
    t_min = _min(w.t_min for w in inp.weather)
    rain = _max(w.precip_mm for w in inp.weather) or 0.0
    winter = bool(_months(inp.start_date, inp.days) & t.winter_months)
    cold = winter or (t_min is not None and t_min <= t.cold_c)
    freezing = (t_min is not None and t_min <= t.freezing_c) or bool(codes & SNOW_CODES)
    wet = rain >= t.rain_mm or bool(codes & STORM_CODES)
    trail = bool(inp.categories & TRAIL_LIKE) or inp.max_access_difficulty >= 3
    water = bool(inp.categories & WATER_LIKE)

    docs = [
        PackItem(
            "cnic",
            "CNIC (original) for every adult",
            "Checkposts on northern roads ask for it",
            essential=True,
        ),
        PackItem(
            "cash",
            "Cash in small notes",
            "ATMs are rare and often out of service in the valleys",
            essential=True,
        ),
        PackItem("bookings", "Hotel and transport confirmations (screenshots)", "Works without signal"),
        PackItem("emergency_card", "Emergency contacts written on paper", "In case your phone dies"),
    ]
    if driven:
        docs.insert(1, PackItem("licence", "Driving licence and vehicle registration", essential=True))

    clothes = [
        PackItem("socks", "Socks (pairs)", qty=(days + 1) * people),
        PackItem("shoes", "Comfortable walking shoes"),
        PackItem("sun", "Sunglasses and a cap", "UV is stronger at altitude"),
    ]
    if cold:
        clothes += [
            PackItem("thermals", "Thermal inner layers", qty=people, essential=freezing),
            PackItem("jacket", "Warm jacket", qty=people, essential=True),
            PackItem("beanie_gloves", "Beanie and gloves", qty=people),
        ]
    else:
        clothes.append(PackItem("light_layer", "Light fleece or sweater", "Evenings get cool in the hills"))
    if freezing:
        clothes += [
            PackItem("snow_boots", "Waterproof boots with grip", "Packed snow and ice", essential=True),
            PackItem("wool_socks", "Wool socks (pairs)", qty=2 * people),
        ]
    if wet:
        clothes.append(PackItem("rain", "Rain jacket or poncho", qty=people, essential=True))
    if water:
        clothes.append(PackItem("change", "Spare set of clothes", "Lakes and waterfalls get you wet"))

    health = [
        PackItem("meds", "Personal medicines (enough for the whole trip)", essential=True),
        PackItem("first_aid", "First-aid kit with bandages and painkillers", essential=True),
        PackItem("motion", "Motion-sickness tablets", "Mountain roads have many hairpin bends"),
        PackItem("ors", "ORS sachets", qty=days * people),
        PackItem("sunscreen", "Sunscreen SPF 50"),
        PackItem("sanitizer", "Hand sanitizer and tissues"),
    ]
    if cold:
        health.append(PackItem("lip_balm", "Lip balm and moisturiser", "Cold, dry air"))

    gear = [
        PackItem("power_bank", "Power bank (charged)", essential=True),
        PackItem("torch", "Torch or headlamp", "Power cuts and dark car parks"),
        PackItem("bottle", "Refillable water bottle", qty=people),
        PackItem("trash_bag", "Bag for your rubbish", "Leave no trace at hidden spots"),
        PackItem("prayer_mat", "Travel prayer mat"),
    ]
    if trail:
        gear += [
            PackItem("daypack", "Small daypack"),
            PackItem("poles", "Trekking pole", "Steep and loose trails"),
        ]
    if cold:
        gear.append(PackItem("thermos", "Thermos for tea", "Hot drinks keep you warm on the road"))

    sections = [
        PackSection("documents", "Documents & money", docs),
        PackSection("clothing", "Clothing", clothes),
        PackSection("health", "Health", health),
        PackSection("gear", "Gear", gear),
    ]

    if driven:
        car = [
            PackItem("fuel_full", "Full tank before the climb", essential=True),
            PackItem("spare_tyre", "Spare tyre, jack and wrench checked", essential=True),
            PackItem("tow_rope", "Tow rope"),
        ]
        if freezing:
            car += [
                PackItem("chains", "Snow chains", "Often required to pass in snow", essential=True),
                PackItem("shovel", "Small shovel", "Keep the exhaust pipe clear of snow"),
                PackItem("antifreeze", "Antifreeze in the radiator", essential=True),
                PackItem("blanket", "Blankets in the car", qty=people, essential=True),
            ]
        sections.append(PackSection("vehicle", "Vehicle", car))

    food = [
        PackItem("snacks", "Dry snacks (dates, nuts, biscuits)", "Roads close for hours without warning"),
        PackItem("water", "Drinking water (litres)", qty=2 * people),
    ]
    sections.append(PackSection("food", "Food & water", food))
    return sections


def safety_tips(inp: ReadinessInput, t: Thresholds = READINESS) -> list[str]:
    tips = [
        "Share your live location with family from the trip menu before you set off.",
        "Save emergency numbers: Rescue 1122, Motorway Police 130, Police 15.",
    ]
    codes = {w.code for w in inp.weather if w.code is not None}
    t_min = _min(w.t_min for w in inp.weather)
    if codes & SNOW_CODES or (t_min is not None and t_min <= t.freezing_c):
        tips += [
            "If you get stuck in snow, run the heater only 10 minutes an hour with a window open a crack.",
            "Keep the exhaust pipe clear of snow at all times.",
            "Stay with your vehicle unless help is within sight.",
        ]
    if (_max(w.precip_mm for w in inp.weather) or 0) >= t.rain_mm:
        tips.append("Do not cross flowing water on a road; it is deeper and faster than it looks.")
    return tips


def build_readiness(inp: ReadinessInput, t: Thresholds = READINESS) -> Readiness:
    reasons = assess(inp, t)
    verdict = verdict_of(reasons)
    codes = {w.code for w in inp.weather if w.code is not None}
    return Readiness(
        verdict=verdict,
        headline=_HEADLINES[verdict],
        reasons=reasons,
        packing=packing_list(inp, t),
        safety_tips=safety_tips(inp, t),
        min_temp_c=_min(w.t_min for w in inp.weather),
        snow_expected=bool(codes & SNOW_CODES),
    )
