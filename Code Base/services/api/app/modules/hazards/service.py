from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFoundError
from app.db.ids import uuid7
from app.modules.admin.service import AuditService
from app.modules.hazards.models import HazardAlert
from app.modules.hazards.repository import HazardRepository
from app.modules.hazards.schemas import HazardIn, HazardOut


def to_out(row) -> HazardOut:
    a = row.HazardAlert
    return HazardOut(
        id=a.id,
        type=a.type,
        severity=a.severity,
        title=a.title,
        description=a.description,
        geometry=json.loads(row.geojson),
        valid_from=a.valid_from,
        valid_to=a.valid_to,
        source=a.source,
    )


class HazardService:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session
        self.repo = HazardRepository(session)

    async def active(self, bbox: tuple[float, float, float, float]) -> list[HazardOut]:
        return [to_out(r) for r in await self.repo.active_in_bbox(*bbox)]

    async def create(
        self, actor_id: uuid.UUID, data: HazardIn, alert_id: uuid.UUID | None = None
    ) -> HazardOut:
        alert = HazardAlert(
            id=alert_id or uuid7(),
            type=data.type,
            severity=data.severity,
            title=data.title,
            description=data.description,
            geom=HazardRepository.geojson_to_geog(data.geometry),
            valid_to=data.valid_to,
            source=data.source,
            source_url=data.source_url,
            created_by=actor_id,
        )
        if data.valid_from:
            alert.valid_from = data.valid_from
        await self.repo.add(alert)
        await AuditService(self.s).log(
            actor_id, "hazard.create", "hazard_alert", alert.id, data.model_dump(mode="json")
        )
        row = await self.repo.get(alert.id)
        return to_out(row)

    async def expire(self, actor_id: uuid.UUID, alert_id: uuid.UUID) -> None:
        row = await self.repo.get(alert_id)
        if row is None:
            raise NotFoundError("Alert not found", code="alert_not_found")
        row.HazardAlert.valid_to = datetime.now(UTC)
        await AuditService(self.s).log(actor_id, "hazard.expire", "hazard_alert", alert_id, {})
