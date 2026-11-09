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
