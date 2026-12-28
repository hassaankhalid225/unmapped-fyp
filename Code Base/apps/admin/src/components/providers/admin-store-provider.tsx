"use client";

import * as React from "react";
import {
  DEMO_ADMIN_ACCOUNTS,
  DEMO_AUDIT_LOGS,
  DEMO_GROUPS,
  DEMO_HAZARDS,
  DEMO_ITINERARIES,
  DEMO_JOURNEYS,
  DEMO_ML_MODELS,
  DEMO_ML_RUNS,
  DEMO_NOTIFICATIONS,
  DEMO_PAYMENTS,
  DEMO_REPORTS,
  DEMO_ROUTES,
  DEMO_SERVICES,
  DEMO_SETTINGS,
  DEMO_TOURIST_SPOTS,
  DEMO_USERS,
  DEMO_VERIFICATION_CANDIDATES,
} from "@/data/demo-data";
import { hasPermission } from "@/lib/constants";
import { haversineMeters } from "@/lib/utils";
import type {
  AdminAccount,
  AdminRole,
  AdminSession,
  AuditActionType,
  AuditLogEntry,
  HazardRecord,
  HazardStatus,
  ItineraryRecord,
  JourneyRecord,
  MLModelStatus,
  MLPipelineRun,
  NotificationItem,
  PaymentTransaction,
  PlatformSettings,
  PlatformUser,
  RefundStatus,
  ReportItem,
  ReportStatus,
  RouteRecord,
  SafetyTier,
  ServicePlace,
  TouristSpot,
  TravelGroup,
  VerificationCandidate,
  VerificationChecklist,
  VerificationStatus,
} from "@/types";

const STORAGE_KEY = "unmapped_admin_demo_store_v1";

interface PersistedState {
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
}

function getInitialState(): PersistedState {
  return {
    spots: DEMO_TOURIST_SPOTS,
    candidates: DEMO_VERIFICATION_CANDIDATES,
    routes: DEMO_ROUTES,
    itineraries: DEMO_ITINERARIES,
    services: DEMO_SERVICES,
    hazards: DEMO_HAZARDS,
    users: DEMO_USERS,
    groups: DEMO_GROUPS,
    journeys: DEMO_JOURNEYS,
    reports: DEMO_REPORTS,
    payments: DEMO_PAYMENTS,
    auditLogs: DEMO_AUDIT_LOGS,
    adminAccounts: DEMO_ADMIN_ACCOUNTS,
    settings: DEMO_SETTINGS,
    notifications: DEMO_NOTIFICATIONS,
  };
}

interface AdminStoreContextValue extends PersistedState {
  session: AdminSession;
  mlModels: MLModelStatus[];
  mlRuns: MLPipelineRun[];
  isHydrated: boolean;
  can: (permission: string) => boolean;

  // Tourist Spots & Destinations
  createSpot: (spot: Omit<TouristSpot, "id" | "createdAt" | "updatedAt" | "isDemoData">) => TouristSpot;
  updateSpot: (id: string, patch: Partial<TouristSpot>) => void;
  deleteSpot: (id: string) => void;
  changeSpotStatus: (id: string, status: VerificationStatus) => void;

  // Verification Queue
  updateCandidateChecklist: (id: string, checklist: VerificationChecklist) => void;
  assignCandidateModerator: (id: string, moderatorId: string, moderatorName: string) => void;
  approveCandidate: (id: string) => { ok: boolean; error?: string };
  rejectCandidate: (id: string, reason: string) => { ok: boolean; error?: string };
  requestCandidateEvidence: (id: string, note: string) => void;
  mergeCandidateDuplicate: (id: string, targetSpotId: string) => void;

  // Routes & Itineraries
  updateRouteRestrictions: (id: string, restrictions: string[], status: RouteRecord["status"]) => void;
  addItineraryCorrection: (id: string, note: string, status: ItineraryRecord["status"]) => void;

  // Services
  createService: (service: Omit<ServicePlace, "id" | "createdAt" | "isDemoData">) => ServicePlace;
  updateService: (id: string, patch: Partial<ServicePlace>) => void;
  deleteService: (id: string) => void;
  toggleServiceVerification: (id: string) => void;

  // Hazards
  publishHazard: (
    input: Omit<
      HazardRecord,
      "id" | "reportedAt" | "status" | "publishedByAdmin" | "affectedRoutesList" | "impactedPlannedStops" | "isDemoData"
    >
  ) => HazardRecord;
  updateHazard: (id: string, patch: Partial<HazardRecord>) => void;
  setHazardStatus: (id: string, status: HazardStatus) => void;

  // Users & Journeys
  toggleUserStatus: (id: string) => void;
  logAuthorizedJourneyAccess: (journeyId: string, reason: string) => void;

  // Reports & Payments
  moderateReport: (id: string, status: ReportStatus, note?: string) => void;
  updateRefundStatus: (id: string, refundStatus: RefundStatus) => void;

  // Admin & Settings
  createAdminAccount: (input: { name: string; email: string; role: AdminRole }) => void;
  updateAdminAccount: (id: string, patch: Partial<AdminAccount>) => void;
  updateSettings: (next: PlatformSettings) => void;

  // Notifications & Reset
  markAllNotificationsRead: () => void;
  markNotificationRead: (id: string) => void;
  resetDemoStore: () => void;
}

const AdminStoreContext = React.createContext<AdminStoreContextValue | undefined>(undefined);

export function AdminStoreProvider({
  session,
  children,
}: {
  session: AdminSession;
  children: React.ReactNode;
}) {
  const [state, setState] = React.useState<PersistedState>(getInitialState);
  const [isHydrated, setIsHydrated] = React.useState(false);

  React.useEffect(() => {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw) as Partial<PersistedState>;
        setState((prev) => ({
          ...prev,
          ...parsed,
          settings: { ...prev.settings, ...(parsed.settings ?? {}) },
        }));
      }
    } catch {
      // ignore corrupted local cache
    } finally {
      setIsHydrated(true);
    }
  }, []);

  React.useEffect(() => {
    if (!isHydrated) return;
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch {
      // ignore quota errors
    }
  }, [state, isHydrated]);

  const can = React.useCallback(
    (permission: string) => hasPermission(session.role, permission),
    [session.role]
  );

  const makeAuditEntry = React.useCallback(
    (
      actionType: AuditActionType,
      affectedRecord: string,
      summary: string,
      previousValues?: Record<string, unknown>,
      newValues?: Record<string, unknown>
    ): AuditLogEntry => ({
      id: `aud-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      timestamp: new Date().toISOString(),
      adminId: session.id,
      adminEmail: session.email,
      adminRole: session.role,
      actionType,
      affectedRecord,
      ipAddress: "127.0.0.1 (Local Demo)",
      previousValues,
      newValues,
      summary,
      immutable: true,
    }),
    [session]
  );

  const createSpot = React.useCallback(
    (spotInput: Omit<TouristSpot, "id" | "createdAt" | "updatedAt" | "isDemoData">): TouristSpot => {
      const now = new Date().toISOString();
      const created: TouristSpot = {
        ...spotInput,
        id: `spot-${Date.now()}`,
        isDemoData: true,
        createdAt: now,
        updatedAt: now,
      };
      setState((prev) => ({
        ...prev,
        spots: [created, ...prev.spots],
        auditLogs: [
          makeAuditEntry(
            "SPOT_CREATED",
            `${created.id} · ${created.name}`,
            `Added tourist spot "${created.name}" (${created.region}).`,
            undefined,
            { category: created.category, safetyTier: created.safetyTier, status: created.verificationStatus }
          ),
          ...prev.auditLogs,
        ],
      }));
      return created;
    },
    [makeAuditEntry]
  );

  const updateSpot = React.useCallback(
    (id: string, patch: Partial<TouristSpot>) => {
      setState((prev) => {
        const existing = prev.spots.find((s) => s.id === id);
        if (!existing) return prev;
        const updated: TouristSpot = {
          ...existing,
          ...patch,
          updatedAt: new Date().toISOString(),
        };
        return {
          ...prev,
          spots: prev.spots.map((s) => (s.id === id ? updated : s)),
          auditLogs: [
            makeAuditEntry(
              "DESTINATION_EDITED",
              `${id} · ${updated.name}`,
              `Updated destination details for "${updated.name}".`,
              {
                safetyTier: existing.safetyTier,
                verificationStatus: existing.verificationStatus,
                latitude: existing.latitude,
                longitude: existing.longitude,
              },
              {
                safetyTier: updated.safetyTier,
                verificationStatus: updated.verificationStatus,
                latitude: updated.latitude,
                longitude: updated.longitude,
              }
            ),
            ...prev.auditLogs,
          ],
        };
      });
    },
    [makeAuditEntry]
  );

  const deleteSpot = React.useCallback(
    (id: string) => {
      setState((prev) => {
        const target = prev.spots.find((s) => s.id === id);
        if (!target) return prev;
        return {
          ...prev,
          spots: prev.spots.filter((s) => s.id !== id),
          auditLogs: [
            makeAuditEntry(
              "SPOT_DELETED",
              `${id} · ${target.name}`,
              `Deleted tourist spot "${target.name}".`,
              { name: target.name, region: target.region }
            ),
            ...prev.auditLogs,
          ],
        };
      });
    },
    [makeAuditEntry]
  );

  const changeSpotStatus = React.useCallback(
    (id: string, status: VerificationStatus) => {
      setState((prev) => {
        const target = prev.spots.find((s) => s.id === id);
        if (!target) return prev;
        return {
          ...prev,
          spots: prev.spots.map((s) =>
            s.id === id ? { ...s, verificationStatus: status, updatedAt: new Date().toISOString() } : s
          ),
          auditLogs: [
            makeAuditEntry(
              status === "Verified" ? "SPOT_APPROVED" : "DESTINATION_EDITED",
              `${id} · ${target.name}`,
              `Changed verification status of "${target.name}" from ${target.verificationStatus} to ${status}.`,
              { verificationStatus: target.verificationStatus },
              { verificationStatus: status }
            ),
            ...prev.auditLogs,
          ],
        };
      });
    },
    [makeAuditEntry]
  );

  const updateCandidateChecklist = React.useCallback(
    (id: string, checklist: VerificationChecklist) => {
      setState((prev) => ({
        ...prev,
        candidates: prev.candidates.map((c) =>
          c.id === id
            ? {
                ...c,
                status: c.status === "New Candidate" ? "Under Review" : c.status,
                checklist,
              }
            : c
        ),
      }));
    },
    []
  );

  const assignCandidateModerator = React.useCallback(
    (id: string, moderatorId: string, moderatorName: string) => {
      setState((prev) => ({
        ...prev,
        candidates: prev.candidates.map((c) =>
          c.id === id
            ? {
                ...c,
                assignedModeratorId: moderatorId,
                assignedModeratorName: moderatorName,
                status: c.status === "New Candidate" ? "Under Review" : c.status,
                reviewHistory: [
                  ...c.reviewHistory,
                  {
                    id: `rh-${Date.now()}`,
                    timestamp: new Date().toISOString(),
                    actorName: session.name,
                    actorRole: session.role,
                    action: "Assigned Moderator",
                    note: `Assigned to ${moderatorName}.`,
                  },
                ],
              }
            : c
        ),
      }));
    },
    [session.name, session.role]
  );

  const approveCandidate = React.useCallback(
    (id: string): { ok: boolean; error?: string } => {
      const candidate = state.candidates.find((c) => c.id === id);
      if (!candidate) return { ok: false, error: "Candidate not found." };

      const cl = candidate.checklist;
      if (
        !cl.dualSourceConfirmed ||
        !cl.satellitePinpointed ||
        !cl.safetyTierAssigned ||
        !cl.seasonalAccessibilityVerified ||
        !cl.landRightsAndSafetyConfirmed
      ) {
        return {
          ok: false,
          error:
            "All 5 verification checklist points (including Safety Tier assignment) must be confirmed before approval.",
        };
      }

      const now = new Date().toISOString();
      const newSpot: TouristSpot = {
        id: `spot-ver-${Date.now()}`,
        name: candidate.locationName,
        description: candidate.aiGeneratedDescription,
        region: candidate.region,
        city: candidate.city,
        latitude: candidate.latitude,
        longitude: candidate.longitude,
        category: candidate.category,
        images: [
          "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=900&q=80",
        ],
        averageRating: 4.5,
        reviewCount: 0,
        popularityScore: Math.round(candidate.aiConfidenceScore * 100),
        estimatedVisitMinutes: 180,
        recommendedStayDays: 1,
        accessibilityType: cl.safetyTierAssigned === "C" ? "Hiking / On Foot" : "Jeep",
        accessibilityNotes: cl.seasonalRestrictionNote || "Verified during candidate moderation.",
        openingHours: "Daylight Hours",
        entryFeePkr: 0,
        bestVisitingSeason: "May – October",
        seasonalRestrictions: cl.seasonalRestrictionNote || "Seasonal check completed.",
        safetyTier: cl.safetyTierAssigned as SafetyTier,
        verificationStatus: "Verified",
        discoverySource: candidate.discoverySource,
        nearbyAttractions: candidate.nearbyKnownDestinations.map((n) => n.name),
        nearbyRestaurants: [],
        nearbyFacilities: [],
        safetyNotes: cl.safetyTierReason || cl.landRightsNote,
        isDemoData: true,
        createdAt: now,
        updatedAt: now,
      };

      setState((prev) => ({
        ...prev,
        spots: [newSpot, ...prev.spots],
        candidates: prev.candidates.map((c) =>
          c.id === id
            ? {
                ...c,
                status: "Approved",
                reviewHistory: [
                  ...c.reviewHistory,
                  {
                    id: `rh-${Date.now()}`,
                    timestamp: now,
                    actorName: session.name,
                    actorRole: session.role,
                    action: "Approved & Published",
                    note: `Promoted to public Tourist Spot (${newSpot.id}) with Safety Tier ${newSpot.safetyTier}.`,
                  },
                ],
              }
            : c
        ),
        auditLogs: [
          makeAuditEntry(
            "SPOT_APPROVED",
            `${id} · ${candidate.locationName}`,
            `Approved candidate "${candidate.locationName}" and published as Tier ${newSpot.safetyTier} spot.`,
            { status: candidate.status },
            { status: "Approved", publishedSpotId: newSpot.id, safetyTier: newSpot.safetyTier }
          ),
          ...prev.auditLogs,
        ],
      }));

      return { ok: true };
    },
    [state.candidates, session.name, session.role, makeAuditEntry]
  );

  const rejectCandidate = React.useCallback(
    (id: string, reason: string): { ok: boolean; error?: string } => {
      if (!reason.trim() || reason.trim().length < 8) {
        return { ok: false, error: "A clear rejection reason (at least 8 characters) is required." };
      }
      const candidate = state.candidates.find((c) => c.id === id);
      if (!candidate) return { ok: false, error: "Candidate not found." };
      const now = new Date().toISOString();

      setState((prev) => ({
        ...prev,
        candidates: prev.candidates.map((c) =>
          c.id === id
            ? {
                ...c,
                status: "Rejected",
                rejectionReason: reason.trim(),
                reviewHistory: [
                  ...c.reviewHistory,
                  {
                    id: `rh-${Date.now()}`,
                    timestamp: now,
                    actorName: session.name,
                    actorRole: session.role,
                    action: "Rejected",
                    note: reason.trim(),
                  },
                ],
              }
            : c
        ),
        auditLogs: [
          makeAuditEntry(
            "SPOT_REJECTED",
            `${id} · ${candidate.locationName}`,
            `Rejected candidate "${candidate.locationName}": ${reason.trim()}`,
            { status: candidate.status },
            { status: "Rejected", rejectionReason: reason.trim() }
          ),
          ...prev.auditLogs,
        ],
      }));
      return { ok: true };
    },
    [state.candidates, session.name, session.role, makeAuditEntry]
  );

  const requestCandidateEvidence = React.useCallback(
    (id: string, note: string) => {
      const candidate = state.candidates.find((c) => c.id === id);
      if (!candidate) return;
      const now = new Date().toISOString();
      setState((prev) => ({
        ...prev,
        candidates: prev.candidates.map((c) =>
          c.id === id
            ? {
                ...c,
                status: "Needs More Evidence",
                reviewHistory: [
                  ...c.reviewHistory,
                  {
                    id: `rh-${Date.now()}`,
                    timestamp: now,
                    actorName: session.name,
                    actorRole: session.role,
                    action: "Requested More Evidence",
                    note: note || "Additional independent source or satellite pinpoint required.",
                  },
                ],
              }
            : c
        ),
        auditLogs: [
          makeAuditEntry(
            "CANDIDATE_EVIDENCE_REQUESTED",
            `${id} · ${candidate.locationName}`,
            `Requested additional verification evidence for "${candidate.locationName}".`,
            { status: candidate.status },
            { status: "Needs More Evidence", note }
          ),
          ...prev.auditLogs,
        ],
      }));
    },
    [state.candidates, session.name, session.role, makeAuditEntry]
  );

  const mergeCandidateDuplicate = React.useCallback(
    (id: string, targetSpotId: string) => {
      const candidate = state.candidates.find((c) => c.id === id);
      const targetSpot = state.spots.find((s) => s.id === targetSpotId);
      if (!candidate || !targetSpot) return;
      const now = new Date().toISOString();
      setState((prev) => ({
        ...prev,
        candidates: prev.candidates.map((c) =>
          c.id === id
            ? {
                ...c,
                status: "Merged / Duplicate",
                mergedIntoSpotId: targetSpot.id,
                reviewHistory: [
                  ...c.reviewHistory,
                  {
                    id: `rh-${Date.now()}`,
                    timestamp: now,
                    actorName: session.name,
                    actorRole: session.role,
                    action: "Merged Duplicate",
                    note: `Merged into existing verified spot "${targetSpot.name}" (${targetSpot.id}).`,
                  },
                ],
              }
            : c
        ),
        auditLogs: [
          makeAuditEntry(
            "CANDIDATE_MERGED",
            `${id} · ${candidate.locationName}`,
            `Merged duplicate candidate "${candidate.locationName}" into "${targetSpot.name}".`,
            { status: candidate.status },
            { status: "Merged / Duplicate", mergedIntoSpotId: targetSpot.id }
          ),
          ...prev.auditLogs,
        ],
      }));
    },
    [state.candidates, state.spots, session.name, session.role, makeAuditEntry]
  );

  const updateRouteRestrictions = React.useCallback(
    (id: string, restrictions: string[], status: RouteRecord["status"]) => {
      setState((prev) => ({
        ...prev,
        routes: prev.routes.map((r) => (r.id === id ? { ...r, restrictions, status } : r)),
        auditLogs: [
          makeAuditEntry(
            "DESTINATION_EDITED",
            `route:${id}`,
            `Updated route restrictions & status (${status}).`,
            undefined,
            { status, restrictionsCount: restrictions.length }
          ),
          ...prev.auditLogs,
        ],
      }));
    },
    [makeAuditEntry]
  );

  const addItineraryCorrection = React.useCallback(
    (id: string, note: string, status: ItineraryRecord["status"]) => {
      setState((prev) => ({
        ...prev,
        itineraries: prev.itineraries.map((it) =>
          it.id === id ? { ...it, adminCorrectionNote: note, status } : it
        ),
        auditLogs: [
          makeAuditEntry(
            "DESTINATION_EDITED",
            `itinerary:${id}`,
            `Recorded admin data correction on optimizer itinerary (${status}).`,
            undefined,
            { status, note }
          ),
          ...prev.auditLogs,
        ],
      }));
    },
    [makeAuditEntry]
  );

  const createService = React.useCallback(
    (input: Omit<ServicePlace, "id" | "createdAt" | "isDemoData">): ServicePlace => {
      const created: ServicePlace = {
        ...input,
        id: `srv-${Date.now()}`,
        isDemoData: true,
        createdAt: new Date().toISOString(),
      };
      setState((prev) => ({
        ...prev,
        services: [created, ...prev.services],
        auditLogs: [
          makeAuditEntry(
            "SPOT_CREATED",
            `${created.id} · ${created.name}`,
            `Added ${created.category} service "${created.name}".`
          ),
          ...prev.auditLogs,
        ],
      }));
      return created;
    },
    [makeAuditEntry]
  );

  const updateService = React.useCallback(
    (id: string, patch: Partial<ServicePlace>) => {
      setState((prev) => ({
        ...prev,
        services: prev.services.map((s) => (s.id === id ? { ...s, ...patch } : s)),
        auditLogs: [
          makeAuditEntry("DESTINATION_EDITED", `service:${id}`, `Updated service record ${id}.`),
          ...prev.auditLogs,
        ],
      }));
    },
    [makeAuditEntry]
  );

  const deleteService = React.useCallback(
    (id: string) => {
      setState((prev) => {
        const target = prev.services.find((s) => s.id === id);
        return {
          ...prev,
          services: prev.services.filter((s) => s.id !== id),
          auditLogs: [
            makeAuditEntry(
              "SPOT_DELETED",
              `${id} · ${target?.name ?? id}`,
              `Deleted service "${target?.name ?? id}".`
            ),
            ...prev.auditLogs,
          ],
        };
      });
    },
    [makeAuditEntry]
  );

  const toggleServiceVerification = React.useCallback(
    (id: string) => {
      setState((prev) => {
        const target = prev.services.find((s) => s.id === id);
        if (!target) return prev;
        const nextStatus =
          target.verificationStatus === "Verified" ? "Unverified" : "Verified";
        return {
          ...prev,
          services: prev.services.map((s) =>
            s.id === id ? { ...s, verificationStatus: nextStatus } : s
          ),
          auditLogs: [
            makeAuditEntry(
              "DESTINATION_EDITED",
              `${id} · ${target.name}`,
              `Marked service "${target.name}" as ${nextStatus}.`,
              { verificationStatus: target.verificationStatus },
              { verificationStatus: nextStatus }
            ),
            ...prev.auditLogs,
          ],
        };
      });
    },
    [makeAuditEntry]
  );

  const publishHazard = React.useCallback(
    (
      input: Omit<
        HazardRecord,
        | "id"
        | "reportedAt"
        | "status"
        | "publishedByAdmin"
        | "affectedRoutesList"
        | "impactedPlannedStops"
        | "isDemoData"
      >
    ): HazardRecord => {
      const now = new Date().toISOString();
      const radiusMeters = state.settings.spatialEvictionRadiusMeters || 300;

      // Compute spatial preview against nearby spots & active journeys (non-destructive demo preview)
      const impactedStops: HazardRecord["impactedPlannedStops"] = [];
      for (const spot of state.spots) {
        if (spot.latitude === 0 && spot.longitude === 0) continue;
        const dist = Math.round(
          haversineMeters(input.latitude, input.longitude, spot.latitude, spot.longitude)
        );
        if (dist <= Math.max(radiusMeters, 2500)) {
          const matchingJourney =
            state.journeys.find(
              (j) =>
                j.status === "Active" &&
                (j.destination.includes(spot.city) || j.nextPlannedStop.includes(spot.city))
            ) || state.journeys[0];
          impactedStops.push({
            stopId: spot.id,
            stopName: spot.name,
            journeyId: matchingJourney?.id ?? "jrn-01",
            journeyTitle: matchingJourney?.title ?? "Active Corridor Journey",
            distanceMeters: dist,
            replanningStatus:
              dist <= radiusMeters ? "Flagged for Eviction" : "Pending Backend Spatial Rule",
          });
        }
      }

      const matchingRoutes = state.routes
        .filter(
          (r) =>
            r.name === input.affectedRoute ||
            r.waypoints.some(
              ([lat, lng]) =>
                haversineMeters(input.latitude, input.longitude, lat, lng) < 30000
            )
        )
        .map((r) => r.name);

      const created: HazardRecord = {
        ...input,
        id: `haz-${Date.now()}`,
        reportedAt: now,
        status: "Active",
        publishedByAdmin: session.name,
        affectedRoutesList:
          matchingRoutes.length > 0 ? matchingRoutes : [input.affectedRoute],
        impactedPlannedStops: impactedStops,
        isDemoData: true,
      };

      setState((prev) => ({
        ...prev,
        hazards: [created, ...prev.hazards],
        routes: prev.routes.map((r) =>
          created.affectedRoutesList.includes(r.name)
            ? {
                ...r,
                status: "Hazard Impacted",
                activeHazardIds: [...r.activeHazardIds, created.id],
              }
            : r
        ),
        auditLogs: [
          makeAuditEntry(
            "HAZARD_PUBLISHED",
            `${created.id} · ${created.title}`,
            `Published ${created.severity} ${created.type} alert at ${created.affectedLocation}.`,
            undefined,
            {
              severity: created.severity,
              affectedRoute: created.affectedRoute,
              impactedStops: impactedStops.length,
            }
          ),
          ...prev.auditLogs,
        ],
      }));

      return created;
    },
    [state.settings.spatialEvictionRadiusMeters, state.spots, state.journeys, state.routes, session.name, makeAuditEntry]
  );

  const updateHazard = React.useCallback(
    (id: string, patch: Partial<HazardRecord>) => {
      setState((prev) => ({
        ...prev,
        hazards: prev.hazards.map((h) => (h.id === id ? { ...h, ...patch } : h)),
        auditLogs: [
          makeAuditEntry("HAZARD_UPDATED", `hazard:${id}`, `Edited hazard details (${id}).`),
          ...prev.auditLogs,
        ],
      }));
    },
    [makeAuditEntry]
  );

  const setHazardStatus = React.useCallback(
    (id: string, status: HazardStatus) => {
      setState((prev) => {
        const target = prev.hazards.find((h) => h.id === id);
        if (!target) return prev;
        return {
          ...prev,
          hazards: prev.hazards.map((h) => (h.id === id ? { ...h, status } : h)),
          auditLogs: [
            makeAuditEntry(
              status === "Resolved" ? "HAZARD_RESOLVED" : "HAZARD_UPDATED",
              `${id} · ${target.title}`,
              `Changed hazard "${target.title}" status from ${target.status} to ${status}.`,
              { status: target.status },
              { status }
            ),
            ...prev.auditLogs,
          ],
        };
      });
    },
    [makeAuditEntry]
  );

  const toggleUserStatus = React.useCallback(
    (id: string) => {
      setState((prev) => {
        const target = prev.users.find((u) => u.id === id);
        if (!target) return prev;
        const nextStatus = target.status === "Suspended" ? "Active" : "Suspended";
        return {
          ...prev,
          users: prev.users.map((u) => (u.id === id ? { ...u, status: nextStatus } : u)),
          auditLogs: [
            makeAuditEntry(
              nextStatus === "Suspended" ? "USER_SUSPENDED" : "USER_REACTIVATED",
              `${id} · ${target.name} (${target.email})`,
              `${nextStatus === "Suspended" ? "Suspended" : "Reactivated"} user account ${target.email}.`,
              { status: target.status },
              { status: nextStatus }
            ),
            ...prev.auditLogs,
          ],
        };
      });
    },
    [makeAuditEntry]
  );

  const logAuthorizedJourneyAccess = React.useCallback(
    (journeyId: string, reason: string) => {
      setState((prev) => {
        const journey = prev.journeys.find((j) => j.id === journeyId);
        return {
          ...prev,
          auditLogs: [
            makeAuditEntry(
              "JOURNEY_LOCATION_ACCESSED",
              `${journeyId} · ${journey?.title ?? journeyId}`,
              `Accessed authorized last-known coordinates for safety/support: ${reason}`,
              undefined,
              { owner: journey?.ownerName, consent: journey?.userConsentForLiveLocation }
            ),
            ...prev.auditLogs,
          ],
        };
      });
    },
    [makeAuditEntry]
  );

  const moderateReport = React.useCallback(
    (id: string, status: ReportStatus, note?: string) => {
      setState((prev) => {
        const target = prev.reports.find((r) => r.id === id);
        if (!target) return prev;
        return {
          ...prev,
          reports: prev.reports.map((r) =>
            r.id === id ? { ...r, status, moderationNote: note ?? r.moderationNote } : r
          ),
          auditLogs: [
            makeAuditEntry(
              "REPORT_MODERATED",
              `${id} · ${target.targetName}`,
              `Updated report (${target.type}) status from ${target.status} to ${status}.`,
              { status: target.status },
              { status, moderationNote: note }
            ),
            ...prev.auditLogs,
          ],
        };
      });
    },
    [makeAuditEntry]
  );

  const updateRefundStatus = React.useCallback(
    (id: string, refundStatus: RefundStatus) => {
      setState((prev) => {
        const target = prev.payments.find((p) => p.id === id);
        if (!target) return prev;
        const nextTxnStatus =
          refundStatus === "Approved" ? "Refunded" : target.status;
        return {
          ...prev,
          payments: prev.payments.map((p) =>
            p.id === id ? { ...p, refundStatus, status: nextTxnStatus } : p
          ),
          auditLogs: [
            makeAuditEntry(
              "SETTINGS_UPDATED",
              `${target.transactionRef} · ${target.userName}`,
              `Updated refund status to ${refundStatus} for ${target.transactionRef}.`,
              { refundStatus: target.refundStatus, status: target.status },
              { refundStatus, status: nextTxnStatus }
            ),
            ...prev.auditLogs,
          ],
        };
      });
    },
    [makeAuditEntry]
  );

  const createAdminAccount = React.useCallback(
    (input: { name: string; email: string; role: AdminRole }) => {
      const created: AdminAccount = {
        id: `adm-${Date.now()}`,
        name: input.name,
        email: input.email.toLowerCase(),
        role: input.role,
        status: "ACTIVE",
        lastLoginAt: "Never",
        createdAt: new Date().toISOString(),
        permissions:
          input.role === "SUPER_ADMIN"
            ? ["All System & Security Permissions"]
            : input.role === "ADMIN"
              ? ["Spots, Hazards, Routes, Users, Audit Logs"]
              : ["Verification Queue, Data Quality, Reports"],
      };
      setState((prev) => ({
        ...prev,
        adminAccounts: [created, ...prev.adminAccounts],
        auditLogs: [
          makeAuditEntry(
            "ADMIN_CREATED",
            `${created.id} · ${created.email}`,
            `Provisioned ${created.role} account for ${created.name} (${created.email}).`,
            undefined,
            { role: created.role, status: created.status }
          ),
          ...prev.auditLogs,
        ],
      }));
    },
    [makeAuditEntry]
  );

  const updateAdminAccount = React.useCallback(
    (id: string, patch: Partial<AdminAccount>) => {
      setState((prev) => {
        const target = prev.adminAccounts.find((a) => a.id === id);
        if (!target) return prev;
        return {
          ...prev,
          adminAccounts: prev.adminAccounts.map((a) =>
            a.id === id ? { ...a, ...patch } : a
          ),
          auditLogs: [
            makeAuditEntry(
              "ADMIN_ROLE_CHANGED",
              `${id} · ${target.email}`,
              `Updated administrator account ${target.email}.`,
              { role: target.role, status: target.status },
              { role: patch.role ?? target.role, status: patch.status ?? target.status }
            ),
            ...prev.auditLogs,
          ],
        };
      });
    },
    [makeAuditEntry]
  );

  const updateSettings = React.useCallback(
    (next: PlatformSettings) => {
      setState((prev) => ({
        ...prev,
        settings: next,
        auditLogs: [
          makeAuditEntry(
            "SETTINGS_UPDATED",
            "platform-settings",
            "Updated UNMAPPED platform configuration & safety thresholds.",
            { spatialEvictionRadiusMeters: prev.settings.spatialEvictionRadiusMeters },
            { spatialEvictionRadiusMeters: next.spatialEvictionRadiusMeters }
          ),
          ...prev.auditLogs,
        ],
      }));
    },
    [makeAuditEntry]
  );

  const markAllNotificationsRead = React.useCallback(() => {
    setState((prev) => ({
      ...prev,
      notifications: prev.notifications.map((n) => ({ ...n, read: true })),
    }));
  }, []);

  const markNotificationRead = React.useCallback((id: string) => {
    setState((prev) => ({
      ...prev,
      notifications: prev.notifications.map((n) =>
        n.id === id ? { ...n, read: true } : n
      ),
    }));
  }, []);

  const resetDemoStore = React.useCallback(() => {
    const fresh = getInitialState();
    setState(fresh);
    try {
      window.localStorage.removeItem(STORAGE_KEY);
    } catch {
      // ignore
    }
  }, []);

  const value: AdminStoreContextValue = {
    ...state,
    session,
    mlModels: DEMO_ML_MODELS,
    mlRuns: DEMO_ML_RUNS,
    isHydrated,
    can,
    createSpot,
    updateSpot,
    deleteSpot,
    changeSpotStatus,
    updateCandidateChecklist,
    assignCandidateModerator,
    approveCandidate,
    rejectCandidate,
    requestCandidateEvidence,
    mergeCandidateDuplicate,
    updateRouteRestrictions,
    addItineraryCorrection,
    createService,
    updateService,
    deleteService,
    toggleServiceVerification,
    publishHazard,
    updateHazard,
    setHazardStatus,
    toggleUserStatus,
    logAuthorizedJourneyAccess,
    moderateReport,
    updateRefundStatus,
    createAdminAccount,
    updateAdminAccount,
    updateSettings,
    markAllNotificationsRead,
    markNotificationRead,
    resetDemoStore,
  };

  return (
    <AdminStoreContext.Provider value={value}>
      {children}
    </AdminStoreContext.Provider>
  );
}

export function useAdminStore() {
  const ctx = React.useContext(AdminStoreContext);
  if (!ctx) {
    throw new Error("useAdminStore must be used within AdminStoreProvider");
  }
  return ctx;
}
