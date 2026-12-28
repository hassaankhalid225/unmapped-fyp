export type AdminRole = "SUPER_ADMIN" | "ADMIN" | "MODERATOR";

export interface AdminSession {
  id: string;
  name: string;
  email: string;
  role: AdminRole;
  avatarUrl?: string;
  issuedAt: number;
  expiresAt: number;
}

export interface AdminAccount {
  id: string;
  name: string;
  email: string;
  role: AdminRole;
  status: "ACTIVE" | "INACTIVE";
  avatarUrl?: string;
  lastLoginAt: string;
  createdAt: string;
  permissions: string[];
}

export type SpotCategory =
  | "Mountains"
  | "Lakes"
  | "Waterfalls"
  | "Hiking Trails"
  | "Viewpoints"
  | "Valleys"
  | "Historical Places"
  | "Adventure Activities"
  | "Restaurants"
  | "Other";

export type SafetyTier = "A" | "B" | "C";

export type VerificationStatus =
  | "Verified"
  | "Pending"
  | "Under Review"
  | "Rejected"
  | "Archived";

export type AccessibilityType =
  | "Car"
  | "Jeep"
  | "Motorcycle"
  | "Hiking / On Foot"
  | "Restricted Access";

export type DiscoverySource =
  | "Manual Admin"
  | "TikTok Mining"
  | "Instagram Mining"
  | "YouTube Travel"
  | "Local Guide"
  | "Community Submission";

export interface TouristSpot {
  id: string;
  name: string;
  description: string;
  region: string;
  city: string;
  latitude: number;
  longitude: number;
  category: SpotCategory;
  images: string[];
  averageRating: number;
  reviewCount: number;
  popularityScore: number;
  estimatedVisitMinutes: number;
  recommendedStayDays: number;
  accessibilityType: AccessibilityType;
  accessibilityNotes: string;
  openingHours?: string;
  entryFeePkr: number;
  bestVisitingSeason: string;
  seasonalRestrictions: string;
  safetyTier: SafetyTier;
  verificationStatus: VerificationStatus;
  discoverySource: DiscoverySource;
  nearbyAttractions: string[];
  nearbyRestaurants: string[];
  nearbyFacilities: string[];
  safetyNotes: string;
  isDemoData: boolean;
  createdAt: string;
  updatedAt: string;
}

export type CandidateStatus =
  | "New Candidate"
  | "Under Review"
  | "Approved"
  | "Rejected"
  | "Needs More Evidence"
  | "Merged / Duplicate";

export interface SourceReference {
  id: string;
  platform: "TikTok" | "Instagram" | "YouTube" | "Local Guide" | "Web";
  url: string;
  authorHandle: string;
  snippet: string;
  capturedAt: string;
}

export interface VerificationChecklist {
  dualSourceConfirmed: boolean;
  dualSourceNote: string;
  satellitePinpointed: boolean;
  satelliteOffsetMeters?: number;
  safetyTierAssigned: SafetyTier | null;
  safetyTierReason: string;
  seasonalAccessibilityVerified: boolean;
  seasonalRestrictionNote: string;
  landRightsAndSafetyConfirmed: boolean;
  landRightsNote: string;
}

export interface CandidateReviewHistory {
  id: string;
  timestamp: string;
  actorName: string;
  actorRole: AdminRole;
  action: string;
  note: string;
}

export interface VerificationCandidate {
  id: string;
  locationName: string;
  region: string;
  city: string;
  category: SpotCategory;
  discoverySource: DiscoverySource;
  aiGeneratedDescription: string;
  sourceReferences: SourceReference[];
  latitude: number;
  longitude: number;
  aiConfidenceScore: number;
  submittedAt: string;
  status: CandidateStatus;
  assignedModeratorId?: string;
  assignedModeratorName?: string;
  nearbyKnownDestinations: {
    id: string;
    name: string;
    distanceKm: number;
  }[];
  duplicateSuggestions: {
    id: string;
    name: string;
    similarityScore: number;
    distanceMeters: number;
  }[];
  checklist: VerificationChecklist;
  rejectionReason?: string;
  mergedIntoSpotId?: string;
  reviewHistory: CandidateReviewHistory[];
  isDemoData: boolean;
}

export interface RouteRecord {
  id: string;
  name: string;
  startLocation: string;
  destination: string;
  distanceKm: number;
  estimatedTravelMinutes: number;
  mountainCorrectedMinutes: number;
  recommendedStops: string[];
  restaurantsCount: number;
  fuelStationsCount: number;
  seasonalAccess: string;
  restrictions: string[];
  status: "Open" | "Restricted" | "Hazard Impacted";
  activeHazardIds: string[];
  waypoints: [number, number][];
  isDemoData: boolean;
}

export interface ItineraryRecord {
  id: string;
  name: string;
  startLocation: string;
  finalDestination: string;
  daysCount: number;
  recommendedStops: string[];
  estimatedTotalTravelMinutes: number;
  status: "Optimizer Generated" | "Admin Reviewed" | "Flagged for Replan" | "Archived";
  optimizerVersion: string;
  createdAt: string;
  adminCorrectionNote?: string;
  isDemoData: boolean;
}

export type ServiceCategory =
  | "Restaurant"
  | "Hotel & Accommodation"
  | "Fuel Station"
  | "Rest Area"
  | "Hospital"
  | "Emergency Service"
  | "Vehicle Repair";

export interface ServicePlace {
  id: string;
  name: string;
  category: ServiceCategory;
  location: string;
  region: string;
  latitude: number;
  longitude: number;
  contactPhone?: string;
  rating: number;
  openingHours?: string;
  description: string;
  associatedDestinationOrRoute: string;
  verificationStatus: "Verified" | "Unverified";
  isDemoData: boolean;
  createdAt: string;
}

export type HazardType =
  | "Landslide"
  | "Heavy Snowfall"
  | "Flash Flood"
  | "Road Closure"
  | "Damaged Road"
  | "Dangerous Weather"
  | "Other";

export type HazardSeverity = "Low" | "Medium" | "High" | "Critical";

export type HazardStatus = "Active" | "Disabled" | "Resolved" | "Expired";

export interface ImpactedStop {
  stopId: string;
  stopName: string;
  journeyId: string;
  journeyTitle: string;
  distanceMeters: number;
  replanningStatus:
    | "Pending Backend Spatial Rule"
    | "Flagged for Eviction"
    | "Replan Dispatched"
    | "Cleared";
}

export interface HazardRecord {
  id: string;
  title: string;
  type: HazardType;
  description: string;
  affectedLocation: string;
  region: string;
  latitude: number;
  longitude: number;
  affectedRoute: string;
  severity: HazardSeverity;
  reportedAt: string;
  expiresAt: string;
  status: HazardStatus;
  reportingSource: string;
  publishedByAdmin: string;
  alertMessageForMobile: string;
  affectedRoutesList: string[];
  impactedPlannedStops: ImpactedStop[];
  isDemoData: boolean;
}

export interface PlatformUser {
  id: string;
  name: string;
  email: string;
  avatarUrl?: string;
  registeredAt: string;
  status: "Active" | "Suspended" | "Pending Review";
  totalJourneys: number;
  lastActiveAt: string;
  reportsCount: number;
  guardianAccessEnabled: boolean;
  isDemoData: boolean;
}

export interface TravelGroup {
  id: string;
  name: string;
  ownerId: string;
  ownerName: string;
  members: {
    id: string;
    name: string;
    role: "Owner" | "Member" | "Guardian";
  }[];
  associatedJourneyId: string;
  associatedJourneyName: string;
  createdAt: string;
  status: "Active" | "Completed" | "Archived";
  isDemoData: boolean;
}

export type JourneyStatus =
  | "Planned"
  | "Active"
  | "Paused"
  | "Completed"
  | "Cancelled";

export interface JourneyRecord {
  id: string;
  title: string;
  ownerId: string;
  ownerName: string;
  groupId?: string;
  groupName?: string;
  groupMemberCount: number;
  startLocation: string;
  destination: string;
  plannedDays: number;
  startedAt: string;
  status: JourneyStatus;
  lastLocationUpdateAt: string;
  nextPlannedStop: string;
  estimatedArrival?: string;
  userConsentForLiveLocation: boolean;
  guardianAuthorized: boolean;
  lastAuthorizedCoordinates?: {
    lat: number;
    lng: number;
  };
  isDemoData: boolean;
}

export type MLModelId =
  | "M1"
  | "M2"
  | "SPATIAL_RESOLVER"
  | "HDBSCAN"
  | "M3"
  | "M3B"
  | "M4"
  | "M5";

export interface MLModelStatus {
  id: MLModelId;
  code: string;
  name: string;
  purpose: string;
  version: string;
  status: "Demo / Not Connected" | "Healthy" | "Degraded";
  lastRunAt: string;
  avgLatencyMs: number;
  sampleAccuracyOrMetric: string;
  metricLabel: string;
  processedToday: number;
}

export interface MLPipelineRun {
  id: string;
  modelCode: string;
  startedAt: string;
  durationSeconds: number;
  itemsProcessed: number;
  status: "Completed (Demo)" | "Warning (Demo)" | "Failed (Demo)";
  errorMessage?: string;
}

export type ReportType =
  | "Incorrect Information"
  | "Inappropriate Content"
  | "Wrong Coordinates"
  | "Safety Complaint"
  | "Outdated Information"
  | "User Review";

export type ReportStatus =
  | "Open"
  | "Under Review"
  | "Resolved"
  | "Rejected"
  | "Flagged";

export interface ReportItem {
  id: string;
  type: ReportType;
  targetType: "Tourist Spot" | "Service" | "Review";
  targetId: string;
  targetName: string;
  reporterName: string;
  rating?: number;
  comment: string;
  status: ReportStatus;
  createdAt: string;
  moderationNote?: string;
  isDemoData: boolean;
}

export type TransactionStatus = "Successful" | "Pending" | "Failed" | "Refunded";
export type RefundStatus = "None" | "Requested" | "Approved" | "Declined";

export interface PaymentTransaction {
  id: string;
  transactionRef: string;
  userId: string;
  userName: string;
  userEmail: string;
  amountPkr: number;
  paymentDate: string;
  provider: "JazzCash" | "Easypaisa" | "Stripe (Intl)" | "PayFast";
  status: TransactionStatus;
  serviceType:
    | "UNMAPPED Pro Monthly"
    | "UNMAPPED Pro Annual"
    | "Offline Topo Pack"
    | "Group Safety Pass";
  refundStatus: RefundStatus;
  refundReason?: string;
  isDemoData: boolean;
}

export type AuditActionType =
  | "SPOT_APPROVED"
  | "SPOT_REJECTED"
  | "CANDIDATE_MERGED"
  | "CANDIDATE_EVIDENCE_REQUESTED"
  | "DESTINATION_EDITED"
  | "SPOT_CREATED"
  | "SPOT_DELETED"
  | "HAZARD_PUBLISHED"
  | "HAZARD_RESOLVED"
  | "HAZARD_UPDATED"
  | "USER_SUSPENDED"
  | "USER_REACTIVATED"
  | "JOURNEY_LOCATION_ACCESSED"
  | "REPORT_MODERATED"
  | "ADMIN_CREATED"
  | "ADMIN_ROLE_CHANGED"
  | "SETTINGS_UPDATED"
  | "AUTH_LOGIN"
  | "AUTH_LOGOUT";

export interface AuditLogEntry {
  id: string;
  timestamp: string;
  adminId: string;
  adminEmail: string;
  adminRole: AdminRole;
  actionType: AuditActionType;
  affectedRecord: string;
  ipAddress: string;
  previousValues?: Record<string, unknown>;
  newValues?: Record<string, unknown>;
  summary: string;
  immutable: true;
}

export interface SystemServiceStatus {
  id: string;
  name: string;
  technology: string;
  status: "Demo / Not Connected" | "Connected" | "Degraded";
  endpointConfigured: boolean;
  lastCheckedAt: string;
  note: string;
}

export interface NotificationItem {
  id: string;
  title: string;
  description: string;
  severity: "info" | "warning" | "critical";
  timestamp: string;
  read: boolean;
  href: string;
}

export interface PlatformSettings {
  platformName: string;
  tagline: string;
  spatialEvictionRadiusMeters: number;
  aiAutoVerifyThreshold: number;
  requireDualSourceVerification: boolean;
  enableGuardianLocationAccess: boolean;
  hazardAlertLeadHours: number;
  auditRetentionDays: number;
  notifyCriticalHazards: boolean;
  notifyHighConfidenceCandidates: boolean;
  notifyRefundRequests: boolean;
}
