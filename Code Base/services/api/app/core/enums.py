"""Domain enums shared by DB models, schemas and the planner. Single source of truth."""

from __future__ import annotations

from enum import StrEnum


class UserRole(StrEnum):
    TRAVELLER = "traveller"
    MODERATOR = "moderator"
    ADMIN = "admin"


class Pace(StrEnum):
    RELAXED = "relaxed"
    NORMAL = "normal"
    PACKED = "packed"


class BudgetBand(StrEnum):
    LOW = "low"
    MID = "mid"
    HIGH = "high"


class VehicleType(StrEnum):
    CAR = "car"
    SUV_4X4 = "suv_4x4"
    MOTORBIKE = "motorbike"
    PUBLIC = "public"


class PlaceCategory(StrEnum):
    VIEWPOINT = "viewpoint"
    LAKE = "lake"
    WATERFALL = "waterfall"
    MEADOW = "meadow"
    TRAIL = "trail"
    HERITAGE = "heritage"
    RELIGIOUS = "religious"
    FOOD = "food"
    MARKET = "market"
    PARK = "park"
    ADVENTURE = "adventure"
    OTHER = "other"


class VerificationStatus(StrEnum):
    CANDIDATE = "candidate"
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"


class PlaceSource(StrEnum):
    OSM = "osm"
    ML = "ml"
    USER = "user"
    ADMIN = "admin"


class SafetyTier(StrEnum):
    A = "A"  # family-safe
    B = "B"  # some caution
    C = "C"  # experienced travellers only


class CandidateStatus(StrEnum):
    NEW = "new"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    MERGED = "merged"
    REJECTED = "rejected"


class TripStatus(StrEnum):
    DRAFT = "draft"
    PLANNED = "planned"
    ACTIVE = "active"
    COMPLETED = "completed"


class HazardType(StrEnum):
    ROAD_CLOSURE = "road_closure"
    LANDSLIDE = "landslide"
    SNOW = "snow"
    FLOOD = "flood"
    WEATHER_WARNING = "weather_warning"
    OTHER = "other"


class HazardSeverity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    DANGER = "danger"


class HazardSource(StrEnum):
    NDMA = "ndma"
    PMD = "pmd"
    NHMP = "nhmp"
    NHA = "nha"
    ADMIN = "admin"
    USER = "user"


class BookingStatus(StrEnum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class BookingType(StrEnum):
    GUIDE = "guide"
    EXPERIENCE = "experience"


class NotificationType(StrEnum):
    HAZARD = "hazard"
    BOOKING = "booking"
    VERIFICATION = "verification"
    TRIP = "trip"
    SYSTEM = "system"


class GroupRole(StrEnum):
    OWNER = "owner"
    MEMBER = "member"


class ExpenseCategory(StrEnum):
    FUEL = "fuel"
    FOOD = "food"
    STAY = "stay"
    TRANSPORT = "transport"
    TICKETS = "tickets"
    GUIDE = "guide"
    SHOPPING = "shopping"
    OTHER = "other"
    # A cash/JazzCash/Easypaisa payment between members that settles a debt. Not "spending".
    SETTLEMENT = "settlement"
