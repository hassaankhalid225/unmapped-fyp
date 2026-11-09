from __future__ import annotations

from app.modules.users.models import User, UserPreferences
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import PreferencesIn, UserUpdate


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

    async def delete_account(self, user: User) -> None:
        await self.repo.delete(user)
