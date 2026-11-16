"""Historical Hazard & Road Status Corpus for Northern Pakistan.

Covers major verified incidents:
1. Murree Snowstorm (7-8 Jan 2022)
2. Swat River Flash Floods (27 June 2025)
3. Murree Expressway Snow Drift Block (22 Jan 2026)
4. Kohistan KKH Landslide (March 2026)
5. Galiyat / Nathia Gali Landslide & Fog (August 2025)
6. Normal / Clear Road Controls
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal


HazardType = Literal["snow", "landslide", "flood", "ice", "avalanche", "none"]
RoadStatus = Literal["open", "restricted", "closed"]


@dataclass(frozen=True, slots=True)
class HistoricalEvent:
    event_id: str
    date_start: date
    date_end: date
    corridor: str
    region: str
    status: RoadStatus
    hazard_type: HazardType
    severity: Literal["advisory", "warning", "danger"]
    description: str
    sample_texts: list[str]


HISTORICAL_CORPUS: list[HistoricalEvent] = [
    HistoricalEvent(
        event_id="murree-snowstorm-2022",
        date_start=date(2022, 1, 7),
        date_end=date(2022, 1, 9),
        corridor="Murree Expressway & Kuldana-Barian Road",
        region="murree",
        status="closed",
        hazard_type="snow",
        severity="danger",
        description="Historic blizzard stranded thousands of vehicles; severe hypothermia risk, roads completely impassable.",
        sample_texts=[
            "مری ایکسپریس وے اور کلڈنہ بارین روڈ شدید برفباری کی وجہ سے مکمل بند ہے، گاڑیاں پھنس گئیں",
            "Murree expressway aur Kuldana road severe snowfall ki waja se band hai, hazaron log phans gaye",
            "Extremely heavy snowfall in Murree, all entry points closed by administration. Do not travel.",
            "Murree expressway closed for all traffic due to heavy blizzard and stranded vehicles",
            "Muree k saray rastay band hn barfbari ki waja se bilkul mat jao",
        ],
    ),
    HistoricalEvent(
        event_id="swat-river-flood-2025",
        date_start=date(2025, 6, 27),
        date_end=date(2025, 6, 29),
        corridor="Bahrain-Kalam Highway & Swat Riverbank",
        region="swat",
        status="closed",
        hazard_type="flood",
        severity="danger",
        description="Flash floods and torrential discharge along Swat River; riverside roads inundated and eroded.",
        sample_texts=[
            "سوات میں دریائے سوات کے کنارے سیلابی ریلے کی وجہ سے بحرین تا کالام راستہ بند کر دیا گیا ہے",
            "Swat river me tora aya hua hai, Bahrain Kalam highway bridge damage hone ki waja se road block hai",
            "High flood alert along Swat river banks, Kalam access suspended due to river overflow",
            "Bahrain se agay Kalam ka rasta sailab k bais band hai, tourists wapis mur jayen",
            "Darya e Swat me pani ki satah buland, Madyan road par traffic muatal",
        ],
    ),
    HistoricalEvent(
        event_id="murree-expressway-ice-2026",
        date_start=date(2026, 1, 22),
        date_end=date(2026, 1, 24),
        corridor="Murree Expressway (Toll Plaza to Sunny Bank)",
        region="murree",
        status="restricted",
        hazard_type="ice",
        severity="warning",
        description="Black ice and fresh snow; tyre chains mandatory, 4x4 permitted only with police escort.",
        sample_texts=[
            "مری ایکسپریس وے پر بلیک آئس اور پھسلن، صرف چین والی گاڑیوں کو اجازت ہے",
            "Murree expressway par shadeed phislan hai, sirf tire chains wali gariyan enter ho sakti hn",
            "Expressway restricted due to black ice; drive slow with snow chains, overtaking strictly prohibited",
            "Murree road khuli hai lekin black ice bohat zyada hai, baghair chain k entry mana hai",
            "Ahtiyat karein Murree janay walay, road slip ho rahi hai",
        ],
    ),
    HistoricalEvent(
        event_id="kohistan-kkh-landslide-2026",
        date_start=date(2026, 3, 14),
        date_end=date(2026, 3, 16),
        corridor="Karakoram Highway (Kohistan Sector)",
        region="swat",
        status="closed",
        hazard_type="landslide",
        severity="danger",
        description="Massive rockfall and landslide blocked both directions on KKH; clearing operations underway.",
        sample_texts=[
            "شاہراہ ریشم کوہستان کے مقام پر پہاڑی تودہ گرنے سے ٹریفک کے لیے بند",
            "Karakoram highway Kohistan k pas heavy landslide ki waja se block ho gayi hai",
            "Massive boulder slide on KKH near Dassu Kohistan, heavy machinery deployed to clear debris",
            "Kohistan pahad girne se rasta band, lambi qataren lag gayin",
        ],
    ),
    HistoricalEvent(
        event_id="galiyat-monsoon-slide-2025",
        date_start=date(2025, 8, 18),
        date_end=date(2025, 8, 20),
        corridor="Murree-Nathia Gali-Abbottabad Road",
        region="murree",
        status="restricted",
        hazard_type="landslide",
        severity="warning",
        description="Minor landslides and thick fog between Changla Gali and Nathia Gali; single lane open.",
        sample_texts=[
            "گلیات روڈ پر مٹی کا تودہ گرنے سے ایک طرف کا راستہ کھلا ہے، احتیاط سے چلیں",
            "Nathia Gali road par Changla Gali k pas landslide, traffic one-way chal rahi hai",
            "Thick fog and mudslide near Nathia Gali, slow traffic movement on single track",
            "Galiyat road clear nahi hai puri tarah, single rasta khula hai",
        ],
    ),
    HistoricalEvent(
        event_id="swat-malam-jabba-winter-normal",
        date_start=date(2026, 2, 5),
        date_end=date(2026, 2, 7),
        corridor="Malam Jabba Road",
        region="swat",
        status="open",
        hazard_type="none",
        severity="advisory",
        description="Road clear, sunny conditions; normal traffic flow.",
        sample_texts=[
            "ملم جبہ روڈ ہر قسم کی ٹریفک کے لیے بالکل کھلی اور صاف ہے",
            "Malam Jabba road bilkul clear aur khuli hai, mausam khushgawar hai",
            "Malam Jabba road is open and clear for all vehicles, smooth flow",
            "Road band nahi hai, subah se traffic rawan dawan hai",
            "All routes to Malam Jabba clear, safe to travel today",
        ],
    ),
    HistoricalEvent(
        event_id="galiyat-ayubia-clear-control",
        date_start=date(2025, 9, 10),
        date_end=date(2025, 9, 12),
        corridor="Murree to Ayubia Route",
        region="murree",
        status="open",
        hazard_type="none",
        severity="advisory",
        description="Dry sunny weather, no hazards reported, full accessibility.",
        sample_texts=[
            "مری سے ایوبیہ روڈ بالکل صاف اور ٹریفک رواں دواں ہے",
            "Murree se Ayubia tak rasta bilkul saaf hai koi masla nahi",
            "Weather clear and road completely open between Murree and Ayubia",
            "Koi rasta band nahi hai, tourists easily visit kr sakte hain",
        ],
    ),
]

