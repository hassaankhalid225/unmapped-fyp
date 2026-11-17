"""Urdu & Roman-Urdu Road Status NLP Classifier.

Extracts:
- Corridor/Road entity
- Road Status: 'closed', 'restricted', 'open'
- Hazard Cause: 'snow', 'landslide', 'flood', 'ice', 'avalanche', 'none'
- Severity: 'danger', 'warning', 'advisory'
- Recommended Optimizer Action: 'block', 'require_4x4', 'caution', 'normal'
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from unmapped_ml.hazard_replay.corpus import HazardType, RoadStatus
from unmapped_ml.text.normalize import normalize

CORRIDORS: dict[str, list[str]] = {
    "Murree Expressway": [
        "murree expressway",
        "expressway",
        "mre expressway",
        "مری ایکسپریس وے",
        "ایکسپریس وے",
    ],
    "Kuldana-Barian Road": [
        "kuldana",
        "barian",
        "kuldana road",
        "کلڈنہ",
        "بارین",
    ],
    "Bahrain-Kalam Highway": [
        "kalam road",
        "bahrain kalam",
        "kalam highway",
        "swat river",
        "madyan",
        "بحرین کالام",
        "دریائے سوات",
        "مدین",
        "کالام",
    ],
    "Malam Jabba Road": [
        "malam jabba road",
        "malam jabba",
        "ملم جبہ",
    ],
    "Murree-Nathia Gali Road": [
        "nathia gali",
        "changla gali",
        "galiyat road",
        "نتھیا گلی",
        "گلیات",
        "چنگلا گلی",
    ],
    "Murree-Ayubia Road": [
        "ayubia",
        "dunga gali",
        "ایوبیہ",
        "ڈونگا گلی",
    ],
    "Karakoram Highway (KKH)": [
        "karakoram highway",
        "kkh",
        "kohistan",
        "شاہراہ ریشم",
        "کوہستان",
    ],
}

CLOSED_WORDS = {
    "band",
    "closed",
    "block",
    "blocked",
    "impassable",
    "muatal",
    "masdood",
    "بند",
    "مسدود",
    "معطل",
    "روک",
    "سیل",
    "قطع",
}

RESTRICTED_WORDS = {
    "restricted",
    "chains",
    "chain",
    "one-way",
    "oneway",
    "single track",
    "slow",
    "phislan",
    "slippery",
    "ahtiyat",
    "careful",
    "4x4",
    "single rasta",
    "پھسلن",
    "احتیاط",
    "چین",
    "سست",
    "یکطرفہ",
}

OPEN_WORDS = {
    "khuli",
    "open",
    "clear",
    "clear hai",
    "saaf",
    "rawan dawan",
    "smooth",
    "کھلی",
    "صاف",
    "روان دواں",
    "کھلا",
}

HAZARD_KEYWORDS: dict[HazardType, set[str]] = {
    "snow": {"barf", "barfbari", "snow", "snowfall", "blizzard", "برف", "برفباری"},
    "landslide": {"landslide", "chatan", "slide", "mudslide", "pahad", "سلائیڈنگ", "چٹان", "تودہ"},
    "flood": {"sailab", "flood", "tora", "pani", "darya", "inundated", "سیلاب", "طغیانی", "ریلا"},
    "ice": {"ice", "black ice", "phislan", "frost", "جم", "آئس"},
    "avalanche": {"glacier", "avalanche", "baraf ka toda", "گلیشیر"},
}

NEGATIONS = {"nahi", "na", "mat", "not", "no", "نہیں", "نہ", "مت"}


@dataclass(frozen=True, slots=True)
class RoadStatusPrediction:
    text: str
    corridor: str | None
    status: RoadStatus
    hazard_type: HazardType
    severity: Literal["danger", "warning", "advisory"]
    confidence: float
    recommended_action: Literal["block", "require_4x4", "caution", "normal"]
    explanation: str


class RoadStatusClassifier:
    """Rule & Lexicon NLP Classifier tailored for Urdu / Roman-Urdu mountain road conditions."""

    def __init__(self) -> None:
        self._corridors = CORRIDORS

    def extract_corridor(self, text: str) -> str | None:
        norm = normalize(text).lower()
        for canonical, aliases in self._corridors.items():
            for alias in aliases:
                if alias in norm or alias in text:
                    return canonical
        return None

    def detect_hazard_type(self, norm_text: str) -> HazardType:
        for h_type, words in HAZARD_KEYWORDS.items():
            for w in words:
                if re.search(rf"\b{re.escape(w)}\b", norm_text) or w in norm_text:
                    return h_type
        return "none"

    def predict(self, text: str) -> RoadStatusPrediction:
        norm = normalize(text).lower()
        corridor = self.extract_corridor(text)
        hazard = self.detect_hazard_type(norm)

        # Check for negation patterns (e.g. "band nahi", "rasta block nahi")
        is_negated_closed = any(
            re.search(rf"\b{w}\s+(?:nahi|na)\b|\b(?:nahi|na)\s+{w}\b", norm) for w in CLOSED_WORDS
        ) or any(f"{w} نہیں" in text or f"نہیں {w}" in text for w in CLOSED_WORDS)

        is_negated_open = any(
            re.search(rf"\b{w}\s+(?:nahi|na)\b|\b(?:nahi|na)\s+{w}\b", norm) for w in OPEN_WORDS
        ) or any(f"{w} نہیں" in text or f"نہیں {w}" in text for w in OPEN_WORDS)

        # Score status cues
        has_closed = any(re.search(rf"\b{re.escape(w)}\b", norm) or w in text for w in CLOSED_WORDS)
        has_restricted = any(re.search(rf"\b{re.escape(w)}\b", norm) or w in text for w in RESTRICTED_WORDS)
        has_open = any(re.search(rf"\b{re.escape(w)}\b", norm) or w in text for w in OPEN_WORDS)

        if has_closed and not is_negated_closed:
            status: RoadStatus = "closed"
            severity: Literal["danger", "warning", "advisory"] = "danger"
            action: Literal["block", "require_4x4", "caution", "normal"] = "block"
            confidence = 0.92
            explanation = f"Detected closure cues for corridor: {corridor or 'unknown'} caused by {hazard}."
        elif has_restricted or is_negated_open:
            status = "restricted"
            severity = "warning"
            action = "require_4x4" if hazard in ("snow", "ice") else "caution"
            confidence = 0.85
            explanation = f"Corridor restricted. Caution or 4x4 chains required due to {hazard}."
        elif (has_open and not is_negated_open) or is_negated_closed:
            status = "open"
            severity = "advisory"
            action = "normal"
            confidence = 0.90
            explanation = f"Corridor {corridor or ''} reported clear and passable."
        else:
            # Default fallback based on hazard detection
            if hazard in ("snow", "landslide", "flood"):
                status = "restricted"
                severity = "warning"
                action = "caution"
                confidence = 0.70
                explanation = f"Potential hazard ({hazard}) mentioned; proceeding with caution."
            else:
                status = "open"
                severity = "advisory"
                action = "normal"
                confidence = 0.65
                explanation = "No severe hazard cues detected in text."

        return RoadStatusPrediction(
            text=text,
            corridor=corridor,
            status=status,
            hazard_type=hazard,
            severity=severity,
            confidence=confidence,
            recommended_action=action,
            explanation=explanation,
        )
