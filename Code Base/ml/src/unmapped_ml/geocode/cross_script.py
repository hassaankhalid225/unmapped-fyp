"""PakPlaceLinker: Cross-Script Toponym Linker.

Solves cross-script place matching between:
- Nastaliq / Urdu Script ("زیرو پوائنٹ", "ملم جبہ", "نتھیا گلی", "شنگریلا")
- Roman-Urdu ("Zero Point", "Malam Jabba", "Nathia Gali", "Shangrila")
- Variant English Spellings ("Nathiagali", "Zero Pt", "Mallam Jabba")

Combines Urdu-to-Latin phonetic transliteration, character-level n-gram matching,
and spatial gating.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

from rapidfuzz import fuzz

from unmapped_ml.text.normalize import ARABIC_RE, normalize

# Phonetic Urdu-to-Roman mapping table
URDU_TO_ROMAN_MAP: dict[str, str] = {
    "آ": "aa",
    "ا": "a",
    "ب": "b",
    "پ": "p",
    "ت": "t",
    "ٹ": "t",
    "ث": "s",
    "ج": "j",
    "چ": "ch",
    "ح": "h",
    "خ": "kh",
    "د": "d",
    "ڈ": "d",
    "ذ": "z",
    "ر": "r",
    "ڑ": "r",
    "ز": "z",
    "ژ": "zh",
    "س": "s",
    "ش": "sh",
    "ص": "s",
    "ض": "z",
    "ط": "t",
    "ظ": "z",
    "ع": "a",
    "غ": "gh",
    "ف": "f",
    "ق": "q",
    "ک": "k",
    "گ": "g",
    "ل": "l",
    "م": "m",
    "ن": "n",
    "ں": "n",
    "و": "o",
    "ہ": "h",
    "ھ": "h",
    "ء": "",
    "ی": "i",
    "ے": "e",
    "ئ": "i",
}

COMMON_ALIASES: dict[str, str] = {
    "pt": "point",
    "pnt": "point",
    "stn": "station",
    "rd": "road",
    "top": "peak",
    "lake": "jheel",
    "chashma": "spring",
    "abshar": "waterfall",
}


def transliterate_urdu_to_roman(urdu_text: str) -> str:
    """Converts Urdu script to simplified phonetic Roman-Urdu with vowel and suffix heuristics."""
    out: list[str] = []
    chars = list(urdu_text)
    n = len(chars)
    for i, char in enumerate(chars):
        # End of word 'ہ' is pronounced 'a' (e.g. 'جبہ' -> 'jabba')
        if char == "ہ" and (i == n - 1 or chars[i + 1].isspace()):
            out.append("a")
        elif char in URDU_TO_ROMAN_MAP:
            out.append(URDU_TO_ROMAN_MAP[char])
        elif char.isspace() or char in "-_":
            out.append(" ")
        elif char.isalnum():
            out.append(char)
    res = "".join(out)
    return re.sub(r"\s+", " ", res).strip()


def consonant_skeleton(text: str) -> str:
    """Extracts consonant skeleton to bridge abjad vowel-less spelling gaps."""
    # Squeeze duplicate characters ('bb' -> 'b') and remove vowels
    s = re.sub(r"(.)\1+", r"\1", text.lower())
    return re.sub(r"[aeiouy\s\-_]", "", s)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


@dataclass(frozen=True, slots=True)
class LinkMatchResult:
    query: str
    target: str
    is_match: bool
    confidence: float
    phonetic_similarity: float
    string_similarity: float
    spatial_distance_km: float | None
    explanation: str


class CrossScriptLinker:
    """Links toponyms across Urdu, Roman-Urdu, and English scripts."""

    def __init__(self, match_threshold: float = 78.0, max_spatial_distance_km: float = 8.0) -> None:
        self.match_threshold = match_threshold
        self.max_spatial_distance_km = max_spatial_distance_km

    def standardize(self, name: str) -> str:
        name_clean = normalize(name).lower()
        if ARABIC_RE.search(name_clean):
            name_clean = transliterate_urdu_to_roman(name_clean)
        # Expand common abbreviations
        tokens = [COMMON_ALIASES.get(t, t) for t in name_clean.split()]
        return " ".join(tokens)

    def similarity(self, name1: str, name2: str) -> float:
        s1 = self.standardize(name1)
        s2 = self.standardize(name2)
        if s1 == s2:
            return 100.0

        # Weighted combination of Token Sort Ratio and Partial Ratio
        ts_ratio = fuzz.token_sort_ratio(s1, s2)
        partial_ratio = fuzz.partial_ratio(s1, s2)
        wr_ratio = fuzz.WRatio(s1, s2)

        # Consonant skeleton ratio to bridge omitted Arabic/Urdu short vowels
        sk1 = consonant_skeleton(s1)
        sk2 = consonant_skeleton(s2)
        sk_ratio = 100.0 if sk1 and sk1 == sk2 else fuzz.ratio(sk1, sk2)

        return float(max(ts_ratio, 0.5 * ts_ratio + 0.5 * sk_ratio, 0.6 * partial_ratio + 0.4 * wr_ratio))

    def link(
        self,
        name1: str,
        name2: str,
        coord1: tuple[float, float] | None = None,
        coord2: tuple[float, float] | None = None,
    ) -> LinkMatchResult:
        sim = self.similarity(name1, name2)

        dist_km: float | None = None
        spatial_ok = True
        if coord1 is not None and coord2 is not None:
            dist_km = haversine_km(coord1[0], coord1[1], coord2[0], coord2[1])
            if dist_km > self.max_spatial_distance_km:
                spatial_ok = False

        is_match = (sim >= self.match_threshold) and spatial_ok
        confidence = (sim / 100.0) if spatial_ok else max(0.0, (sim / 100.0) - 0.4)

        reasons = []
        s1 = self.standardize(name1)
        s2 = self.standardize(name2)
        reasons.append(f"Standardized: '{s1}' vs '{s2}' -> similarity {sim:.1f}%")
        if dist_km is not None:
            reasons.append(f"Spatial distance: {dist_km:.2f} km (limit: {self.max_spatial_distance_km} km)")
            if not spatial_ok:
                reasons.append("Rejected due to spatial distance exceeding valley radius")

        return LinkMatchResult(
            query=name1,
            target=name2,
            is_match=is_match,
            confidence=round(confidence, 3),
            phonetic_similarity=round(sim, 1),
            string_similarity=round(sim, 1),
            spatial_distance_km=round(dist_km, 2) if dist_km is not None else None,
            explanation="; ".join(reasons),
        )
