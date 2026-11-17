"""M2: Hidden Spot Classifier.

Classifies whether a discovered or submitted Point of Interest (POI) is a
genuine off-the-beaten-path 'hidden gem' or a mainstream commercial attraction.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from unmapped_ml.text.normalize import normalize

EXCLUSIVITY_CUES = {
    "hidden",
    "secret",
    "unexplored",
    "remote",
    "offbeat",
    "untouched",
    "local guide",
    "raw nature",
    "pristine",
    "quiet",
    "peaceful",
    "serene",
    "unpaved",
    "jeep track",
    "hike",
    "trek",
    "few tourists",
    "unmapped",
    "chupa hua",
    "khamosh",
    "kam log",
    "rawan",
    "local se poocha",
    "zero point",
    "چھپا ہوا",
    "غیر معروف",
    "پر سکون",
    "پوشیدہ",
    "سنسان",
    "خاموش",
}

COMMERCIAL_CUES = {
    "bazaar",
    "market",
    "mall",
    "chairlift",
    "resort",
    "hotel",
    "motel",
    "ticket",
    "entry fee",
    "crowd",
    "rush",
    "food street",
    "shopping",
    "parking",
    "bus stop",
    "terminal",
    "commercial",
    "safari",
    "bheed",
    "rush bohat hai",
    "بازار",
    "ہجوم",
    "ہوٹل",
    "ٹکٹ",
    "رش",
    "مارکیٹ",
}


@dataclass(frozen=True, slots=True)
class HiddenClassificationResult:
    is_hidden: bool
    hidden_probability: float
    exclusivity_score: float
    commercial_score: float
    difficulty_boost: float
    explanation: str


class HiddenSpotClassifier:
    """Combines NLP lexical markers, accessibility characteristics, and spatial heuristics."""

    def __init__(self, threshold: float = 0.55) -> None:
        self.threshold = threshold

    def _score_text(self, text: str, word_set: set[str]) -> float:
        norm = normalize(text).lower()
        hits = 0
        for w in word_set:
            if re.search(rf"\b{re.escape(w)}\b", norm) or w in text:
                hits += 1
        return min(1.0, hits / 3.0)

    def extract_features(
        self,
        name: str,
        description: str = "",
        access_difficulty: int = 2,  # 1 (easiest) to 5 (extreme trek/jeep)
        distance_to_highway_m: float = 1000.0,
    ) -> dict[str, float]:
        combined = f"{name} {description}"
        exclusivity = self._score_text(combined, EXCLUSIVITY_CUES)
        commercial = self._score_text(combined, COMMERCIAL_CUES)

        # Distance factor: places > 2000m from a major road are more likely secluded
        dist_factor = min(1.0, max(0.0, (distance_to_highway_m - 300) / 4700.0))

        # Difficulty factor: 4x4 or hiking tracks (difficulty 3-5) indicate hidden terrain
        diff_factor = (access_difficulty - 1) / 4.0

        return {
            "exclusivity": exclusivity,
            "commercial": commercial,
            "distance_factor": dist_factor,
            "difficulty_factor": diff_factor,
        }

    def predict(
        self,
        name: str,
        description: str = "",
        access_difficulty: int = 2,
        distance_to_highway_m: float = 1000.0,
    ) -> HiddenClassificationResult:
        feats = self.extract_features(name, description, access_difficulty, distance_to_highway_m)

        # Probabilistic composite score:
        # High exclusivity (+), high distance (+), high difficulty (+) vs high commercial (-)
        raw_score = (
            0.40 * feats["exclusivity"]
            + 0.25 * feats["difficulty_factor"]
            + 0.20 * feats["distance_factor"]
            - 0.35 * feats["commercial"]
            + 0.25  # baseline prior
        )
        prob = max(0.02, min(0.98, raw_score))
        is_hidden = prob >= self.threshold

        reasons = []
        if feats["exclusivity"] > 0.3:
            reasons.append("High volume of exclusivity/unexplored lexical cues")
        if feats["commercial"] > 0.3:
            reasons.append("Contains commercial/resort markers")
        if feats["difficulty_factor"] >= 0.5:
            reasons.append(f"Rugged terrain access difficulty ({access_difficulty}/5)")
        if feats["distance_factor"] > 0.4:
            reasons.append(f"Located {int(distance_to_highway_m)}m away from primary highways")

        explanation = "; ".join(reasons) if reasons else "Based on prior baseline geographic features."

        return HiddenClassificationResult(
            is_hidden=is_hidden,
            hidden_probability=round(prob, 4),
            exclusivity_score=round(feats["exclusivity"], 4),
            commercial_score=round(feats["commercial"], 4),
            difficulty_boost=round(feats["difficulty_factor"], 4),
            explanation=explanation,
        )
