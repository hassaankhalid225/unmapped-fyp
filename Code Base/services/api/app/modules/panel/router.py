"""Admin panel API: one live snapshot plus the writes the panel needs."""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Path, status

from app.api.deps import AdminUser, ModeratorUser, SessionDep
from app.modules.panel.schemas import (
    PanelHazardCreate,
    PanelHazardPatch,
    PanelPlaceCreate,
    PanelPlacePatch,
    PanelReviewPatch,
    RecordIn,
    StaffIn,
)
from app.modules.panel.service import PanelService

router = APIRouter(prefix="/admin/panel", tags=["admin-panel"])


@router.get("/state")
async def state(me: ModeratorUser, session: SessionDep) -> dict:
    return await PanelService(session).state(me)


@router.put("/records/{kind}/{key}", status_code=status.HTTP_204_NO_CONTENT)
async def put_record(
    kind: Annotated[str, Path(max_length=24)],
    key: Annotated[str, Path(max_length=64)],
    data: RecordIn,
    me: ModeratorUser,
    session: SessionDep,
) -> None:
    await PanelService(session).put_record(me, kind, key, data.data)


@router.post("/places", status_code=status.HTTP_201_CREATED)
async def create_place(data: PanelPlaceCreate, me: ModeratorUser, session: SessionDep) -> dict:
    return {"id": await PanelService(session).create_place(me.id, data)}


@router.patch("/places/{place_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_place(
    place_id: uuid.UUID, data: PanelPlacePatch, me: ModeratorUser, session: SessionDep
) -> None:
    await PanelService(session).update_place(me.id, place_id, data)


@router.post("/hazards", status_code=status.HTTP_201_CREATED)
async def create_hazard(data: PanelHazardCreate, me: ModeratorUser, session: SessionDep) -> dict:
    return {"id": await PanelService(session).create_hazard(me.id, data)}


@router.patch("/hazards/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
async def patch_hazard(
    alert_id: uuid.UUID, data: PanelHazardPatch, me: ModeratorUser, session: SessionDep
) -> None:
    await PanelService(session).patch_hazard(me.id, alert_id, data)


@router.patch("/reviews/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
async def patch_review(
    review_id: uuid.UUID, data: PanelReviewPatch, me: ModeratorUser, session: SessionDep
) -> None:
    await PanelService(session).patch_review(me.id, review_id, data)


@router.post("/staff", status_code=status.HTTP_204_NO_CONTENT)
async def add_staff(data: StaffIn, me: AdminUser, session: SessionDep) -> None:
    await PanelService(session).add_staff(me.id, data.email, data.role)
