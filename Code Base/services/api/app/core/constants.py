"""Static domain constants (non-secret, non-env). Change here only."""

from __future__ import annotations

from typing import Final

EMERGENCY_CONTACTS: Final[list[dict[str, str]]] = [
    {"name": "Rescue 1122", "number": "1122"},
    {"name": "Police", "number": "15"},
    {"name": "Motorway Police (NHMP)", "number": "130"},
    {"name": "Edhi Ambulance", "number": "115"},
    {"name": "Tourist Helpline KP", "number": "1422"},
]

OFFLINE_TILE_ZOOM: Final = (8, 15)
OFFLINE_BBOX_PADDING_DEG: Final = 0.05
ITINERARY_TIMEZONE: Final = "Asia/Karachi"
MAX_TRIP_LEAD_DAYS: Final = 365  # how far ahead a trip may start (forecasts/seasons beyond are noise)

# Pakistan bounding box used to validate every user-supplied coordinate.
PK_LAT_MIN: Final = 23.0
PK_LAT_MAX: Final = 37.5
PK_LNG_MIN: Final = 60.0
PK_LNG_MAX: Final = 78.0

# URL schemes that must never be stored in user-supplied URL fields (XSS vectors in the admin UI).
FORBIDDEN_URL_SCHEMES: Final = ("javascript:", "data:", "vbscript:")
MAX_URL_LENGTH: Final = 2048

# Length of the public, non-reversible author id shown on reviews.
PUBLIC_AUTHOR_HASH_LEN: Final = 16
