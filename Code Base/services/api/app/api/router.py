"""Registers every module router under /api/v1."""

from fastapi import APIRouter

from app.modules.admin.router import router as admin_router
from app.modules.auth.router import router as auth_router
from app.modules.bookings.router import router as bookings_router
from app.modules.expenses.router import router as expenses_router
from app.modules.hazards.router import router as hazards_router
from app.modules.panel.router import router as panel_router
from app.modules.places.router import router as places_router
from app.modules.regions.router import router as regions_router
from app.modules.social.router import router as social_router
from app.modules.trips.router import router as trips_router
from app.modules.users.router import router as users_router
from app.modules.weather.router import router as weather_router

api_router = APIRouter()
for r in (
    auth_router,
    users_router,
    regions_router,
    places_router,
    trips_router,
    expenses_router,
    bookings_router,
    social_router,
    hazards_router,
    weather_router,
    admin_router,
    panel_router,
):
    api_router.include_router(r)
