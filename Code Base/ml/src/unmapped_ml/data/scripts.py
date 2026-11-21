"""Post-level script/language detection: urdu | roman_urdu | english | mixed.

Used for stratified splits and the per-script breakdown the paper reports (06 §6).
Roman-Urdu vs English is decided by high-frequency Roman-Urdu function words.
"""

from __future__ import annotations

from unmapped_ml.text.tokenize import words

SCRIPTS: tuple[str, ...] = ("urdu", "roman_urdu", "english", "mixed")

ROMAN_URDU_MARKERS = frozenset(
    [
        "hai",
        "hain",
        "tha",
        "thi",
        "thay",
        "se",
        "ke",
        "ka",
        "ki",
        "ko",
        "mein",
        "aur",
        "bhi",
        "bohat",
        "bahut",
        "bht",
        "kya",
        "kia",
        "wala",
        "wali",
        "gaye",
        "gae",
        "gaya",
        "jana",
        "jaana",
        "raha",
        "rahi",
        "upar",
        "neeche",
        "peeche",
        "aage",
        "yahan",
        "wahan",
        "nahi",
        "nai",
        "bhai",
        "yaar",
        "zaroor",
        "zarur",
        "jaga",
        "jagah",
        "raasta",
        "rasta",
        "sab",
        "hum",
        "hm",
        "aap",
        "tum",
        "ny",
        "ne",
        "liye",
        "lye",
        "kar",
        "karo",
        "dekho",
    ]
)


def detect_script(text: str) -> str:
    toks = words(text)
    urdu = sum(1 for t in toks if any("؀" <= c <= "ۿ" for c in t))
    latin = [t.lower() for t in toks if t.isascii() and any(c.isalpha() for c in t)]
    if not urdu and not latin:
        return "english"
    if urdu and latin and min(urdu, len(latin)) / max(urdu, len(latin)) >= 0.25:
        return "mixed"
    if urdu > len(latin):
        return "urdu"
    ru = sum(1 for t in latin if t in ROMAN_URDU_MARKERS)
    return "roman_urdu" if ru / max(1, len(latin)) >= 0.12 or ru >= 2 else "english"
