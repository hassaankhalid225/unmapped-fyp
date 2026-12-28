/**
 * Turns the backend's data into the shapes the pages show.
 * Real columns win; `records` holds the details the core tables have no column for.
 */
import { formatMonths, NOT_SPECIFIED } from "@/lib/months";
import { haversineMeters } from "@/lib/utils";
import { DEFAULT_SETTINGS, SAMPLE_ROUTES, SAMPLE_SERVICES } from "@/data/sample-data";
import type {
  AccessibilityType,
  AdminAccount,
  AdminRole,
  AdminSession,
  AuditActionType,
  AuditLogEntry,
  CandidateStatus,
  DiscoverySource,
  HazardRecord,
  HazardSeverity,
  HazardStatus,
  HazardType,
  ItineraryRecord,
  JourneyRecord,
  JourneyStatus,
  MLModelStatus,
  NotificationItem,
  PaymentTransaction,
  PlatformSettings,
  PlatformUser,
  ReportItem,
  ReportStatus,
  RouteRecord,
  ServicePlace,
  SpotCategory,
  TouristSpot,
  TravelGroup,
  VerificationCandidate,
  VerificationChecklist,
  VerificationStatus,
} from "@/types";

type Extras = Record<string, unknown>;

export interface ApiUser {
  id: string;
  email: string;
  full_name: string;
  role: "traveller" | "moderator" | "admin";
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface ApiRegion {
  id: string;
  slug: string;
  name: string;
  west: number;
  south: number;
  east: number;
  north: number;
}

interface ApiPlace {
  id: string;
  region_id: string;
  name: string;
  description: string | null;
  category: string;
  lat: number;
  lng: number;
  popularity: number;
  safety_tier: "A" | "B" | "C";
  access_difficulty: number;
  best_months: number[];
  visit_duration_min: number;
  entry_fee_pkr: number | null;
  verification_status: "candidate" | "pending" | "verified" | "rejected";
  source: string;
  photos: string[];
  rating_avg: number | null;
  rating_count: number;
  created_at: string;
  updated_at: string;
}

interface ApiCandidate {
  id: string;
  region_id: string | null;
  name: string;
  description: string | null;
  lat: number | null;
  lng: number | null;
  credibility: number | null;
  evidence: { snippet?: string; url?: string; source?: string; photo_url?: string | null }[];
  status: "new" | "in_review" | "approved" | "merged" | "rejected";
  created_at: string;
  merged_into_place_id: string | null;
  from_user: boolean;
}

interface ApiHazard {
  id: string;
  type: string;
  severity: "info" | "warning" | "danger";
  title: string;
  description: string | null;
  geometry: { type: string; coordinates: unknown };
  valid_from: string | null;
  valid_to: string | null;
  source: string;
  created_at: string;
  created_by_name: string | null;
}

interface ApiReview {
  id: string;
  place_id: string;
  place_name: string;
  author_id: string | null;
  author_name: string | null;
  rating: number;
  body: string | null;
  is_hidden: boolean;
  created_at: string;
}

interface ApiTrip {
  id: string;
  title: string | null;
  owner_id: string;
  owner_name: string;
  region: string;
  start_label: string | null;
  start_date: string | null;
  days: number;
  status: "draft" | "planned" | "active" | "completed";
  version: number;
  stops: string[];
  travel_minutes: number;
  members: { id: string; name: string; role: "owner" | "member" }[];
  created_at: string;
  updated_at: string;
}

interface ApiBooking {
  id: string;
  booking_code: string;
  booking_type: "guide" | "experience";
  item_title: string | null;
  user_id: string;
  user_name: string;
  user_email: string;
  total_pkr: number;
  status: "pending" | "confirmed" | "completed" | "cancelled";
  created_at: string;
}

interface ApiAudit {
  id: string;
  actor_id: string | null;
  actor_email: string | null;
  actor_role: ApiUser["role"] | null;
  action: string;
  entity: string;
  entity_id: string | null;
  diff: Record<string, unknown>;
  created_at: string;
}

export interface ApiState {
  me: ApiUser;
  regions: ApiRegion[];
  places: ApiPlace[];
  candidates: ApiCandidate[];
  hazards: ApiHazard[];
  reviews: ApiReview[];
  staff: ApiUser[];
  users: ApiUser[];
  trips: ApiTrip[];
  bookings: ApiBooking[];
  audit_logs: ApiAudit[];
  records: Record<string, Record<string, Extras>>;
}

export interface ApiModels {
  registered: Record<
    string,
    { version?: string; created_at?: string; metrics?: Record<string, unknown>; synthetic?: boolean }
  >;
  serving: Record<string, string>;
}

export interface PanelState {
  spots: TouristSpot[];
  candidates: VerificationCandidate[];
  routes: RouteRecord[];
  itineraries: ItineraryRecord[];
  services: ServicePlace[];
  hazards: HazardRecord[];
  users: PlatformUser[];
  groups: TravelGroup[];
  journeys: JourneyRecord[];
  reports: ReportItem[];
  payments: PaymentTransaction[];
  auditLogs: AuditLogEntry[];
  adminAccounts: AdminAccount[];
  settings: PlatformSettings;
  notifications: NotificationItem[];
  regions: ApiRegion[];
  mlModels: MLModelStatus[];
}

// ------------------------------------------------------------------ value maps
const CATEGORY_TO_API: Record<SpotCategory, string> = {
  Mountains: "viewpoint",
  Viewpoints: "viewpoint",
  Lakes: "lake",
  Waterfalls: "waterfall",
  "Hiking Trails": "trail",
  Valleys: "meadow",
  "Historical Places": "heritage",
  "Adventure Activities": "adventure",
  Restaurants: "food",
  Other: "other",
};
const CATEGORY_FROM_API: Record<string, SpotCategory> = {
  viewpoint: "Viewpoints",
  lake: "Lakes",
  waterfall: "Waterfalls",
  meadow: "Valleys",
  trail: "Hiking Trails",
  heritage: "Historical Places",
  religious: "Historical Places",
  food: "Restaurants",
  adventure: "Adventure Activities",
};
const ACCESS_LEVEL: Record<AccessibilityType, number> = {
  Car: 1,
  Motorcycle: 2,
  Jeep: 3,
  "Hiking / On Foot": 4,
  "Restricted Access": 5,
};
const ACCESS_BY_LEVEL = Object.fromEntries(
  Object.entries(ACCESS_LEVEL).map(([label, level]) => [level, label])
) as Record<number, AccessibilityType>;
const HAZARD_TO_API: Record<HazardType, string> = {
  Landslide: "landslide",
  "Heavy Snowfall": "snow",
  "Flash Flood": "flood",
  "Road Closure": "road_closure",
  "Damaged Road": "road_closure",
  "Dangerous Weather": "weather_warning",
  Other: "other",
};
const HAZARD_FROM_API: Record<string, HazardType> = {
  landslide: "Landslide",
  snow: "Heavy Snowfall",
  flood: "Flash Flood",
  road_closure: "Road Closure",
  weather_warning: "Dangerous Weather",
};
const SEVERITY_TO_API: Record<HazardSeverity, ApiHazard["severity"]> = {
  Low: "info",
  Medium: "warning",
  High: "danger",
  Critical: "danger",
};
const SEVERITY_FROM_API = { info: "Low", warning: "Medium", danger: "High" } as const;
const PLACE_SOURCE: Record<string, DiscoverySource> = {
  ml: "AI Discovery",
  user: "Community Submission",
  osm: "OpenStreetMap",
};
const STATUS_TO_API: Record<VerificationStatus, ApiPlace["verification_status"]> = {
  Verified: "verified",
  Pending: "pending",
  "Under Review": "pending",
  Rejected: "rejected",
  Archived: "rejected",
};
const STATUS_FROM_API = {
  candidate: "Pending",
  pending: "Pending",
  verified: "Verified",
  rejected: "Rejected",
} as const;
const CANDIDATE_STATUS: Record<ApiCandidate["status"], CandidateStatus> = {
  new: "New Candidate",
  in_review: "Under Review",
  approved: "Approved",
  merged: "Merged / Duplicate",
  rejected: "Rejected",
};
const PROVINCE_BY_REGION: Record<string, string> = {
  "swat-malam-jabba": "Khyber Pakhtunkhwa",
  "murree-galiyat": "Punjab",
};

export const EMPTY_CHECKLIST: VerificationChecklist = {
  dualSourceConfirmed: false,
  dualSourceNote: "",
  satellitePinpointed: false,
  safetyTierAssigned: null,
  safetyTierReason: "",
  seasonalAccessibilityVerified: false,
  seasonalRestrictionNote: "",
  landRightsAndSafetyConfirmed: false,
  landRightsNote: "",
};

const text = (v: unknown, fallback = ""): string => (typeof v === "string" && v ? v : fallback);
const list = (v: unknown): string[] =>
  Array.isArray(v) ? v.filter((x): x is string => typeof x === "string") : [];

export function regionAt(regions: ApiRegion[], lat: number, lng: number): ApiRegion | undefined {
  return regions.find((r) => lat >= r.south && lat <= r.north && lng >= r.west && lng <= r.east);
}

// ---------------------------------------------------------------- panel -> API
/** Request body for the changed fields of a spot only. */
export function spotToApi(
  patch: Partial<TouristSpot>,
  parseMonths: (t: string) => number[] | null
): Record<string, unknown> {
  const body: Record<string, unknown> = {};
  const extras: Extras = {};
  if (patch.name !== undefined) body.name = patch.name;
  if (patch.description !== undefined) body.description = patch.description;
  if (patch.latitude !== undefined || patch.longitude !== undefined) {
    body.lat = patch.latitude;
    body.lng = patch.longitude;
  }
  if (patch.category) {
    body.category = CATEGORY_TO_API[patch.category];
    extras.category = patch.category;
  }
  if (patch.safetyTier) body.safety_tier = patch.safetyTier;
  if (patch.accessibilityType) {
    body.access_difficulty = ACCESS_LEVEL[patch.accessibilityType];
    extras.accessibilityType = patch.accessibilityType;
  }
  if (patch.bestVisitingSeason !== undefined) {
    const months = parseMonths(patch.bestVisitingSeason);
    if (months) body.best_months = months;
    extras.bestVisitingSeason = patch.bestVisitingSeason;
  }
  if (patch.estimatedVisitMinutes !== undefined) body.visit_duration_min = patch.estimatedVisitMinutes;
  if (patch.entryFeePkr !== undefined) body.entry_fee_pkr = Math.round(patch.entryFeePkr);
  if (patch.verificationStatus) {
    body.verification_status = STATUS_TO_API[patch.verificationStatus];
    extras.verificationStatus = patch.verificationStatus;
  }
  if (patch.images?.[0]) body.photo_url = patch.images[0];
  for (const key of [
    "region",
    "city",
    "recommendedStayDays",
    "accessibilityNotes",
    "openingHours",
    "seasonalRestrictions",
    "discoverySource",
    "safetyNotes",
    "nearbyAttractions",
    "nearbyRestaurants",
    "nearbyFacilities",
  ] as const) {
    if (patch[key] !== undefined) extras[key] = patch[key];
  }
  return { ...body, extras };
}

export function hazardToApi(h: HazardRecord): Record<string, unknown> {
  return {
    id: h.id,
    hazard: {
      type: HAZARD_TO_API[h.type],
      severity: SEVERITY_TO_API[h.severity],
      title: h.title,
      // Travellers read this text in the app; the operational details stay in the panel.
      description: h.alertMessageForMobile,
      geometry: { type: "Point", coordinates: [h.longitude, h.latitude] },
      valid_to: h.expiresAt,
    },
    extras: {
      type: h.type,
      severity: h.severity,
      details: h.description,
      affectedLocation: h.affectedLocation,
      region: h.region,
      affectedRoute: h.affectedRoute,
      reportingSource: h.reportingSource,
      expiresAt: h.expiresAt,
      status: "Active",
    },
  };
}

export function approvalToApi(c: VerificationCandidate): Record<string, unknown> {
  return {
    category: CATEGORY_TO_API[c.category],
    safety_tier: c.checklist.safetyTierAssigned,
    access_difficulty: c.checklist.safetyTierAssigned === "C" ? 4 : 2,
  };
}

// ---------------------------------------------------------------- API -> panel
export function toRole(role: ApiUser["role"] | null): AdminRole {
  return role === "admin" ? "SUPER_ADMIN" : "MODERATOR";
}

export function toSession(me: ApiUser): AdminSession {
  return { id: me.id, name: me.full_name, email: me.email, role: toRole(me.role) };
}

function toSpot(p: ApiPlace, x: Extras, regions: ApiRegion[]): TouristSpot {
  const region = regions.find((r) => r.id === p.region_id);
  const savedCategory = x.category as SpotCategory | undefined;
  const savedAccess = x.accessibilityType as AccessibilityType | undefined;
  const savedStatus = x.verificationStatus as VerificationStatus | undefined;
  const months = p.best_months.length > 0 ? formatMonths(p.best_months) : "";
  return {
    id: p.id,
    name: p.name,
    description: p.description ?? "",
    region: text(x.region, PROVINCE_BY_REGION[region?.slug ?? ""] ?? "Khyber Pakhtunkhwa"),
    city: text(x.city, region?.name),
    latitude: p.lat,
    longitude: p.lng,
    category:
      savedCategory && CATEGORY_TO_API[savedCategory] === p.category
        ? savedCategory
        : (CATEGORY_FROM_API[p.category] ?? "Other"),
    images: p.photos,
    averageRating: p.rating_avg ?? 0,
    reviewCount: p.rating_count,
    popularityScore: Math.round(p.popularity * 100),
    estimatedVisitMinutes: p.visit_duration_min,
    recommendedStayDays: typeof x.recommendedStayDays === "number" ? x.recommendedStayDays : 1,
    accessibilityType:
      savedAccess && ACCESS_LEVEL[savedAccess] === p.access_difficulty
        ? savedAccess
        : (ACCESS_BY_LEVEL[p.access_difficulty] ?? "Car"),
    accessibilityNotes: text(x.accessibilityNotes),
    openingHours: text(x.openingHours, NOT_SPECIFIED),
    entryFeePkr: p.entry_fee_pkr ?? 0,
    bestVisitingSeason: months || text(x.bestVisitingSeason, NOT_SPECIFIED),
    seasonalRestrictions: text(x.seasonalRestrictions, NOT_SPECIFIED),
    safetyTier: p.safety_tier,
    verificationStatus:
      savedStatus && STATUS_TO_API[savedStatus] === p.verification_status
        ? savedStatus
        : STATUS_FROM_API[p.verification_status],
    discoverySource: (x.discoverySource as DiscoverySource) ?? PLACE_SOURCE[p.source] ?? "Manual Admin",
    nearbyAttractions: list(x.nearbyAttractions),
    nearbyRestaurants: list(x.nearbyRestaurants),
    nearbyFacilities: list(x.nearbyFacilities),
    safetyNotes: text(x.safetyNotes),
    isDemoData: false,
    createdAt: p.created_at,
    updatedAt: p.updated_at,
  };
}

const CATEGORY_WORDS: [RegExp, SpotCategory][] = [
  [/\b(water)?falls?\b|abshar/i, "Waterfalls"],
  [/\blake\b|\bdand\b|jheel/i, "Lakes"],
  [/\bmeadows?\b|\bvalley\b|\bbanda\b/i, "Valleys"],
  [/\btrail\b|\btrack\b|\btrek\b/i, "Hiking Trails"],
  [/\bfort\b|\bstupa\b|\bruins\b/i, "Historical Places"],
  [/\bpeak\b|\btop\b|view ?point/i, "Viewpoints"],
];

function similarity(a: string, b: string): number {
  const words = (s: string) => new Set(s.toLowerCase().match(/[a-z]+/g) ?? []);
  const x = words(a);
  const y = words(b);
  const same = [...x].filter((w) => y.has(w)).length;
  return same / Math.max(1, x.size + y.size - same);
}

function toCandidate(
  c: ApiCandidate,
  x: Extras,
  spots: TouristSpot[],
  regions: ApiRegion[]
): VerificationCandidate {
  const region = regions.find((r) => r.id === c.region_id);
  const lat = c.lat ?? 0;
  const lng = c.lng ?? 0;
  const near =
    c.lat === null
      ? []
      : spots
          .filter((s) => s.id !== c.merged_into_place_id)
          .map((s) => ({ s, meters: Math.round(haversineMeters(lat, lng, s.latitude, s.longitude)) }))
          .sort((a, b) => a.meters - b.meters);
  const open = c.status === "new" || c.status === "in_review";
  let status = CANDIDATE_STATUS[c.status];
  if (open && x.needsEvidence) status = "Needs More Evidence";
  else if (c.status === "new" && (x.checklist || x.moderatorId)) status = "Under Review";
  return {
    id: c.id,
    locationName: c.name,
    region: PROVINCE_BY_REGION[region?.slug ?? ""] ?? "Region not set",
    city: region?.name ?? "Unknown area",
    category: CATEGORY_WORDS.find(([re]) => re.test(c.name))?.[1] ?? "Other",
    discoverySource: c.from_user ? "Community Submission" : "AI Discovery",
    aiGeneratedDescription: c.description ?? "No description was sent with this candidate.",
    sourceReferences: c.evidence.map((e, i) => {
      const link = e.url ?? e.photo_url ?? "";
      return {
        id: `${c.id}-${i}`,
        platform: e.source === "user" ? "Traveller" : "Web",
        url: /^https?:\/\//.test(link) ? link : "",
        authorHandle: e.source === "user" ? "sent in the app" : `Post ${i + 1}`,
        snippet: e.snippet ?? (e.photo_url ? "A photo was added." : "No photo was added."),
        capturedAt: c.created_at,
      };
    }),
    latitude: lat,
    longitude: lng,
    aiConfidenceScore: c.credibility ?? 0,
    submittedAt: c.created_at,
    status,
    assignedModeratorId: text(x.moderatorId) || undefined,
    assignedModeratorName: text(x.moderatorName) || undefined,
    nearbyKnownDestinations: near
      .filter((n) => n.meters <= 50_000)
      .slice(0, 4)
      .map(({ s, meters }) => ({ id: s.id, name: s.name, distanceKm: Math.round(meters / 100) / 10 })),
    duplicateSuggestions: open
      ? near
          .map(({ s, meters }) => ({
            id: s.id,
            name: s.name,
            similarityScore: similarity(c.name, s.name),
            distanceMeters: meters,
          }))
          .filter((d) => d.distanceMeters <= 200 || (d.distanceMeters <= 5000 && d.similarityScore >= 0.5))
          .slice(0, 3)
      : [],
    checklist: { ...EMPTY_CHECKLIST, ...(x.checklist as Partial<VerificationChecklist> | undefined) },
    rejectionReason: text(x.rejectionReason) || undefined,
    mergedIntoSpotId: c.merged_into_place_id ?? undefined,
    reviewHistory: (x.history as VerificationCandidate["reviewHistory"]) ?? [],
    isDemoData: false,
  };
}

function firstPoint(coordinates: unknown): [number, number] {
  let c = coordinates;
  while (Array.isArray(c) && Array.isArray(c[0])) c = c[0];
  return Array.isArray(c) ? [Number(c[0]), Number(c[1])] : [0, 0];
}

function toHazard(h: ApiHazard, x: Extras): HazardRecord {
  const [lng, lat] = firstPoint(h.geometry.coordinates);
  const active = h.valid_to === null || new Date(h.valid_to).getTime() > Date.now();
  const saved = x.status as HazardStatus | undefined;
  const status: HazardStatus = active
    ? "Active"
    : saved === "Disabled" || saved === "Resolved"
      ? saved
      : "Expired";
  return {
    id: h.id,
    title: h.title,
    type: (x.type as HazardType) ?? HAZARD_FROM_API[h.type] ?? "Other",
    description: text(x.details, h.description ?? ""),
    affectedLocation: text(x.affectedLocation, NOT_SPECIFIED),
    region: text(x.region, "Khyber Pakhtunkhwa"),
    latitude: lat,
    longitude: lng,
    affectedRoute: text(x.affectedRoute, NOT_SPECIFIED),
    severity: (x.severity as HazardSeverity) ?? SEVERITY_FROM_API[h.severity],
    reportedAt: h.created_at,
    expiresAt: active ? (h.valid_to ?? "No end date") : text(x.expiresAt, h.valid_to ?? ""),
    status,
    reportingSource: text(x.reportingSource, h.source.toUpperCase()),
    publishedByAdmin: h.created_by_name ?? "System",
    alertMessageForMobile: h.description ?? "",
    affectedRoutesList: [],
    impactedPlannedStops: [],
    isDemoData: false,
  };
}

/** Same rule as the backend: only High and Critical alerts remove stops from trips. */
export function withImpact(
  h: HazardRecord,
  spots: TouristSpot[],
  journeyStops: { id: string; title: string; stops: string[] }[],
  routes: RouteRecord[],
  radiusM: number
): HazardRecord {
  const danger = SEVERITY_TO_API[h.severity] === "danger";
  const impacted: HazardRecord["impactedPlannedStops"] = [];
  if (h.status === "Active") {
    for (const s of spots) {
      const meters = Math.round(haversineMeters(h.latitude, h.longitude, s.latitude, s.longitude));
      if (meters > radiusM) continue;
      const trip = journeyStops.find((j) => j.stops.includes(s.name));
      impacted.push({
        stopId: s.id,
        stopName: s.name,
        journeyId: trip?.id ?? "",
        journeyTitle: trip?.title ?? "not in a current trip",
        distanceMeters: meters,
        replanningStatus: danger ? "Flagged for Eviction" : "Warning Only",
      });
    }
  }
  const near = routes
    .filter(
      (r) =>
        r.name === h.affectedRoute ||
        r.waypoints.some(([lat, lng]) => haversineMeters(h.latitude, h.longitude, lat, lng) < 30_000)
    )
    .map((r) => r.name);
  return { ...h, impactedPlannedStops: impacted, affectedRoutesList: near.length ? near : [h.affectedRoute] };
}

const JOURNEY_STATUS: Record<ApiTrip["status"], JourneyStatus> = {
  draft: "Planned",
  planned: "Planned",
  active: "Active",
  completed: "Completed",
};

const tripTitle = (t: ApiTrip) => t.title || `${t.days}-day trip to ${t.region}`;

function toJourney(t: ApiTrip): JourneyRecord {
  return {
    id: t.id,
    title: tripTitle(t),
    ownerId: t.owner_id,
    ownerName: t.owner_name,
    groupId: t.members.length > 1 ? t.id : undefined,
    groupName: t.members.length > 1 ? "Group trip" : undefined,
    groupMemberCount: Math.max(1, t.members.length),
    startLocation: t.start_label || "Chosen in the app",
    destination: t.region,
    plannedDays: t.days,
    createdAt: t.created_at,
    startedAt: t.start_date ?? t.created_at,
    status: JOURNEY_STATUS[t.status],
    lastLocationUpdateAt: t.updated_at,
    nextPlannedStop: t.stops[0] ?? "No stops yet",
    isDemoData: false,
  };
}

function toItinerary(t: ApiTrip, x: Extras): ItineraryRecord {
  return {
    id: t.id,
    name: tripTitle(t),
    startLocation: t.start_label || "Chosen in the app",
    finalDestination: t.region,
    daysCount: t.days,
    recommendedStops: t.stops,
    estimatedTotalTravelMinutes: t.travel_minutes,
    status: (x.status as ItineraryRecord["status"]) ?? "Optimizer Generated",
    optimizerVersion: `plan version ${t.version}`,
    createdAt: t.created_at,
    adminCorrectionNote: text(x.note) || undefined,
    isDemoData: false,
  };
}

function toPayment(b: ApiBooking): PaymentTransaction {
  const status = ({
    pending: "Pending",
    confirmed: "Confirmed",
    completed: "Completed",
    cancelled: "Cancelled",
  } as const)[b.status];
  return {
    id: b.id,
    transactionRef: b.booking_code,
    userId: b.user_id,
    userName: b.user_name,
    userEmail: b.user_email,
    amountPkr: b.total_pkr,
    paymentDate: b.created_at,
    provider: "Paid on site",
    status,
    serviceType: `${b.booking_type === "guide" ? "Guide" : "Experience"}: ${b.item_title ?? "Unknown"}`,
    isDemoData: false,
  };
}

function toReport(r: ApiReview, x: Extras): ReportItem {
  const saved = x.status as ReportStatus | undefined;
  return {
    id: r.id,
    type: "User Review",
    targetType: "Tourist Spot",
    targetId: r.place_id,
    targetName: r.place_name,
    reporterName: r.author_name ?? "Deleted user",
    rating: r.rating,
    comment: r.body || "No text, only a rating.",
    status: r.is_hidden ? "Rejected" : saved && saved !== "Rejected" ? saved : "Open",
    createdAt: r.created_at,
    moderationNote: text(x.note) || undefined,
    isDemoData: false,
  };
}

function toAccount(u: ApiUser): AdminAccount {
  return {
    id: u.id,
    name: u.full_name,
    email: u.email,
    role: toRole(u.role),
    status: u.is_active ? "ACTIVE" : "INACTIVE",
    createdAt: u.created_at,
  };
}

const AUDIT: Record<string, [AuditActionType, string]> = {
  "candidate.approve": ["SPOT_APPROVED", "Approved candidate"],
  "candidate.reject": ["SPOT_REJECTED", "Rejected candidate"],
  "candidate.merge": ["CANDIDATE_MERGED", "Merged duplicate candidate"],
  "place.create": ["SPOT_CREATED", "Added tourist spot"],
  "place.update": ["DESTINATION_EDITED", "Updated tourist spot"],
  "place.deactivate": ["SPOT_DELETED", "Deleted tourist spot"],
  "hazard.create": ["HAZARD_PUBLISHED", "Published alert"],
  "hazard.expire": ["HAZARD_RESOLVED", "Ended alert"],
  "hazard.activate": ["HAZARD_UPDATED", "Re-activated alert"],
  "review.moderate": ["REPORT_MODERATED", "Moderated review of"],
  "booking.status": ["BOOKING_UPDATED", "Changed booking"],
  "staff.add": ["ADMIN_CREATED", "Added staff member"],
  "settings.save": ["SETTINGS_UPDATED", "Updated platform settings"],
  "service.save": ["SERVICE_EDITED", "Saved service"],
  "route.save": ["ROUTE_EDITED", "Saved route"],
  "itinerary.save": ["ITINERARY_NOTED", "Added a note to itinerary"],
};

function toAudit(a: ApiAudit, names: Map<string, string>, users: Map<string, ApiUser>): AuditLogEntry {
  let [actionType, verb] = AUDIT[a.action] ?? (["OTHER", a.action] as [AuditActionType, string]);
  const key = a.entity_id ?? text(a.diff.key);
  if (a.action === "user.patch") {
    const isStaff = users.get(key) !== undefined && users.get(key)?.role !== "traveller";
    if (a.diff.role) [actionType, verb] = ["ADMIN_ROLE_CHANGED", "Changed role of"];
    else if (a.diff.is_active === false) [actionType, verb] = ["USER_SUSPENDED", isStaff ? "Deactivated" : "Suspended"];
    else [actionType, verb] = ["USER_REACTIVATED", "Reactivated"];
  }
  const name =
    names.get(key) ?? (text(a.diff.name) || text(a.diff.title) || text(a.diff.email) || (key ? key.slice(0, 8) : ""));
  return {
    id: a.id,
    timestamp: a.created_at,
    adminId: a.actor_id ?? "",
    adminEmail: a.actor_email ?? "Deleted account",
    adminRole: toRole(a.actor_role),
    actionType,
    affectedRecord: name || a.entity,
    ipAddress: "Not recorded",
    newValues: a.diff,
    summary: name && a.entity !== "settings" ? `${verb} "${name}".` : `${verb}.`,
    immutable: true,
  };
}

function toModels(models: ApiModels | null): MLModelStatus[] {
  const served = (key: string) => {
    const v = models?.serving[key];
    return v && !v.startsWith("fallback") ? v : null;
  };
  const row = (
    id: MLModelStatus["id"],
    name: string,
    purpose: string,
    runs: MLModelStatus["runs"],
    key?: string
  ): MLModelStatus => {
    const version = key ? served(key) : null;
    const reg = key ? models?.registered[key] : undefined;
    return {
      id,
      code: { SPATIAL_RESOLVER: "Resolver", M3B: "M3b" }[id as string] ?? id,
      name,
      purpose,
      runs,
      version: version ?? (runs === "In the backend" ? "basic estimate" : "saved with each candidate"),
      status:
        runs === "Discovery pipeline" ? "Runs separately" : version ? "In use" : "Basic estimate in use",
      trainedAt: version ? reg?.created_at : undefined,
      trainingData: runs === "Discovery pipeline" ? "See ML README" : version ? (reg?.synthetic ? "Synthetic" : "Collected") : "None",
      accuracy: "Not measured on field data yet",
    };
  };
  return [
    row("M1", "Place Name Extractor", "Finds place names in captions and posts.", "Discovery pipeline"),
    row("M2", "Hidden Spot Classifier", "Decides whether a post is about a lesser-known place.", "Discovery pipeline"),
    row("SPATIAL_RESOLVER", "Location Resolver", "Turns a place name into map coordinates.", "Discovery pipeline"),
    row("HDBSCAN", "Duplicate Grouping", "Joins posts about the same place.", "Discovery pipeline"),
    row("M3", "Credibility Score", "Scores how far a candidate can be trusted.", "Discovery pipeline"),
    row("M4", "Mountain Travel Time", "Corrects driving times on mountain roads.", "In the backend", "m4_travel_time"),
    row("M5", "Visit Duration", "Predicts how long travellers stay at a place.", "In the backend", "m5_visit_duration"),
  ];
}

export function toPanelState(api: ApiState, models: ApiModels | null, readIds: Set<string>): PanelState {
  const rec = (kind: string, key: string): Extras => api.records[kind]?.[key] ?? {};
  const settings: PlatformSettings = { ...DEFAULT_SETTINGS, ...rec("settings", "platform") };
  const spots = api.places.map((p) => toSpot(p, rec("place", p.id), api.regions));
  const candidates = api.candidates.map((c) => toCandidate(c, rec("candidate", c.id), spots, api.regions));

  const savedRoutes = SAMPLE_ROUTES.map((r) => ({ ...r, ...rec("route", r.id) }) as RouteRecord);
  const journeyStops = api.trips
    .filter((t) => t.status !== "completed")
    .map((t) => ({ id: t.id, title: tripTitle(t), stops: t.stops }));
  const hazards = api.hazards.map((h) =>
    withImpact(
      toHazard(h, rec("hazard", h.id)),
      spots,
      journeyStops,
      savedRoutes,
      settings.spatialEvictionRadiusMeters
    )
  );
  const routes = savedRoutes.map((r) => {
    const ids = hazards
      .filter((h) => h.status === "Active" && h.affectedRoutesList.includes(r.name))
      .map((h) => h.id);
    return { ...r, activeHazardIds: ids, status: ids.length && r.status === "Open" ? "Hazard Impacted" : r.status };
  });

  const sampleIds = new Set(SAMPLE_SERVICES.map((s) => s.id));
  const savedServices = api.records.service ?? {};
  const services = [
    ...Object.entries(savedServices)
      .filter(([id]) => !sampleIds.has(id))
      .map(([id, data]) => ({ ...data, id, isDemoData: false }) as unknown as ServicePlace & { deleted?: boolean }),
    ...SAMPLE_SERVICES.map((s) => ({ ...s, ...savedServices[s.id] }) as ServicePlace & { deleted?: boolean }),
  ].filter((s) => !s.deleted);

  const reports = api.reviews.map((r) => toReport(r, rec("review", r.id)));
  const users = api.users.map((u): PlatformUser => {
    const trips = api.trips.filter((t) => t.owner_id === u.id);
    return {
      id: u.id,
      name: u.full_name,
      email: u.email,
      registeredAt: u.created_at,
      status: u.is_active ? "Active" : "Suspended",
      totalJourneys: trips.length,
      lastActiveAt: [u.updated_at, ...trips.map((t) => t.updated_at)].sort().at(-1) as string,
      reviewsCount: api.reviews.filter((r) => r.author_id === u.id).length,
      isDemoData: false,
    };
  });
  const groups = api.trips
    .filter((t) => t.members.length > 1)
    .map(
      (t): TravelGroup => ({
        id: t.id,
        name: tripTitle(t),
        ownerId: t.owner_id,
        ownerName: t.owner_name,
        members: t.members.map((m) => ({ id: m.id, name: m.name, role: m.role === "owner" ? "Owner" : "Member" })),
        associatedJourneyId: t.id,
        associatedJourneyName: tripTitle(t),
        createdAt: t.created_at,
        status: t.status === "completed" ? "Completed" : "Active",
        isDemoData: false,
      })
    );
  const payments = api.bookings.map(toPayment);

  const names = new Map<string, string>();
  for (const p of api.places) names.set(p.id, p.name);
  for (const c of api.candidates) names.set(c.id, c.name);
  for (const h of api.hazards) names.set(h.id, h.title);
  for (const r of api.reviews) names.set(r.id, r.place_name);
  for (const b of api.bookings) names.set(b.id, b.booking_code);
  for (const t of api.trips) names.set(t.id, tripTitle(t));
  for (const s of services) names.set(s.id, s.name);
  for (const r of routes) names.set(r.id, r.name);
  const people = new Map([...api.users, ...api.staff].map((u) => [u.id, u]));
  for (const u of people.values()) names.set(u.id, u.email);

  const alerts: Omit<NotificationItem, "read">[] = [];
  if (settings.notifyCriticalHazards) {
    for (const h of hazards) {
      if (h.status === "Active" && (h.severity === "High" || h.severity === "Critical")) {
        alerts.push({
          id: `hazard-${h.id}`,
          title: h.title,
          description: `${h.severity} alert is live in the app.`,
          severity: "critical",
          timestamp: h.reportedAt,
          href: "/hazards",
        });
      }
    }
  }
  for (const c of candidates) {
    if (c.status !== "New Candidate") continue;
    if (c.discoverySource === "AI Discovery" && !(settings.notifyHighConfidenceCandidates && c.aiConfidenceScore >= 0.9)) continue;
    alerts.push({
      id: `candidate-${c.id}`,
      title: `New candidate: ${c.locationName}`,
      description: c.discoverySource === "AI Discovery" ? "High credibility score." : "Sent by a traveller.",
      severity: "info",
      timestamp: c.submittedAt,
      href: "/verification",
    });
  }
  for (const p of payments) {
    if (p.status !== "Pending") continue;
    alerts.push({
      id: `booking-${p.id}`,
      title: `Booking ${p.transactionRef} is waiting`,
      description: p.serviceType,
      severity: "warning",
      timestamp: p.paymentDate,
      href: "/payments",
    });
  }

  return {
    spots,
    candidates,
    routes,
    itineraries: api.trips.map((t) => toItinerary(t, rec("itinerary", t.id))),
    services,
    hazards,
    users,
    groups,
    journeys: api.trips.map(toJourney),
    reports,
    payments,
    auditLogs: api.audit_logs.map((a) => toAudit(a, names, people)),
    adminAccounts: api.staff.map(toAccount),
    settings,
    notifications: alerts
      .sort((a, b) => b.timestamp.localeCompare(a.timestamp))
      .slice(0, 12)
      .map((n) => ({ ...n, read: readIds.has(n.id) })),
    regions: api.regions,
    mlModels: toModels(models),
  };
}
