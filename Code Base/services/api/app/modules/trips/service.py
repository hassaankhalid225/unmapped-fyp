"""Trip generation, re-routing and offline bundles — orchestrates places, hazards, routing and the planner."""

from __future__ import annotations

import random
import uuid
from collections import defaultdict
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import (
    EMERGENCY_CONTACTS,
    ITINERARY_TIMEZONE,
    OFFLINE_BBOX_PADDING_DEG,
    OFFLINE_TILE_ZOOM,
)
from app.core.enums import SafetyTier
from app.core.errors import DomainValidationError, NotFoundError
from app.core.logging import logger
from app.core.validation import decode_cursor
from app.db.geo import wkt_point
from app.integrations.open_meteo import daily_forecast
from app.integrations.osrm import build_matrix, fetch_route_geometry
from app.ml.adapters import visit_duration_predictor
from app.modules.hazards.repository import HazardRepository
from app.modules.hazards.service import HazardService
from app.modules.places.repository import PlaceRepository
from app.modules.places.service import to_summary
from app.modules.regions.repository import RegionRepository
from app.modules.trips.models import ItineraryStop, ItineraryVersion, Trip
from app.modules.trips.readiness import AlertInfo, DayWeather, ReadinessInput, build_readiness
from app.modules.trips.repository import TripRepository
from app.modules.trips.schemas import (
    BudgetOut,
    DayOut,
    OfflineBundle,
    PackItemOut,
    PackSectionOut,
    ReadinessOut,
    ReadinessReasonOut,
    RerouteRequest,
    StopOut,
    TripCreate,
    TripDetail,
    TripListItem,
    TripSummary,
    WeatherDay,
)
from app.planner import GeoPoint, ItineraryOptimizer, Plan, PlannerRequest, PlannerSpot, PreviousPlan
from app.planner.constants import ML_PLANNING_TIME

TZ = ZoneInfo(ITINERARY_TIMEZONE)
_WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
_optimizer = ItineraryOptimizer()


def _hhmm(s: str) -> int:
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def opening_window(opening_hours: dict | None, day: date) -> tuple[int, int]:
    """(open_min, close_min) for that weekday; None/missing = always open; [] = closed."""
    if not opening_hours:
        return 0, 24 * 60
    ranges = opening_hours.get(_WEEKDAYS[day.weekday()])
    if ranges is None:
        return 0, 24 * 60
    if not ranges:
        return 0, 0
    return min(_hhmm(r[0]) for r in ranges), max(_hhmm(r[1]) for r in ranges)


def _at(day: date, minutes: int) -> datetime:
    return datetime.combine(day, time(0, 0), tzinfo=TZ) + timedelta(minutes=minutes)


def drop_blocked_stops(
    by_day: dict[int, list[StopOut]], blocked: set[uuid.UUID]
) -> tuple[dict[int, list[StopOut]], list[str]]:
    """Hazards override plans: remove stops an active danger alert now blocks, and say why."""
    if not blocked:
        return by_day, []
    kept: dict[int, list[StopOut]] = {}
    warnings: list[str] = []
    for day, stops in by_day.items():
        kept[day] = []
        for st in stops:
            if st.place.id in blocked:
                warnings.append(
                    f"Day {day + 1}: {st.place.name} removed due to an active hazard alert. Re-route suggested."
                )
            else:
                kept[day].append(st)
    return kept, warnings


class TripService:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session
        self.trips = TripRepository(session)
        self.places = PlaceRepository(session)
        self.hazards = HazardRepository(session)

    # ------------------------------------------------------------------ planning
    async def _planner_inputs(self, region_id: uuid.UUID, start_date: date, excluded: set[str]):
        rows = await self.places.candidates_for_trip(region_id, start_date.month)
        blocked = await self.hazards.blocked_place_ids([r.Place.id for r in rows])
        vdp = visit_duration_predictor()
        spots: list[PlannerSpot] = []
        rows_by_id = {}
        for r in rows:
            p = r.Place
            if p.id in blocked or str(p.id) in excluded:
                continue
            open_min, close_min = opening_window(p.opening_hours, start_date)
            if close_min <= open_min:
                continue
            spots.append(
                PlannerSpot(
                    id=str(p.id),
                    location=GeoPoint(r.lat, r.lng),
                    category=p.category.value,
                    visit_min=vdp.predict(
                        p.category.value,
                        p.visit_duration_min,
                        access_difficulty=p.access_difficulty,
                        popularity=p.popularity,
                        is_hidden=p.is_hidden,
                        when=datetime.combine(start_date, ML_PLANNING_TIME),
                    ),
                    credibility=p.credibility,
                    popularity=p.popularity,
                    is_hidden=p.is_hidden,
                    access_difficulty=p.access_difficulty,
                    open_min=open_min,
                    close_min=close_min,
                    entry_fee_pkr=p.entry_fee_pkr,
                )
            )
            rows_by_id[str(p.id)] = r
        return spots, rows_by_id

    async def _run_planner(
        self,
        trip: Trip,
        prefs: dict,
        *,
        locked: set[str],
        excluded: set[str],
        seed: int,
        previous: PreviousPlan | None,
    ) -> tuple[Plan, dict]:
        spots, rows_by_id = await self._planner_inputs(trip.region_id, trip.start_date, excluded)
        if not spots:
            raise DomainValidationError(
                "No verified places available for this region/season", code="no_places"
            )
        start = GeoPoint(prefs["start"]["lat"], prefs["start"]["lng"])
        matrix = await build_matrix(
            [start, *[s.location for s in spots]],
            prefs["vehicle_type"],
            when=datetime.combine(trip.start_date, ML_PLANNING_TIME),
        )
        req = PlannerRequest(
            start=start,
            days=trip.days,
            month=trip.start_date.month,
            pace=prefs["pace"],
            interests=frozenset(prefs.get("interests", [])),
            vehicle_type=prefs["vehicle_type"],
            budget_band=prefs["budget_band"],
            people=prefs.get("people", 1),
            locked_ids=frozenset(locked),
            excluded_ids=frozenset(excluded),
            seed=seed,
        )
        plan = _optimizer.plan(spots, req, previous=previous, matrix=matrix)
        return plan, rows_by_id

    async def _save_version(self, trip: Trip, version_no: int, plan: Plan, params: dict) -> ItineraryVersion:
        budget = plan.budget
        summary = {
            "total_travel_km": round(plan.total_travel_meters / 1000, 1),
            "total_travel_min": plan.total_travel_seconds // 60,
            "hidden_spots": plan.hidden_count,
            "stops": sum(len(d.stops) for d in plan.days),
            "budget_pkr": {
                "fuel": budget.fuel,
                "entry": budget.entry,
                "food": budget.food,
                "stay": budget.stay,
                "total": budget.total,
            }
            if budget
            else {"fuel": 0, "entry": 0, "food": 0, "stay": 0, "total": 0},
            "warnings": plan.warnings,
            "total_score": plan.total_score,
        }
        version = ItineraryVersion(trip_id=trip.id, version_no=version_no, params=params, summary=summary)
        for day in plan.days:
            d = trip.start_date + timedelta(days=day.day_index)
            for order, st in enumerate(day.stops):
                version.stops.append(
                    ItineraryStop(
                        day_index=day.day_index,
                        order_index=order,
                        place_id=uuid.UUID(st.spot_id),
                        arrive_at=_at(d, st.arrive_min),
                        depart_at=_at(d, st.depart_min),
                        travel_seconds=st.travel_seconds,
                        travel_meters=st.travel_meters,
                        locked=st.locked,
                    )
                )
        await self.trips.add_version(version)
        trip.current_version_no = version_no
        return version

    async def create(self, user_id: uuid.UUID, data: TripCreate) -> TripDetail:
        region = await RegionRepository(self.s).get_by_slug(data.region_slug)
        if region is None:
            raise NotFoundError("Region not found", code="region_not_found")
        prefs = data.model_dump(mode="json", exclude={"title", "start_date", "days", "region_slug", "seed"})
        trip = await self.trips.add(
            Trip(
                user_id=user_id,
                region_id=region.Region.id,
                title=data.title or f"{region.Region.name} · {data.days} day{'s' if data.days > 1 else ''}",
                start_location=wkt_point(data.start.lat, data.start.lng),
                start_label=data.start.label,
                start_date=data.start_date,
                days=data.days,
                preferences=prefs,
            )
        )
        seed = data.seed if data.seed is not None else random.randint(0, 2**31 - 1)
        plan, _ = await self._run_planner(trip, prefs, locked=set(), excluded=set(), seed=seed, previous=None)
        await self._save_version(trip, 1, plan, {"seed": seed})
        logger.info("trip_generated", trip_id=str(trip.id), stops=sum(len(d.stops) for d in plan.days))
        return await self.detail(user_id, trip.id)

    async def reroute(self, user_id: uuid.UUID, trip_id: uuid.UUID, data: RerouteRequest) -> TripDetail:
        trip = await self._owned(trip_id, user_id)
        if data.scope == "day" and not (0 <= (data.day_index or 0) < trip.days):
            raise DomainValidationError("day_index out of range", code="bad_day_index")
        current = await self.trips.get_version(trip.id, trip.current_version_no)
        day_ids: dict[int, list[str]] = defaultdict(list)
        for st in current.stops if current else []:
            day_ids[st.day_index].append(str(st.place_id))
        previous = PreviousPlan(
            day_spot_ids=tuple(tuple(day_ids.get(d, [])) for d in range(trip.days)),
            stability_ratio=data.stability_ratio,
            only_day=data.day_index if data.scope == "day" else None,
        )
        seed = data.seed if data.seed is not None else random.randint(0, 2**31 - 1)
        locked = {str(i) for i in data.locked_place_ids}
        excluded = {str(i) for i in data.excluded_place_ids}
        plan, _ = await self._run_planner(
            trip, trip.preferences, locked=locked, excluded=excluded, seed=seed, previous=previous
        )
        versions = await self.trips.list_versions(trip.id)
        params = data.model_dump(mode="json") | {"seed": seed, "from_version": trip.current_version_no}
        await self._save_version(trip, (versions[-1].version_no if versions else 0) + 1, plan, params)
        return await self.detail(user_id, trip.id)

    async def restore(self, user_id: uuid.UUID, trip_id: uuid.UUID, version_no: int) -> TripDetail:
        trip = await self._owned(trip_id, user_id)
        if await self.trips.get_version(trip.id, version_no) is None:
            raise NotFoundError("Version not found", code="version_not_found")
        trip.current_version_no = version_no
        await self.s.flush()
        return await self.detail(user_id, trip.id)

    # ------------------------------------------------------------------- reading
    async def _owned(self, trip_id: uuid.UUID, user_id: uuid.UUID) -> Trip:
        trip = await self.trips.get_owned(trip_id, user_id)
        if trip is None:
            raise NotFoundError("Trip not found", code="trip_not_found")
        return trip

    async def versions(self, user_id: uuid.UUID, trip_id: uuid.UUID) -> list[ItineraryVersion]:
        await self._owned(trip_id, user_id)
        return await self.trips.list_versions(trip_id)

    async def list(
        self, user_id: uuid.UUID, limit: int, cursor: str | None
    ) -> tuple[list[TripListItem], str | None]:
        trips = await self.trips.list_for_user(user_id, limit, decode_cursor(cursor))
        more = len(trips) > limit
        trips = trips[:limit]
        items = [
            TripListItem(
                id=t.id,
                title=t.title,
                region_id=t.region_id,
                start_date=t.start_date,
                days=t.days,
                status=t.status,
                version=t.current_version_no,
                created_at=t.created_at,
            )
            for t in trips
        ]
        return items, (str(trips[-1].id) if more and trips else None)

    async def detail(
        self, user_id: uuid.UUID, trip_id: uuid.UUID, *, with_weather: bool = True
    ) -> TripDetail:
        trip = await self._owned(trip_id, user_id)
        version = await self.trips.get_version(trip.id, trip.current_version_no)
        if version is None:
            raise NotFoundError("Itinerary missing", code="itinerary_missing")

        # Only verified, active places are ever shown in an itinerary (AGENTS.md §2.5): a place
        # unverified or deactivated after planning silently drops out.
        rows = {
            r.Place.id: r for r in [await self.places.get_visible(st.place_id) for st in version.stops] if r
        }
        by_day: dict[int, list[StopOut]] = defaultdict(list)
        lats, lngs = [trip.preferences["start"]["lat"]], [trip.preferences["start"]["lng"]]
        for st in version.stops:
            row = rows.get(st.place_id)
            if row is None:
                continue  # place deactivated after planning
            lats.append(row.lat)
            lngs.append(row.lng)
            by_day[st.day_index].append(
                StopOut(
                    place=to_summary(row),
                    arrive_at=st.arrive_at,
                    depart_at=st.depart_at,
                    travel_seconds=st.travel_seconds,
                    travel_meters=st.travel_meters,
                    locked=st.locked,
                )
            )

        blocked = await self.hazards.blocked_place_ids(list(rows))
        by_day, hazard_warnings = drop_blocked_stops(by_day, blocked)

        weather: list[dict] = []
        if with_weather and version.stops:
            try:
                weather = await daily_forecast(
                    sum(lats) / len(lats), sum(lngs) / len(lngs), trip.start_date, trip.days
                )
            except Exception as e:  # weather is optional decoration
                logger.info("weather_skipped", error=str(e))

        days: list[DayOut] = []
        for d in range(trip.days):
            day_stops = by_day.get(d, [])
            polyline: list[list[float]] = []
            if len(day_stops) >= 2:
                points = [GeoPoint(lat=st.place.lat, lng=st.place.lng) for st in day_stops]
                polyline = await fetch_route_geometry(points, trip.preferences.get("vehicle_type", "car"))
            days.append(
                DayOut(
                    day_index=d,
                    date=trip.start_date + timedelta(days=d),
                    weather=WeatherDay(**weather[d]) if d < len(weather) else None,
                    stops=day_stops,
                    route_polyline=polyline,
                )
            )
        bbox = (min(lngs), min(lats), max(lngs), max(lats))
        alerts = await HazardService(self.s).active(bbox)
        s = version.summary
        return TripDetail(
            id=trip.id,
            title=trip.title,
            region_id=trip.region_id,
            start_label=trip.start_label,
            start_date=trip.start_date,
            days=trip.days,
            status=trip.status,
            version=version.version_no,
            preferences=trip.preferences,
            summary=TripSummary(
                total_travel_km=s["total_travel_km"],
                total_travel_min=s["total_travel_min"],
                hidden_spots=s["hidden_spots"],
                stops=s["stops"],
                budget_pkr=BudgetOut(**s["budget_pkr"]),
                warnings=[*s.get("warnings", []), *hazard_warnings],
            ),
            itinerary=days,
            alerts=alerts,
            reroute_suggested=bool(hazard_warnings),
        )

    async def readiness(self, user_id: uuid.UUID, trip_id: uuid.UUID) -> ReadinessOut:
        """Go / caution / no-go before leaving, plus a packing list (rules only, no LLM)."""
        detail = await self.detail(user_id, trip_id)
        stops = [st for d in detail.itinerary for st in d.stops]
        access = 1
        for st in stops:
            row = await self.places.get_visible(st.place.id)
            if row is not None:
                access = max(access, int(row.Place.access_difficulty or 1))
        prefs = detail.preferences
        inp = ReadinessInput(
            start_date=detail.start_date,
            days=detail.days,
            people=int(prefs.get("people", 1) or 1),
            vehicle_type=str(prefs.get("vehicle_type", "car")),
            weather=[
                DayWeather(
                    t_min=d.weather.t_min,
                    t_max=d.weather.t_max,
                    precip_mm=d.weather.precip_mm,
                    code=d.weather.code,
                )
                for d in detail.itinerary
                if d.weather is not None
            ],
            alerts=[
                AlertInfo(title=a.title, severity=a.severity.value, type=a.type.value) for a in detail.alerts
            ],
            categories=frozenset(st.place.category.value for st in stops),
            max_access_difficulty=access,
            has_tier_c=any(st.place.safety_tier == SafetyTier.C for st in stops),
            hidden_spots=sum(1 for st in stops if st.place.is_hidden),
        )
        r = build_readiness(inp)
        return ReadinessOut(
            trip_id=detail.id,
            verdict=r.verdict,
            headline=r.headline,
            reasons=[ReadinessReasonOut(level=x.level, code=x.code, message=x.message) for x in r.reasons],
            packing=[
                PackSectionOut(
                    key=sec.key,
                    title=sec.title,
                    items=[
                        PackItemOut(key=i.key, label=i.label, why=i.why, qty=i.qty, essential=i.essential)
                        for i in sec.items
                    ],
                )
                for sec in r.packing
            ],
            safety_tips=r.safety_tips,
            min_temp_c=r.min_temp_c,
            snow_expected=r.snow_expected,
            forecast_available=bool(inp.weather),
            generated_at=datetime.now(UTC),
        )

    async def offline_bundle(self, user_id: uuid.UUID, trip_id: uuid.UUID) -> OfflineBundle:
        detail = await self.detail(user_id, trip_id)
        pts = [(st.place.lat, st.place.lng) for d in detail.itinerary for st in d.stops]
        pts.append((detail.preferences["start"]["lat"], detail.preferences["start"]["lng"]))
        pad = OFFLINE_BBOX_PADDING_DEG
        bbox = (
            min(p[1] for p in pts) - pad,
            min(p[0] for p in pts) - pad,
            max(p[1] for p in pts) + pad,
            max(p[0] for p in pts) + pad,
        )
        return OfflineBundle(
            trip=detail,
            tile_bbox=bbox,
            tile_zoom=OFFLINE_TILE_ZOOM,
            emergency_contacts=EMERGENCY_CONTACTS,
            generated_at=datetime.now(UTC),
        )

    async def rename(self, user_id: uuid.UUID, trip_id: uuid.UUID, title: str) -> TripDetail:
        trip = await self._owned(trip_id, user_id)
        trip.title = title
        await self.s.flush()
        return await self.detail(user_id, trip_id, with_weather=False)

    async def delete(self, user_id: uuid.UUID, trip_id: uuid.UUID) -> None:
        await self.trips.delete(await self._owned(trip_id, user_id))
