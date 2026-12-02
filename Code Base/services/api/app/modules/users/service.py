from __future__ import annotations

import uuid
from dataclasses import asdict

from sqlalchemy import distinct, func, select

from app.core.enums import CandidateStatus, GroupRole, PlaceCategory
from app.core.errors import NotFoundError
from app.modules.places.models import Place
from app.modules.places.repository import PlaceRepository
from app.modules.places.schemas import PlaceSummary
from app.modules.places.service import to_summary
from app.modules.social.models import TripMember
from app.modules.trips.models import Trip
from app.modules.users.achievements import ExplorerStats, evaluate
from app.modules.users.models import User, UserPreferences
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import (
    AchievementsOut,
    BadgeOut,
    PassportOut,
    PreferencesIn,
    PreferencesOut,
    UserUpdate,
    VisitedCheckInOut,
)
from app.modules.verification.models import CheckIn, Review, SpotCandidate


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

    # --- achievements (badges)
    async def explorer_stats(self, user_id: uuid.UUID) -> ExplorerStats:
        s = self.repo.s
        visits = (
            await s.execute(
                select(
                    func.count(CheckIn.id),
                    func.count(distinct(CheckIn.place_id)),
                    func.count(distinct(Place.category)),
                    func.count(distinct(Place.region_id)),
                    func.count(distinct(Place.id)).filter(Place.is_hidden.is_(True)),
                    func.count(distinct(Place.id)).filter(Place.category == PlaceCategory.LAKE),
                )
                .join(Place, Place.id == CheckIn.place_id)
                .where(CheckIn.user_id == user_id)
            )
        ).one()

        async def count(stmt) -> int:
            return int(await s.scalar(stmt) or 0)

        return ExplorerStats(
            checkins=int(visits[0]),
            distinct_places=int(visits[1]),
            distinct_categories=int(visits[2]),
            distinct_regions=int(visits[3]),
            hidden_checkins=int(visits[4]),
            lakes=int(visits[5]),
            reviews=await count(select(func.count(Review.id)).where(Review.user_id == user_id)),
            submissions=await count(
                select(func.count(SpotCandidate.id)).where(SpotCandidate.submitted_by == user_id)
            ),
            approved_submissions=await count(
                select(func.count(SpotCandidate.id)).where(
                    SpotCandidate.submitted_by == user_id,
                    SpotCandidate.status.in_([CandidateStatus.APPROVED, CandidateStatus.MERGED]),
                )
            ),
            trips_planned=await count(select(func.count(Trip.id)).where(Trip.user_id == user_id)),
            group_trips=await count(
                select(func.count(TripMember.id)).where(
                    TripMember.user_id == user_id, TripMember.role == GroupRole.MEMBER
                )
            ),
        )

    async def achievements(self, user_id: uuid.UUID) -> AchievementsOut:
        return achievements_out(await self.explorer_stats(user_id))


def achievements_out(stats: ExplorerStats) -> AchievementsOut:
    report = evaluate(stats)
    return AchievementsOut(
        level=report.level,
        next_level=report.next_level,
        badges_to_next_level=report.badges_to_next_level,
        earned=report.earned,
        total=report.total,
        stats=asdict(stats),
        badges=[
            BadgeOut(
                key=b.rule.key,
                title=b.rule.title,
                description=b.rule.description,
                icon=b.rule.icon,
                group=b.rule.group,
                progress=b.progress,
                target=b.rule.target,
                earned=b.earned,
            )
            for b in report.badges
        ],
    )
