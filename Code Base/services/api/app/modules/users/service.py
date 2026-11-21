from __future__ import annotations

import uuid

from sqlalchemy import select

from app.core.errors import NotFoundError
from app.modules.places.models import Place
from app.modules.places.repository import PlaceRepository
from app.modules.places.schemas import PlaceSummary
from app.modules.places.service import to_summary
from app.modules.users.models import User, UserPreferences
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import (
    PassportOut,
    PreferencesIn,
    PreferencesOut,
    UserUpdate,
    VisitedCheckInOut,
)
from app.modules.verification.models import CheckIn


def _explorer_tier(total_visits: int, hidden_count: int) -> str:
    score = total_visits + hidden_count * 2
    if score >= 15:
        return "Platinum Explorer"
    if score >= 8:
        return "Gold Explorer"
    if score >= 3:
        return "Silver Explorer"
    return "Trailblazer"


class UserService:
    def __init__(self, repo: UserRepository) -> None:
        self.repo = repo

    async def update_profile(self, user: User, data: UserUpdate) -> User:
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(user, k, v)
        await self.repo.s.flush()
        return user

    async def set_preferences(self, user: User, data: PreferencesIn) -> User:
        prefs = user.preferences or UserPreferences(user_id=user.id)
        prefs.pace = data.pace
        prefs.interests = [i.value for i in data.interests]
        prefs.budget_band = data.budget_band
        prefs.vehicle_type = data.vehicle_type
        user.preferences = prefs
        await self.repo.s.flush()
        return user

    @staticmethod
    def preferences(user: User) -> PreferencesOut:
        """Saved travel preferences, or the defaults if the user never set any."""
        if user.preferences is None:
            return PreferencesOut()
        return PreferencesOut.model_validate(user.preferences)

    async def delete_account(self, user: User) -> None:
        await self.repo.delete(user)

    # --- saved places (wishlist)
    async def list_saved_places(self, user_id: uuid.UUID) -> list[PlaceSummary]:
        place_ids = await self.repo.list_saved_place_ids(user_id)
        if not place_ids:
            return []
        place_repo = PlaceRepository(self.repo.s)
        out: list[PlaceSummary] = []
        for pid in place_ids:
            row = await place_repo.get_visible(pid)  # hide places unverified/deactivated since saving
            if row is not None:
                out.append(to_summary(row))
        return out

    async def save_place(self, user_id: uuid.UUID, place_id: uuid.UUID) -> PlaceSummary:
        row = await PlaceRepository(self.repo.s).get_visible(place_id)
        if row is None:
            raise NotFoundError("Place not found", code="place_not_found")
        await self.repo.save_place(user_id, place_id)
        return to_summary(row)

    async def unsave_place(self, user_id: uuid.UUID, place_id: uuid.UUID) -> None:
        await self.repo.unsave_place(user_id, place_id)

    # --- explorer passport (check-ins history)
    async def passport(self, user_id: uuid.UUID) -> PassportOut:
        rows = (
            await self.repo.s.execute(
                select(CheckIn, Place)
                .join(Place, Place.id == CheckIn.place_id)
                .where(CheckIn.user_id == user_id)
                .order_by(CheckIn.created_at.desc())
            )
        ).all()
        visits = [
            VisitedCheckInOut(
                id=c.id,
                place_id=p.id,
                place_name=p.name,
                category=p.category,
                is_hidden=p.is_hidden,
                checked_in_at=c.created_at,
            )
            for c, p in rows
        ]
        hidden_count = sum(1 for v in visits if v.is_hidden)
        return PassportOut(
            total_visits=len(visits),
            hidden_spots_discovered=hidden_count,
            explorer_tier=_explorer_tier(len(visits), hidden_count),
            visits=visits,
        )
