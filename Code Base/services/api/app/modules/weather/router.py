from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Query

from app.integrations.open_meteo import daily_forecast

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("/daily")
async def daily(
    lat: float, lng: float, start: date, days: Annotated[int, Query(ge=1, le=14)] = 3
) -> list[dict]:
    return await daily_forecast(lat, lng, start, days)
