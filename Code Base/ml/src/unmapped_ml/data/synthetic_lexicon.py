"""Lexicon for the synthetic code-mixed corpus (data/synthetic.py).

Anchors/known attractions are real names with approximate coordinates. Hidden-spot
names are *compositional* (prefix x head word) so the generator can produce many
distinct entities and an entity-disjoint test split. Synthetic data bootstraps and
smoke-tests the pipeline; it is never reported as a research result.
"""

from __future__ import annotations

# (english/roman, urdu, lat, lng)
ANCHORS: dict[str, list[tuple[str, str, float, float]]] = {
    "swat-malam-jabba": [
        ("Malam Jabba", "مالم جبہ", 34.7997, 72.5717),
        ("Mingora", "مینگورہ", 34.7795, 72.3625),
        ("Kalam", "کالام", 35.4898, 72.5795),
        ("Bahrain", "بحرین", 35.2063, 72.5478),
        ("Madyan", "مدین", 35.1442, 72.5372),
        ("Miandam", "میاندم", 35.0333, 72.5500),
        ("Chuprial", "چپریال", 34.8700, 72.4600),
        ("Saidu Sharif", "سیدو شریف", 34.7466, 72.3550),
    ],
    "murree-galiyat": [
        ("Murree", "مری", 33.9070, 73.3943),
        ("Nathia Gali", "نتھیا گلی", 34.0730, 73.3810),
        ("Ayubia", "ایوبیہ", 34.0475, 73.4025),
        ("Dunga Gali", "ڈونگا گلی", 34.0560, 73.3990),
        ("Changla Gali", "چنگلا گلی", 34.0130, 73.3830),
        ("Khanspur", "خانسپور", 34.0330, 73.4160),
        ("Bhurban", "بھوربن", 33.9620, 73.4500),
        ("Patriata", "پتریاٹہ", 33.8547, 73.4635),
    ],
}

REGION_NAME = {"swat-malam-jabba": ("Swat", "سوات"), "murree-galiyat": ("Galiyat", "گلیات")}

# known attractions: (name, urdu, lat, lng, tourist_worthy)
KNOWN: dict[str, list[tuple[str, str, float, float, bool]]] = {
    "swat-malam-jabba": [
        ("Fizagat Park", "فضاگٹ پارک", 34.7905, 72.3820, True),
        ("White Palace", "سفید محل", 34.6890, 72.3260, True),
        ("Mahodand Lake", "مہوڈنڈ جھیل", 35.7580, 72.6640, True),
        ("Ushu Forest", "اوشو جنگل", 35.5420, 72.6050, True),
        ("Malam Jabba Ski Resort", "مالم جبہ اسکی ریزارٹ", 34.8000, 72.5720, True),
        ("Mingora Bazaar", "مینگورہ بازار", 34.7790, 72.3600, False),
        ("Kalam Bus Stand", "کالام بس اسٹینڈ", 35.4890, 72.5790, False),
    ],
    "murree-galiyat": [
        ("Pindi Point", "پنڈی پوائنٹ", 33.9134, 73.3810, True),
        ("Kashmir Point", "کشمیر پوائنٹ", 33.9180, 73.3935, True),
        ("Mushkpuri Top", "مشکپوری ٹاپ", 34.0620, 73.3720, True),
        ("Miranjani Top", "میرانجانی ٹاپ", 34.0770, 73.3920, True),
        ("Pipeline Track", "پائپ لائن ٹریک", 34.0500, 73.3950, True),
        ("Mall Road", "مال روڈ", 33.9065, 73.3935, False),
        ("Ayubia Chairlift", "ایوبیہ چیئر لفٹ", 34.0480, 73.4030, True),
    ],
}

# hidden-spot name parts: (roman prefix, urdu prefix)
HIDDEN_PREFIX: dict[str, list[tuple[str, str]]] = {
    "swat-malam-jabba": [
        ("Zero", "زیرو"), ("Jarogo", "جاروگو"), ("Shahi Bagh", "شاہی باغ"), ("Gabral", "گبرال"),
        ("Banjot", "بنجوٹ"), ("Utror", "اتروڑ"), ("Laikot", "لائکوٹ"), ("Daral", "درال"),
        ("Kundol", "کنڈول"), ("Saidgai", "سیدگئی"), ("Jahaz", "جہاز"), ("Pari", "پری"),
        ("Spin Khwar", "سپین خوڑ"), ("Shingrai", "شنگرئی"), ("Sulatanr", "سلاتنڑ"), ("Bashigram", "بشیگرام"),
        ("Kedam", "کیدم"), ("Godar", "گودر"), ("Tirat", "تیرات"), ("Ghwar", "غوڑ"),
    ],
    "murree-galiyat": [
        ("Dagri", "ڈگری"), ("Kuza", "کوزہ"), ("Dhok", "ڈھوک"), ("Barian", "بارین"), ("Kuldana", "کلڈنہ"),
        ("Jhika", "جھیکا"), ("Toheed", "توحید"), ("Lower Topa", "لوئر ٹوپہ"), ("Kalabagh", "کالاباغ"),
        ("Sunny Bank", "سنی بینک"), ("Ghora Dhaka", "گھوڑا ڈھاکہ"), ("Kohala", "کوہالہ"), ("Phagwari", "پھگواڑی"),
        ("Sajikot", "ساجکوٹ"), ("Bagan", "باگن"), ("Lahotar", "لہوتر"), ("Rawat", "راوت"), ("Mohra", "موہڑہ"),
    ],
}  # fmt: skip

# head words: (roman variants..., urdu, category)
HEADS: list[tuple[tuple[str, ...], str, str]] = [
    (("Point", "Pt", "View Point"), "پوائنٹ", "viewpoint"),
    (("Jheel", "Lake", "Jhil"), "جھیل", "lake"),
    (("Aabshar", "Waterfall", "Abshar", "Falls"), "آبشار", "waterfall"),
    (("Top", "Peak"), "ٹاپ", "viewpoint"),
    (("Meadow", "Maidan"), "میدان", "meadow"),
    (("Banda",), "بانڈہ", "meadow"),
    (("Chashma", "Spring"), "چشمہ", "waterfall"),
]

HINTS = {
    "roman_urdu": [
        "{n} min upar", "{n} km aage", "chairlift ke peeche", "jeep track", "{n} ghante ka trek",
        "{n} min paidal", "road ke upar", "masjid ke peeche", "kacha raasta", "{n} km upar",
    ],
    "english": [
        "{n} hour trek from the road", "{n} km from the main road", "{n} min walk", "jeep track",
        "about {n} km ahead", "{n} minutes uphill", "steep climb", "{n} hours hike",
    ],
    "urdu": ["کے اوپر", "سے آگے", "{n} منٹ پیدل", "{n} کلومیٹر", "کے پیچھے", "جیپ ٹریک"],
}  # fmt: skip

# templates: slots {A}=anchor {P}=place {H}=hint {R}=region {E}=emoji
TEMPLATES = {
    "roman_urdu": [
        "{A} se {H} {P} gaye, kya view tha {E}",
        "{P} must visit hai yaar, {A} se {H}",
        "kal {P} dekha, {A} se {H}. bohat kam log thay {E}",
        "{A} wale log {P} ka nahi jante, {H} hai bas",
        "bhai {P} ka raasta kahan se hai? {A} se {H} suna hai",
        "{P} pe chai pi, {A} se {H} jana parta hai {E}",
        "agar {A} ja rahe ho to {P} zaroor dekhna, {H}",
        "{P} {E} {A} ke qareeb, {H}, local bhai ne raasta dikhaya",
    ],
    "english": [
        "Hiked to {P} near {A}, {H}. Slippery after rain!",
        "{P} is a hidden gem, {H} from {A} {E}",
        "Found {P} today, {H} past {A}. Barely anyone there.",
        "If you are in {A}, do not miss {P}. It is {H}.",
        "Sunrise at {P} {E} {H} from {A}, totally worth it",
        "Camped at {P} last night, {H} from {A}.",
    ],
    "urdu": [
        "{A} {H} {P} سے پورا {R} نظر آتا ہے",
        "{P} بہت خوبصورت جگہ ہے، {A} {H}",
        "ہم {A} سے {P} گئے، {H} {E}",
        "{A} کے قریب {P} ضرور دیکھیں",
    ],
    "mixed": [
        "{A} se {H} {P} gaye, زبردست view {E}",
        "{P} جانا ہو تو {A} se {H}",
        "Yaar {P} dekha {E} {A} سے {H}",
    ],
}

# texts with no PLACE: promotional, metaphors, chatter (anchors only)
NEGATIVE_TEMPLATES = {
    "roman_urdu": [
        "Best hotel in {A}, book now {n}0% off!!! DM for rates",
        "{A} mein aaj bohat rush hai, traffic jam",
        "{A} to jannat hai yaar {E}",
        "{A} ka mausam aaj bohat thanda hai",
    ],
    "english": [
        "{A} is heaven on earth {E}",
        "Luxury rooms available in {A}, call now for booking deals",
        "Road to {A} is open today, drive safe",
    ],
    "urdu": ["{A} میں آج بہت رش ہے", "{A} زمین پر جنت ہے"],
    "mixed": ["{A} mein hotel booking ke liye رابطہ کریں"],
}

METAPHOR_MENTIONS = ["heaven on earth", "jannat", "paradise", "جنت"]
EMOJI = ["🏔️", "🌲", "💧", "📍", "😍", "🔥", "🌄", ""]
SOURCES = ["instagram_public", "facebook_group", "youtube_desc", "blog"]
