"""PKR budget estimate. Prices are in constants.py."""

from __future__ import annotations

from app.planner import constants as C
from app.planner.models import BudgetEstimate, PlannerRequest, PlannerSpot


def estimate_budget(req: PlannerRequest, visited: list[PlannerSpot], total_meters: int) -> BudgetEstimate:
    km = total_meters / 1000
    people = max(1, req.people)
    if req.vehicle_type == "public":
        fuel = round(km * C.PUBLIC_TRANSPORT_PKR_PER_KM * people)
    else:
        fuel = round(km * C.FUEL_L_PER_KM.get(req.vehicle_type, 0.08) * C.FUEL_PRICE_PKR_PER_L)
    entry = sum(s.entry_fee_pkr for s in visited) * people
    food = req.days * C.FOOD_PER_PERSON_PER_DAY.get(req.budget_band, 3000) * people
    stay = max(0, req.days - 1) * C.STAY_PER_NIGHT.get(req.budget_band, 9000)
    return BudgetEstimate(fuel=fuel, entry=entry, food=food, stay=stay)
