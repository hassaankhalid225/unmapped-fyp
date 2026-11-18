// Mirrors backend Pydantic schemas (Documentation/05-API-Specification.md).
export type CandidateStatus = "new" | "in_review" | "approved" | "merged" | "rejected";

export interface Stats {
  users: number;
  trips: number;
  trips_last_7d: number;
  checkins: number;
  places_by_status: Record<string, number>;
  candidates_by_status: Record<string, number>;
  active_alerts: number;
  bookings: number;
  total_revenue_pkr: number;
  total_commission_pkr: number;
}

export interface Me {
  id: string;
  email: string;
  full_name: string;
  role: string;
}

export interface Analytics {
  total_places: number;
  verified_places: number;
  verified_pct: number;
  total_trips: number;
  total_revenue_pkr: number;
  new_users_30d: number;
  active_hazards: number;
  daily_series: { date: string; trips: number }[];
}

export type BookingStatus = "pending" | "confirmed" | "completed" | "cancelled";

export interface Booking {
  id: string;
  booking_code: string;
  booking_type: "guide" | "experience";
  item_title: string | null;
  customer_name: string | null;
  start_date: string;
  guests: number;
  days: number;
  total_pkr: number;
  commission_pkr: number;
  status: BookingStatus;
  created_at: string;
}

export interface Candidate {
  id: string;
  region_id: string | null;
  name: string;
  description: string | null;
  lat: number | null;
  lng: number | null;
  uncertainty_m: number | null;
  mention_count: number;
  distinct_authors: number;
  credibility: number | null;
  ml_scores: Record<string, unknown>;
  evidence: Array<Record<string, unknown>>;
  status: CandidateStatus;
  created_at: string | null;
}

export interface PlaceSummary {
  id: string;
  name: string;
  category: string;
  lat: number;
  lng: number;
  is_hidden: boolean;
  credibility: number;
  safety_tier: string;
  thumbnail: string | null;
}

export interface Page<T> {
  items: T[];
  next_cursor: string | null;
}

export interface Hazard {
  id: string;
  type: string;
  severity: "info" | "warning" | "danger";
  title: string;
  description: string | null;
  geometry: { type: string; coordinates: unknown };
  valid_from: string | null;
  valid_to: string | null;
  source: string;
}

export interface Region {
  id: string;
  slug: string;
  name: string;
  center_lat: number;
  center_lng: number;
  bbox: [number, number, number, number];
}

export interface AdminUser {
  id: string;
  email: string;
  full_name: string;
  role: "traveller" | "moderator" | "admin";
  is_active: boolean;
  created_at: string | null;
}

export interface AuditLog {
  id: string;
  actor_id: string | null;
  action: string;
  entity: string;
  entity_id: string | null;
  diff: Record<string, unknown>;
  created_at: string | null;
}
