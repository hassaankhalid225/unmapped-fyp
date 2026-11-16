"""Check-ins, reviews, submissions and moderation of spot candidates."""

from __future__ import annotations

import re
import uuid

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.enums import CandidateStatus, PlaceSource, VerificationStatus
from app.core.errors import ConflictError, DomainValidationError, NotFoundError
from app.db.geo import wkt_point
from app.modules.admin.service import AuditService
from app.modules.places.models import Place
from app.modules.places.repository import PlaceRepository
from app.modules.verification.models import CheckIn, Review, SpotCandidate
from app.modules.verification.schemas import ApproveIn, CheckInIn, ReviewIn, SubmissionIn

# How much one verified check-in raises credibility (bounded at 1.0).
CHECKIN_CREDIBILITY_BOOST = 0.02


def slugify(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return f"{s or 'place'}-{uuid.uuid4().hex[:6]}"


class VerificationService:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session
        self.places = PlaceRepository(session)
        self.audit = AuditService(session)

    # --------------------------------------------------------------- travellers
    async def check_in(
        self, user_id: uuid.UUID, place_id: uuid.UUID, data: CheckInIn, idem_key: str | None
    ) -> CheckIn:
        if idem_key:
            existing = await self.s.scalar(select(CheckIn).where(CheckIn.idempotency_key == idem_key))
            if existing:
                return existing
        dist = await self.places.distance_m(place_id, data.lat, data.lng)
        if dist is None:
            raise NotFoundError("Place not found", code="place_not_found")
        if dist > settings.checkin_max_distance_m:
            raise DomainValidationError(
                f"You are {int(dist)} m away; check-in allowed within {settings.checkin_max_distance_m} m",
                code="too_far",
            )
        ci = CheckIn(
            user_id=user_id,
            place_id=place_id,
            location=wkt_point(data.lat, data.lng),
            distance_m=dist,
            photo_url=data.photo_url,
            idempotency_key=idem_key,
        )
        self.s.add(ci)
        place = await self.places.get_model(place_id)
        if place:
            place.credibility = min(1.0, place.credibility + CHECKIN_CREDIBILITY_BOOST)
        await self.s.flush()
        return ci

    async def review(self, user_id: uuid.UUID, place_id: uuid.UUID, data: ReviewIn) -> Review:
        has_checkin = await self.s.scalar(
            select(func.count())
            .select_from(CheckIn)
            .where(CheckIn.user_id == user_id, CheckIn.place_id == place_id)
        )
        if not has_checkin:
            raise DomainValidationError("Check in before reviewing", code="checkin_required")
        r = Review(user_id=user_id, place_id=place_id, rating=data.rating, body=data.body)
        self.s.add(r)
        try:
            await self.s.flush()
        except IntegrityError as e:
            raise ConflictError("You already reviewed this place", code="already_reviewed") from e
        return r

    async def submit(self, user_id: uuid.UUID, data: SubmissionIn) -> SpotCandidate:
        c = SpotCandidate(
            region_id=data.region_id,
            name=data.name,
            description=data.description,
            location=wkt_point(data.lat, data.lng),
            uncertainty_m=50,
            submitted_by=user_id,
            evidence=[{"source": "user", "photo_url": data.photo_url}],
        )
        self.s.add(c)
        await self.s.flush()
        return c

    async def list_user_submissions(self, user_id: uuid.UUID) -> list[SpotCandidate]:
        res = await self.s.scalars(
            select(SpotCandidate)
            .where(SpotCandidate.submitted_by == user_id)
            .order_by(SpotCandidate.created_at.desc())
        )
        return list(res.all())

    # --------------------------------------------------------------- moderators
    async def _candidate(self, cid: uuid.UUID) -> SpotCandidate:
        c = await self.s.get(SpotCandidate, cid)
        if c is None:
            raise NotFoundError("Candidate not found", code="candidate_not_found")
        if c.status in {CandidateStatus.APPROVED, CandidateStatus.MERGED, CandidateStatus.REJECTED}:
            raise ConflictError("Candidate already resolved", code="candidate_resolved")
        return c

    async def approve(self, actor_id: uuid.UUID, cid: uuid.UUID, data: ApproveIn) -> Place:
        c = await self._candidate(cid)
        if c.region_id is None:
            raise DomainValidationError("Candidate has no region", code="region_required")
        if data.lat is not None and data.lng is not None:
            location = wkt_point(data.lat, data.lng)
        elif c.location is not None:
            location = c.location
        else:
            raise DomainValidationError("Coordinates required", code="location_required")
        place = await self.places.add(
            Place(
                region_id=c.region_id,
                name=data.name or c.name,
                slug=slugify(data.name or c.name),
                category=data.category,
                description=c.description,
                location=location,
                is_hidden=data.is_hidden,
                credibility=c.credibility or 0.7,
                safety_tier=data.safety_tier,
                best_months=data.best_months,
                access_difficulty=data.access_difficulty,
                visit_duration_min=data.visit_duration_min,
                verification_status=VerificationStatus.VERIFIED,
                source=PlaceSource.USER if c.submitted_by else PlaceSource.ML,
            )
        )
        c.status = CandidateStatus.APPROVED
        c.merged_into_place_id = place.id
        await self.audit.log(
            actor_id, "candidate.approve", "spot_candidate", c.id, data.model_dump(mode="json")
        )
        return place

    async def reject(self, actor_id: uuid.UUID, cid: uuid.UUID, reason: str) -> None:
        c = await self._candidate(cid)
        c.status = CandidateStatus.REJECTED
        await self.audit.log(actor_id, "candidate.reject", "spot_candidate", c.id, {"reason": reason})

    async def merge(self, actor_id: uuid.UUID, cid: uuid.UUID, place_id: uuid.UUID) -> None:
        c = await self._candidate(cid)
        if await self.places.get_model(place_id) is None:
            raise NotFoundError("Place not found", code="place_not_found")
        c.status = CandidateStatus.MERGED
        c.merged_into_place_id = place_id
        await self.audit.log(actor_id, "candidate.merge", "spot_candidate", c.id, {"place_id": str(place_id)})
