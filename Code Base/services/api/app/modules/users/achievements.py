"""Explorer achievements: badges earned from real activity (check-ins, reviews, verified spots).

Pure function over a stats snapshot, so it is cheap to test and the rules live in one table.
Badges reward behaviour that helps the platform: visiting verified hidden spots, writing
reviews, and submitting spots that moderators approve (research data, Paper 1).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True, slots=True)
class ExplorerStats:
    checkins: int = 0
    hidden_checkins: int = 0
    distinct_places: int = 0
    distinct_categories: int = 0
    distinct_regions: int = 0
    lakes: int = 0
    reviews: int = 0
    submissions: int = 0
    approved_submissions: int = 0
    trips_planned: int = 0
    group_trips: int = 0


@dataclass(frozen=True, slots=True)
class BadgeRule:
    key: str
    title: str
    description: str
    icon: str  # a semantic icon key the apps map to their own icon set
    group: str  # explore | hidden | community | planning
    stat: str  # ExplorerStats field
    target: int


BADGES: Final[tuple[BadgeRule, ...]] = (
    # explore
    BadgeRule(
        "first_steps", "First Steps", "Check in at your first place.", "flag", "explore", "checkins", 1
    ),
    BadgeRule(
        "wanderer", "Wanderer", "Check in at 10 different places.", "hiking", "explore", "distinct_places", 10
    ),
    BadgeRule(
        "all_rounder",
        "All-Rounder",
        "Visit 5 kinds of places.",
        "category",
        "explore",
        "distinct_categories",
        5,
    ),
    BadgeRule(
        "two_valleys",
        "Two Valleys",
        "Check in in both Swat and Galiyat.",
        "landscape",
        "explore",
        "distinct_regions",
        2,
    ),
    BadgeRule("lake_lover", "Lake Lover", "Check in at 3 lakes.", "water", "explore", "lakes", 3),
    # hidden spots
    BadgeRule(
        "off_the_map",
        "Off the Map",
        "Visit your first verified hidden spot.",
        "explore",
        "hidden",
        "hidden_checkins",
        1,
    ),
    BadgeRule(
        "pathfinder",
        "Pathfinder",
        "Visit 5 verified hidden spots.",
        "travel_explore",
        "hidden",
        "hidden_checkins",
        5,
    ),
    BadgeRule(
        "unmapped_legend",
        "Unmapped Legend",
        "Visit 15 verified hidden spots.",
        "military_tech",
        "hidden",
        "hidden_checkins",
        15,
    ),
    # community
    BadgeRule(
        "storyteller", "Storyteller", "Write your first review.", "rate_review", "community", "reviews", 1
    ),
    BadgeRule("trusted_voice", "Trusted Voice", "Write 10 reviews.", "verified", "community", "reviews", 10),
    BadgeRule(
        "scout", "Scout", "Submit a spot for verification.", "add_location", "community", "submissions", 1
    ),
    BadgeRule(
        "cartographer",
        "Cartographer",
        "Get a submitted spot approved by moderators.",
        "map",
        "community",
        "approved_submissions",
        1,
    ),
    # planning
    BadgeRule("planner", "Planner", "Plan your first trip.", "event", "planning", "trips_planned", 1),
    BadgeRule("seasoned", "Seasoned Traveller", "Plan 5 trips.", "luggage", "planning", "trips_planned", 5),
    BadgeRule("squad", "Squad Goals", "Travel on a group trip.", "groups", "planning", "group_trips", 1),
)

# Points per earned badge feed the explorer level (shown on the profile).
LEVELS: Final[tuple[tuple[int, str], ...]] = (
    (0, "Trailblazer"),
    (3, "Explorer"),
    (6, "Pathfinder"),
    (10, "Mountain Sage"),
    (14, "Legend of the North"),
)


@dataclass(frozen=True, slots=True)
class Badge:
    rule: BadgeRule
    progress: int

    @property
    def earned(self) -> bool:
        return self.progress >= self.rule.target


@dataclass(frozen=True, slots=True)
class AchievementReport:
    badges: list[Badge]
    earned: int
    total: int
    level: str
    next_level: str | None
    badges_to_next_level: int


def evaluate(stats: ExplorerStats, rules: tuple[BadgeRule, ...] = BADGES) -> AchievementReport:
    badges = [Badge(r, min(int(getattr(stats, r.stat)), r.target)) for r in rules]
    earned = sum(1 for b in badges if b.earned)
    level, next_level, need = LEVELS[0][1], None, 0
    for threshold, name in LEVELS:
        if earned >= threshold:
            level = name
        else:
            next_level, need = name, threshold - earned
            break
    return AchievementReport(badges, earned, len(badges), level, next_level, need)
