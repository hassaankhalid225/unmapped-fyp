import type { AdminUser, Analytics, AuditLog, Booking, Candidate, Hazard, Page, PlaceSummary, Stats } from "../api/types";

let currentStats: Stats = {
  users: 142,
  trips: 389,
  trips_last_7d: 28,
  checkins: 512,
  active_alerts: 2,
  bookings: 0,
  total_revenue_pkr: 0,
  total_commission_pkr: 0,
  candidates_by_status: {
    new: 5,
    in_review: 2,
    approved: 18,
    rejected: 3,
  },
  places_by_status: {
    verified: 32,
    hidden: 12,
    rejected: 1,
  },
};

let currentCandidates: Candidate[] = [
  {
    id: "cand-1",
    region_id: "reg-swat",
    name: "Zero Point Malam Jabba",
    description: "Offbeat ridge point 20 min above Malam Jabba top, pristine views without commercial crowds. Discovered from local guide vlog.",
    lat: 34.7952,
    lng: 72.5841,
    uncertainty_m: 35,
    mention_count: 18,
    distinct_authors: 12,
    credibility: 0.94,
    ml_scores: { m1_ner_conf: 0.96, m2_hidden_prob: 0.91, m3_credibility: 0.94 },
    evidence: [
      { source: "youtube", author: "TravellerPk", snippet: "Malam Jabba se aage local ne Zero Point ka rasta bataya, Google Maps pe nahi hai" },
      { source: "user_submission", author: "Hassaan", snippet: "Field verified with local jeep driver" },
    ],
    status: "new",
    created_at: new Date(Date.now() - 3600000 * 4).toISOString(),
  },
  {
    id: "cand-2",
    region_id: "reg-swat",
    name: "Gabin Jabba Secret Waterfall",
    description: "Hidden spring waterfall tucked inside the pine forest 1.5 km off the main Gabin Jabba meadow track.",
    lat: 35.0312,
    lng: 72.4891,
    uncertainty_m: 45,
    mention_count: 14,
    distinct_authors: 9,
    credibility: 0.89,
    ml_scores: { m1_ner_conf: 0.92, m2_hidden_prob: 0.88, m3_credibility: 0.89 },
    evidence: [
      { source: "social_media", snippet: "Gabin jabba upper meadow se choti trail jati hai waterfall ki taraf" },
    ],
    status: "new",
    created_at: new Date(Date.now() - 3600000 * 12).toISOString(),
  },
  {
    id: "cand-3",
    region_id: "reg-murree",
    name: "Kuldana Hidden Ridge Viewpoint",
    description: "Secluded cliff ledge looking towards Kashmir valley through thick deodar woods.",
    lat: 33.9184,
    lng: 73.4112,
    uncertainty_m: 30,
    mention_count: 11,
    distinct_authors: 7,
    credibility: 0.84,
    ml_scores: { m1_ner_conf: 0.88, m2_hidden_prob: 0.82, m3_credibility: 0.84 },
    evidence: [
      { source: "user_submission", snippet: "Quiet sunrise spot near Kuldana, peaceful with no shops" },
    ],
    status: "new",
    created_at: new Date(Date.now() - 3600000 * 24).toISOString(),
  },
  {
    id: "cand-4",
    region_id: "reg-murree",
    name: "Dunga Gali Spring Cave",
    description: "Natural cold water cavern off the Pipeline Track, ancient stone formation.",
    lat: 34.0512,
    lng: 73.4102,
    uncertainty_m: 25,
    mention_count: 16,
    distinct_authors: 11,
    credibility: 0.91,
    ml_scores: { m1_ner_conf: 0.94, m2_hidden_prob: 0.90, m3_credibility: 0.91 },
    evidence: [
      { source: "osm_gazetteer", snippet: "Uncatalogued natural spring noted by local wildlife ranger" },
    ],
    status: "new",
    created_at: new Date(Date.now() - 3600000 * 36).toISOString(),
  },
  {
    id: "cand-5",
    region_id: "reg-swat",
    name: "Mahodand Upper Meadow Stream",
    description: "Quiet glacial stream 2 km past Mahodand Lake before Saifullah Lake.",
    lat: 35.3214,
    lng: 72.6315,
    uncertainty_m: 50,
    mention_count: 22,
    distinct_authors: 15,
    credibility: 0.92,
    ml_scores: { m1_ner_conf: 0.95, m2_hidden_prob: 0.89, m3_credibility: 0.92 },
    evidence: [
      { source: "youtube", snippet: "Mahodand lake se agay jeep track k sath khubsurat stream" },
    ],
    status: "new",
    created_at: new Date(Date.now() - 3600000 * 48).toISOString(),
  },
];

let currentPlaces: PlaceSummary[] = [
  {
    id: "p-1",
    name: "Malam Jabba Ski Resort",
    category: "viewpoint",
    lat: 34.799,
    lng: 72.5714,
    is_hidden: false,
    credibility: 0.99,
    safety_tier: "A",
    thumbnail: "https://images.unsplash.com/photo-1506744038136-46273834b3fb",
  },
  {
    id: "p-2",
    name: "Zero Point Malam Jabba",
    category: "viewpoint",
    lat: 34.7952,
    lng: 72.5841,
    is_hidden: true,
    credibility: 0.94,
    safety_tier: "B",
    thumbnail: "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b",
  },
  {
    id: "p-3",
    name: "White Palace Marghazar",
    category: "cultural",
    lat: 34.6854,
    lng: 72.3218,
    is_hidden: false,
    credibility: 0.97,
    safety_tier: "A",
    thumbnail: "https://images.unsplash.com/photo-1544735716-392fe2489ffa",
  },
  {
    id: "p-4",
    name: "Mall Road Murree",
    category: "other",
    lat: 33.9062,
    lng: 73.3903,
    is_hidden: false,
    credibility: 0.99,
    safety_tier: "A",
    thumbnail: "https://images.unsplash.com/photo-1519681393784-d120267933ba",
  },
  {
    id: "p-5",
    name: "Nathia Gali Pine Track",
    category: "trail",
    lat: 34.0722,
    lng: 73.3853,
    is_hidden: false,
    credibility: 0.96,
    safety_tier: "A",
    thumbnail: "https://images.unsplash.com/photo-1486870591958-9b9d0d1dda99",
  },
  {
    id: "p-6",
    name: "Ayubia Pipeline Track",
    category: "trail",
    lat: 34.0289,
    lng: 73.4011,
    is_hidden: false,
    credibility: 0.97,
    safety_tier: "A",
    thumbnail: "https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05",
  },
  {
    id: "p-7",
    name: "Mushkpuri Peak Trail",
    category: "trail",
    lat: 34.0612,
    lng: 73.4215,
    is_hidden: false,
    credibility: 0.98,
    safety_tier: "A",
    thumbnail: "https://images.unsplash.com/photo-1454496522488-7a8e488e8606",
  },
  {
    id: "p-8",
    name: "Gabin Jabba Secret Waterfall",
    category: "waterfall",
    lat: 35.0312,
    lng: 72.4891,
    is_hidden: true,
    credibility: 0.89,
    safety_tier: "B",
    thumbnail: "https://images.unsplash.com/photo-1432405972618-c60b0225b8f9",
  },
  {
    id: "p-9",
    name: "Fiza Gat Park Riverbank",
    category: "park",
    lat: 34.7891,
    lng: 72.3615,
    is_hidden: false,
    credibility: 0.93,
    safety_tier: "A",
    thumbnail: "https://images.unsplash.com/photo-1507525428034-b723cf961d3e",
  },
];

let currentHazards: Hazard[] = [
  {
    id: "haz-1",
    type: "snow",
    severity: "danger",
    title: "Murree Expressway: Snow & Black Ice Alert",
    description: "NHMP Advisory: Heavy snowfall and black ice near Toll Plaza. Tire chains mandatory.",
    geometry: { type: "Point", coordinates: [73.2842, 33.7845] },
    valid_from: new Date().toISOString(),
    valid_to: new Date(Date.now() + 86400000 * 2).toISOString(),
    source: "NHMP",
  },
  {
    id: "haz-2",
    type: "flood",
    severity: "warning",
    title: "Swat Riverbank High Discharge Warning",
    description: "PDMA / Met Dept alert: High water volume in Swat river; avoid riverside camping near Bahrain.",
    geometry: { type: "Point", coordinates: [72.5841, 35.1834] },
    valid_from: new Date().toISOString(),
    valid_to: new Date(Date.now() + 86400000).toISOString(),
    source: "PDMA",
  },
];

let currentUsers: AdminUser[] = [
  {
    id: "user-1",
    email: "admin@unmapped.pk",
    full_name: "Hassaan Khalid (Admin)",
    role: "admin",
    is_active: true,
    created_at: "2026-11-01T10:00:00Z",
  },
  {
    id: "user-2",
    email: "moderator@unmapped.pk",
    full_name: "Ahmad Raza (Swat Mod)",
    role: "moderator",
    is_active: true,
    created_at: "2026-11-05T12:30:00Z",
  },
  {
    id: "user-3",
    email: "bilal@gmail.com",
    full_name: "Bilal Khan",
    role: "traveller",
    is_active: true,
    created_at: "2026-11-08T15:20:00Z",
  },
  {
    id: "user-4",
    email: "usman.travel@yahoo.com",
    full_name: "Usman Ali",
    role: "traveller",
    is_active: true,
    created_at: "2026-11-09T09:15:00Z",
  },
  {
    id: "user-5",
    email: "hamza99@hotmail.com",
    full_name: "Hamza Tariq",
    role: "traveller",
    is_active: false,
    created_at: "2026-11-02T14:40:00Z",
  },
];

let currentAuditLogs: AuditLog[] = [
  {
    id: "audit-1",
    actor_id: "user-1",
    action: "approve_candidate",
    entity: "place_candidate",
    entity_id: "cand-1",
    diff: { name: "Zero Point Malam Jabba", status: "approved", safety_tier: "B" },
    created_at: new Date(Date.now() - 3600000 * 2).toISOString(),
  },
  {
    id: "audit-2",
    actor_id: "user-2",
    action: "create_hazard",
    entity: "hazard_alert",
    entity_id: "haz-1",
    diff: { title: "Murree Expressway Snow Advisory", severity: "danger" },
    created_at: new Date(Date.now() - 3600000 * 8).toISOString(),
  },
  {
    id: "audit-3",
    actor_id: "user-1",
    action: "verify_place",
    entity: "place",
    entity_id: "p-2",
    diff: { is_hidden: true, verified: true },
    created_at: new Date(Date.now() - 3600000 * 20).toISOString(),
  },
  {
    id: "audit-4",
    actor_id: "user-1",
    action: "suspend_user",
    entity: "user",
    entity_id: "user-5",
    diff: { is_active: false, reason: "Spam submissions" },
    created_at: new Date(Date.now() - 3600000 * 48).toISOString(),
  },
];

export function getMockStats(): Stats {
  return { ...currentStats };
}

/** Local demo mode only: a 30-day series derived from the mock stats. */
export function getMockAnalytics(): Analytics {
  const today = new Date();
  const verified = currentStats.places_by_status.verified ?? 0;
  const total = Object.values(currentStats.places_by_status).reduce((a, b) => a + b, 0);
  return {
    total_places: total,
    verified_places: verified,
    verified_pct: total ? Math.round((verified / total) * 100) : 0,
    total_trips: currentStats.trips,
    total_revenue_pkr: currentStats.total_revenue_pkr,
    new_users_30d: 0,
    active_hazards: currentStats.active_alerts,
    daily_series: Array.from({ length: 30 }, (_, i) => {
      const d = new Date(today);
      d.setDate(today.getDate() - 29 + i);
      return { date: d.toISOString().slice(0, 10), trips: (i * 7) % 5 };
    }),
  };
}

const daysAgo = (d: number) => new Date(Date.now() - d * 86_400_000).toISOString();

let currentBookings: Booking[] = [
  { id: "bk-1", booking_code: "UNM-PK-4821", booking_type: "experience", item_title: "Kalam & Mahodand Lake Jeep Safari", customer_name: "Ayesha Khan", start_date: "2027-06-12", guests: 4, days: 2, total_pkr: 99996, commission_pkr: 10000, status: "pending", created_at: daysAgo(0.2) },
  { id: "bk-2", booking_code: "UNM-PK-4790", booking_type: "guide", item_title: "Swat valley guide", customer_name: "Bilal Ahmed", start_date: "2027-05-28", guests: 2, days: 3, total_pkr: 19500, commission_pkr: 1950, status: "confirmed", created_at: daysAgo(2) },
  { id: "bk-3", booking_code: "UNM-PK-4712", booking_type: "experience", item_title: "Nathia Gali Pipeline Track Hike", customer_name: "Sana Malik", start_date: "2027-04-03", guests: 3, days: 1, total_pkr: 13500, commission_pkr: 1350, status: "completed", created_at: daysAgo(9) },
  { id: "bk-4", booking_code: "UNM-PK-4688", booking_type: "guide", item_title: "Galiyat trail guide", customer_name: "Hamza Raza", start_date: "2027-03-20", guests: 5, days: 2, total_pkr: 16000, commission_pkr: 1600, status: "cancelled", created_at: daysAgo(14) },
];

export function getMockBookings(): Booking[] {
  return [...currentBookings];
}

export function patchMockBooking(id: string, status: Booking["status"]) {
  currentBookings = currentBookings.map((b) => (b.id === id ? { ...b, status } : b));
}

export function getMockCandidates(): Candidate[] {
  return [...currentCandidates];
}

export function approveMockCandidate(id: string, data?: Partial<PlaceSummary>) {
  const found = currentCandidates.find((c) => c.id === id);
  if (found) {
    currentCandidates = currentCandidates.filter((c) => c.id !== id);
    currentPlaces.unshift({
      id: `p-${Date.now()}`,
      name: data?.name || found.name,
      category: data?.category || "viewpoint",
      lat: found.lat || 34.7952,
      lng: found.lng || 72.5841,
      is_hidden: true,
      credibility: found.credibility || 0.9,
      safety_tier: data?.safety_tier || "B",
      thumbnail: null,
    });
    currentAuditLogs.unshift({
      id: `audit-${Date.now()}`,
      actor_id: "user-1",
      action: "approve_candidate",
      entity: "candidate",
      entity_id: id,
      diff: { name: found.name, action: "approved" },
      created_at: new Date().toISOString(),
    });
  }
}

export function rejectMockCandidate(id: string, reason?: string) {
  const found = currentCandidates.find((c) => c.id === id);
  if (found) {
    currentCandidates = currentCandidates.filter((c) => c.id !== id);
    currentAuditLogs.unshift({
      id: `audit-${Date.now()}`,
      actor_id: "user-1",
      action: "reject_candidate",
      entity: "candidate",
      entity_id: id,
      diff: { name: found.name, reason: reason || "Rejected by admin" },
      created_at: new Date().toISOString(),
    });
  }
}

export function getMockPlaces(q?: string): Page<PlaceSummary> {
  const term = (q || "").toLowerCase().trim();
  const filtered = term
    ? currentPlaces.filter((p) => p.name.toLowerCase().includes(term) || p.category.toLowerCase().includes(term))
    : currentPlaces;
  return { items: filtered, next_cursor: null };
}

export function getMockHazards(): Hazard[] {
  return [...currentHazards];
}

export function addMockHazard(hazard: Partial<Hazard>) {
  const newHaz: Hazard = {
    id: `haz-${Date.now()}`,
    type: hazard.type || "snow",
    severity: hazard.severity || "warning",
    title: hazard.title || "Road Alert",
    description: hazard.description || null,
    geometry: hazard.geometry || { type: "Point", coordinates: [73.2842, 33.7845] },
    valid_from: new Date().toISOString(),
    valid_to: hazard.valid_to || new Date(Date.now() + 86400000).toISOString(),
    source: hazard.source || "admin",
  };
  currentHazards.unshift(newHaz);
  currentAuditLogs.unshift({
    id: `audit-${Date.now()}`,
    actor_id: "user-1",
    action: "create_hazard",
    entity: "hazard",
    entity_id: newHaz.id,
    diff: { title: newHaz.title, severity: newHaz.severity },
    created_at: new Date().toISOString(),
  });
}

export function expireMockHazard(id: string) {
  currentHazards = currentHazards.filter((h) => h.id !== id);
  currentAuditLogs.unshift({
    id: `audit-${Date.now()}`,
    actor_id: "user-1",
    action: "expire_hazard",
    entity: "hazard",
    entity_id: id,
    diff: { action: "expired" },
    created_at: new Date().toISOString(),
  });
}

export function getMockUsers(q?: string): AdminUser[] {
  const term = (q || "").toLowerCase().trim();
  return term
    ? currentUsers.filter((u) => u.full_name.toLowerCase().includes(term) || u.email.toLowerCase().includes(term))
    : currentUsers;
}

export function patchMockUser(id: string, data: Partial<AdminUser>) {
  currentUsers = currentUsers.map((u) => (u.id === id ? { ...u, ...data } : u));
}

export function getMockAuditLogs(): AuditLog[] {
  return [...currentAuditLogs];
}
