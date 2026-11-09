/** Admin panel config — single source of truth for branding & backend URL. */
export const site = {
  name: "Unmapped Admin",
  tagline: "Moderation & operations",
  apiUrl: process.env.API_URL ?? "http://localhost:8000/api/v1",
  tokenCookie: "um_admin_token",
  tokenMaxAgeSec: 60 * 15, // mirrors backend access_token_ttl_min
} as const;

export const PLACE_CATEGORIES = [
  "viewpoint", "lake", "waterfall", "meadow", "trail", "heritage",
  "religious", "food", "market", "park", "adventure", "other",
] as const;

export const HAZARD_TYPES = ["road_closure", "landslide", "snow", "flood", "weather_warning", "other"] as const;
export const HAZARD_SEVERITIES = ["info", "warning", "danger"] as const;
export const SAFETY_TIERS = ["A", "B", "C"] as const;
