from __future__ import annotations

import math
from typing import Annotated

from fastapi import APIRouter, Query

from app.api.deps import SessionDep
from app.core.errors import DomainValidationError
from app.modules.hazards.schemas import (
    HazardOut,
    ReplayBenchmarkOut,
    RoadStatusOut,
    TextClassifyIn,
)
from app.modules.hazards.service import HazardService

try:
    from unmapped_ml.hazard_replay.evaluator import HazardReplayEngine
    from unmapped_ml.hazard_replay.road_status_classifier import RoadStatusClassifier

    _road_classifier = RoadStatusClassifier()
    _replay_engine = HazardReplayEngine(_road_classifier)
except ImportError:
    _road_classifier = None  # type: ignore[assignment]
    _replay_engine = None  # type: ignore[assignment]

router = APIRouter(prefix="/hazards", tags=["hazards"])


def parse_bbox(bbox: str) -> tuple[float, float, float, float]:
    try:
        a, b, c, d = (float(x) for x in bbox.split(","))
    except ValueError as e:
        raise DomainValidationError("bbox must be minLng,minLat,maxLng,maxLat", code="bad_bbox") from e
    if not all(math.isfinite(x) for x in (a, b, c, d)):
        raise DomainValidationError("bbox values must be finite numbers", code="bad_bbox")
    if not (-180 <= a < c <= 180 and -90 <= b < d <= 90):
        raise DomainValidationError(
            "bbox must satisfy -180<=minLng<maxLng<=180 and -90<=minLat<maxLat<=90", code="bad_bbox"
        )
    return a, b, c, d


@router.get("/active", response_model=list[HazardOut])
async def active(
    session: SessionDep,
    bbox: Annotated[str, Query(max_length=120, examples=["72.0,34.5,73.0,35.2"])],
) -> list[HazardOut]:
    return await HazardService(session).active(parse_bbox(bbox))


@router.post("/classify-text", response_model=RoadStatusOut)
async def classify_road_text(data: TextClassifyIn) -> RoadStatusOut:
    if _road_classifier is None:
        raise DomainValidationError("Road classifier model not available", code="ml_unavailable")
    pred = _road_classifier.predict(data.text)
    return RoadStatusOut(
        corridor=pred.corridor,
        status=pred.status,
        hazard_type=pred.hazard_type,
        severity=pred.severity,
        confidence=pred.confidence,
        recommended_action=pred.recommended_action,
        explanation=pred.explanation,
    )


@router.get("/replay-benchmark", response_model=ReplayBenchmarkOut)
async def replay_benchmark() -> ReplayBenchmarkOut:
    if _replay_engine is None:
        raise DomainValidationError("Hazard replay engine not available", code="ml_unavailable")
    res = _replay_engine.run_replay()

    def _metrics(m) -> dict:
        return {
            "total_trips": m.total_trips,
            "hazard_violations": m.hazard_violations,
            "hazard_violation_rate": m.hazard_violation_rate,
            "unnecessary_cancellations": m.unnecessary_cancellations,
            "unnecessary_cancellation_rate": m.unnecessary_cancellation_rate,
            "safe_successful_trips": m.safe_successful_trips,
            "success_rate": m.success_rate,
        }

    return ReplayBenchmarkOut(
        nlp_accuracy=res.nlp_accuracy,
        nlp_macro_f1=res.nlp_macro_f1,
        hazard_unaware=_metrics(res.hazard_unaware),
        blanket_ban=_metrics(res.blanket_ban),
        unmapped_ai=_metrics(res.unmapped_ai),
        summary_verdict=res.summary_verdict,
    )
