"use client";

import * as React from "react";
import { Loader2, ServerCrash } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useToast } from "@/components/ui/toast";
import { api } from "@/lib/api";
import { hasPermission } from "@/lib/constants";
import { parseMonths } from "@/lib/months";
import {
  approvalToApi,
  hazardToApi,
  spotToApi,
  toPanelState,
  toSession,
  withImpact,
  type ApiModels,
  type ApiState,
  type PanelState,
} from "@/lib/panel-state";
import type {
  AdminAccount,
  AdminRole,
  AdminSession,
  HazardRecord,
  HazardStatus,
  ItineraryRecord,
  PlatformSettings,
  ReportStatus,
  RouteRecord,
  ServicePlace,
  TouristSpot,
  TransactionStatus,
  VerificationCandidate,
  VerificationChecklist,
  VerificationStatus,
} from "@/types";

const POLL_MS = 30_000;
const TYPING_PAUSE_MS = 600;
const READ_KEY = "unmapped_admin_read_notifications";

type NewSpot = Omit<TouristSpot, "id" | "createdAt" | "updatedAt" | "isDemoData">;
type NewService = Omit<ServicePlace, "id" | "createdAt" | "isDemoData">;
type NewHazard = Omit<
  HazardRecord,
  "id" | "reportedAt" | "status" | "publishedByAdmin" | "affectedRoutesList" | "impactedPlannedStops" | "isDemoData"
>;
type Result = { ok: boolean; error?: string };

interface AdminStoreContextValue extends PanelState {
  session: AdminSession;
  can: (permission: string) => boolean;
  signOut: () => Promise<void>;

  createSpot: (spot: NewSpot) => TouristSpot;
  updateSpot: (id: string, patch: Partial<TouristSpot>) => void;
  deleteSpot: (id: string) => void;
  changeSpotStatus: (id: string, status: VerificationStatus) => void;

  updateCandidateChecklist: (id: string, checklist: VerificationChecklist) => void;
  assignCandidateModerator: (id: string, moderatorId: string, moderatorName: string) => void;
  approveCandidate: (id: string) => Result;
  rejectCandidate: (id: string, reason: string) => Result;
  requestCandidateEvidence: (id: string, note: string) => void;
  mergeCandidateDuplicate: (id: string, targetSpotId: string) => void;

  updateRouteRestrictions: (id: string, restrictions: string[], status: RouteRecord["status"]) => void;
  addItineraryCorrection: (id: string, note: string, status: ItineraryRecord["status"]) => void;

  createService: (service: NewService) => ServicePlace;
  updateService: (id: string, patch: Partial<ServicePlace>) => void;
  deleteService: (id: string) => void;
  toggleServiceVerification: (id: string) => void;

  publishHazard: (input: NewHazard) => HazardRecord;
  setHazardStatus: (id: string, status: HazardStatus) => void;

  toggleUserStatus: (id: string) => void;
  moderateReport: (id: string, status: ReportStatus, note?: string) => void;
  updateBookingStatus: (id: string, status: TransactionStatus) => void;

  createAdminAccount: (input: { email: string; role: AdminRole }) => void;
  updateAdminAccount: (id: string, patch: Partial<Pick<AdminAccount, "role" | "status">>) => void;
  updateSettings: (next: PlatformSettings) => void;

  markAllNotificationsRead: () => void;
  markNotificationRead: (id: string) => void;
}

const AdminStoreContext = React.createContext<AdminStoreContextValue | undefined>(undefined);

const record = (kind: string, key: string, data: Record<string, unknown>) =>
  api("PUT", `panel/records/${kind}/${key}`, { data });

const same = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);

function replace<T extends { id: string }>(rows: T[], id: string, patch: Partial<T>): T[] {
  return rows.map((r) => (r.id === id ? { ...r, ...patch } : r));
}

function loadReadIds(): Set<string> {
  try {
    return new Set(JSON.parse(window.localStorage.getItem(READ_KEY) ?? "[]") as string[]);
  } catch {
    return new Set();
  }
}

/**
 * The panel's data. Every action shows its result at once, then saves it in the database.
 * When nothing is waiting to be saved, the panel reads the database again, so it always ends
 * up showing what is really stored, including changes made on other devices.
 */
export function AdminStoreProvider({ children }: { children: React.ReactNode }) {
  const { toast } = useToast();
  const [state, setState] = React.useState<PanelState | null>(null);
  const [session, setSession] = React.useState<AdminSession | null>(null);
  const [loadError, setLoadError] = React.useState<string | null>(null);

  const waiting = React.useRef(0);
  const queue = React.useRef<Promise<void>>(Promise.resolve());
  const changes = React.useRef(0);
  const typed = React.useRef(new Map<string, { timer: number; send: () => void }>());
  const readIds = React.useRef<Set<string>>(new Set());

  const refresh = React.useCallback(async () => {
    const before = changes.current;
    try {
      const [data, models] = await Promise.all([
        api<ApiState>("GET", "panel/state"),
        api<ApiModels>("GET", "ml/models").catch(() => null),
      ]);
      // Something was edited while we were reading: that edit's own refresh will follow.
      if (waiting.current > 0 || before !== changes.current) return;
      setState(toPanelState(data, models, readIds.current));
      setSession(toSession(data.me));
      setLoadError(null);
    } catch (e) {
      setLoadError(e instanceof Error ? e.message : "The data could not be loaded.");
    }
  }, []);

  React.useEffect(() => {
    readIds.current = loadReadIds();
    void refresh();
    const poll = () => {
      if (document.visibilityState === "visible" && waiting.current === 0) void refresh();
    };
    const timer = window.setInterval(poll, POLL_MS);
    const onVisibility = () => {
      if (document.visibilityState === "visible") poll();
      else for (const t of [...typed.current.values()]) t.send();
    };
    const warn = (e: BeforeUnloadEvent) => {
      if (waiting.current > 0) e.preventDefault();
    };
    document.addEventListener("visibilitychange", onVisibility);
    window.addEventListener("beforeunload", warn);
    return () => {
      window.clearInterval(timer);
      document.removeEventListener("visibilitychange", onVisibility);
      window.removeEventListener("beforeunload", warn);
    };
  }, [refresh]);

  /** Runs one after another, so an edit never overtakes the creation of the same row. */
  const enqueue = React.useCallback(
    (work: () => Promise<unknown>) => {
      queue.current = queue.current.then(async () => {
        try {
          await work();
        } catch (e) {
          toast({
            title: "Not saved",
            description: e instanceof Error ? e.message : "Please try again.",
            variant: "error",
          });
        } finally {
          waiting.current -= 1;
          if (waiting.current === 0) void refresh();
        }
      });
    },
    [refresh, toast]
  );

  const save = React.useCallback(
    (work: () => Promise<unknown>) => {
      waiting.current += 1;
      changes.current += 1;
      enqueue(work);
    },
    [enqueue]
  );

  /** For text fields: saves once the typing stops, and counts as waiting until then. */
  const saveTyped = React.useCallback(
    (key: string, work: () => Promise<unknown>) => {
      const running = typed.current.get(key);
      if (running) window.clearTimeout(running.timer);
      else waiting.current += 1;
      changes.current += 1;
      const send = () => {
        const entry = typed.current.get(key);
        if (!entry) return;
        window.clearTimeout(entry.timer);
        typed.current.delete(key);
        enqueue(work);
      };
      typed.current.set(key, { timer: window.setTimeout(send, TYPING_PAUSE_MS), send });
    },
    [enqueue]
  );

  const actions = React.useMemo(() => {
    if (!state || !session) return null;
    const edit = (fn: (s: PanelState) => Partial<PanelState>) =>
      setState((s) => (s ? { ...s, ...fn(s) } : s));

    const updateSpot = (id: string, patch: Partial<TouristSpot>) => {
      const old = state.spots.find((s) => s.id === id);
      if (!old) return;
      const changed = Object.fromEntries(
        Object.entries(patch).filter(([k, v]) => k in old && v !== undefined && !same(v, old[k as keyof TouristSpot]))
      ) as Partial<TouristSpot>;
      if (Object.keys(changed).length === 0) return;
      if (changed.latitude !== undefined || changed.longitude !== undefined) {
        changed.latitude ??= old.latitude;
        changed.longitude ??= old.longitude;
      }
      edit((s) => ({ spots: replace(s.spots, id, changed) }));
      save(() => api("PATCH", `panel/places/${id}`, spotToApi(changed, parseMonths)));
    };

    const candidateNote = (c: VerificationCandidate, action: string, note: string) => [
      ...c.reviewHistory,
      {
        id: crypto.randomUUID(),
        timestamp: new Date().toISOString(),
        actorName: session.name,
        actorRole: session.role,
        action,
        note,
      },
    ];
    const findCandidate = (id: string) => state.candidates.find((c) => c.id === id);
    const editCandidate = (id: string, patch: Partial<VerificationCandidate>) =>
      edit((s) => ({ candidates: replace(s.candidates, id, patch) }));

    const saveService = (id: string, patch: Partial<ServicePlace>) => {
      edit((s) => ({ services: replace(s.services, id, patch) }));
      save(() => record("service", id, patch));
    };

    const markRead = (ids: string[]) => {
      for (const id of ids) readIds.current.add(id);
      try {
        window.localStorage.setItem(READ_KEY, JSON.stringify([...readIds.current].slice(-300)));
      } catch {
        // Private mode: read marks last until the page is closed.
      }
      edit((s) => ({
        notifications: s.notifications.map((n) => (readIds.current.has(n.id) ? { ...n, read: true } : n)),
      }));
    };

    return {
      createSpot(input: NewSpot): TouristSpot {
        const now = new Date().toISOString();
        const created: TouristSpot = {
          ...input,
          id: crypto.randomUUID(),
          isDemoData: false,
          createdAt: now,
          updatedAt: now,
        };
        edit((s) => ({ spots: [created, ...s.spots] }));
        save(() => api("POST", "panel/places", { id: created.id, ...spotToApi(input, parseMonths) }));
        return created;
      },
      updateSpot,
      deleteSpot(id: string) {
        edit((s) => ({ spots: s.spots.filter((x) => x.id !== id) }));
        save(() => api("DELETE", `places/${id}`));
      },
      changeSpotStatus(id: string, status: VerificationStatus) {
        updateSpot(id, { verificationStatus: status });
      },

      updateCandidateChecklist(id: string, checklist: VerificationChecklist) {
        const c = findCandidate(id);
        if (!c) return;
        editCandidate(id, { checklist, status: c.status === "New Candidate" ? "Under Review" : c.status });
        saveTyped(`checklist-${id}`, () => record("candidate", id, { checklist }));
      },
      assignCandidateModerator(id: string, moderatorId: string, moderatorName: string) {
        const c = findCandidate(id);
        if (!c) return;
        const history = candidateNote(c, "Assigned Moderator", `Assigned to ${moderatorName}.`);
        editCandidate(id, {
          assignedModeratorId: moderatorId,
          assignedModeratorName: moderatorName,
          reviewHistory: history,
          status: c.status === "New Candidate" ? "Under Review" : c.status,
        });
        save(() => record("candidate", id, { moderatorId, moderatorName, history }));
      },
      approveCandidate(id: string): Result {
        const c = findCandidate(id);
        if (!c) return { ok: false, error: "Candidate not found." };
        const cl = c.checklist;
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
        const history = candidateNote(c, "Approved & Published", `Published with Safety Tier ${cl.safetyTierAssigned}.`);
        editCandidate(id, { status: "Approved", reviewHistory: history });
        save(async () => {
          const place = await api<{ id: string }>("POST", `candidates/${id}/approve`, approvalToApi(c));
          await record("candidate", id, { checklist: cl, history });
          await api("PATCH", `panel/places/${place.id}`, {
            extras: {
              category: c.category,
              seasonalRestrictions: cl.seasonalRestrictionNote || undefined,
              safetyNotes: cl.safetyTierReason || cl.landRightsNote || undefined,
            },
          });
        });
        return { ok: true };
      },
      rejectCandidate(id: string, reason: string): Result {
        const why = reason.trim();
        if (why.length < 8) {
          return { ok: false, error: "A clear rejection reason (at least 8 characters) is required." };
        }
        const c = findCandidate(id);
        if (!c) return { ok: false, error: "Candidate not found." };
        const history = candidateNote(c, "Rejected", why);
        editCandidate(id, { status: "Rejected", rejectionReason: why, reviewHistory: history });
        save(async () => {
          await api("POST", `candidates/${id}/reject`, { reason: why });
          await record("candidate", id, { rejectionReason: why, history });
        });
        return { ok: true };
      },
      requestCandidateEvidence(id: string, note: string) {
        const c = findCandidate(id);
        if (!c) return;
        const history = candidateNote(
          c,
          "Requested More Evidence",
          note || "Additional independent source or satellite pinpoint required."
        );
        editCandidate(id, { status: "Needs More Evidence", reviewHistory: history });
        save(() => record("candidate", id, { needsEvidence: true, history }));
      },
      mergeCandidateDuplicate(id: string, targetSpotId: string) {
        const c = findCandidate(id);
        const spot = state.spots.find((s) => s.id === targetSpotId);
        if (!c || !spot) return;
        const history = candidateNote(c, "Merged Duplicate", `Merged into existing spot "${spot.name}".`);
        editCandidate(id, { status: "Merged / Duplicate", mergedIntoSpotId: spot.id, reviewHistory: history });
        save(async () => {
          await api("POST", `candidates/${id}/merge`, { place_id: spot.id });
          await record("candidate", id, { history });
        });
      },

      updateRouteRestrictions(id: string, restrictions: string[], status: RouteRecord["status"]) {
        edit((s) => ({ routes: replace(s.routes, id, { restrictions, status }) }));
        save(() => record("route", id, { restrictions, status }));
      },
      addItineraryCorrection(id: string, note: string, status: ItineraryRecord["status"]) {
        edit((s) => ({ itineraries: replace(s.itineraries, id, { adminCorrectionNote: note, status }) }));
        save(() => record("itinerary", id, { note, status }));
      },

      createService(input: NewService): ServicePlace {
        const created: ServicePlace = {
          ...input,
          id: crypto.randomUUID(),
          isDemoData: false,
          createdAt: new Date().toISOString(),
        };
        edit((s) => ({ services: [created, ...s.services] }));
        save(() => record("service", created.id, { ...created }));
        return created;
      },
      updateService: saveService,
      deleteService(id: string) {
        edit((s) => ({ services: s.services.filter((x) => x.id !== id) }));
        save(() => record("service", id, { deleted: true }));
      },
      toggleServiceVerification(id: string) {
        const now = state.services.find((s) => s.id === id)?.verificationStatus;
        if (now) saveService(id, { verificationStatus: now === "Verified" ? "Unverified" : "Verified" });
      },

      publishHazard(input: NewHazard): HazardRecord {
        const created = withImpact(
          {
            ...input,
            id: crypto.randomUUID(),
            reportedAt: new Date().toISOString(),
            status: "Active",
            publishedByAdmin: session.name,
            affectedRoutesList: [],
            impactedPlannedStops: [],
            isDemoData: false,
          },
          state.spots,
          state.itineraries.map((t) => ({ id: t.id, title: t.name, stops: t.recommendedStops })),
          state.routes,
          state.settings.spatialEvictionRadiusMeters
        );
        edit((s) => ({ hazards: [created, ...s.hazards] }));
        save(() => api("POST", "panel/hazards", hazardToApi(created)));
        return created;
      },
      setHazardStatus(id: string, status: HazardStatus) {
        const h = state.hazards.find((x) => x.id === id);
        if (!h) return;
        const end = new Date(h.expiresAt);
        edit((s) => ({ hazards: replace(s.hazards, id, { status }) }));
        save(() =>
          api("PATCH", `panel/hazards/${id}`, {
            active: status === "Active",
            valid_to: status === "Active" && !Number.isNaN(end.getTime()) ? end.toISOString() : undefined,
            extras: { status },
          })
        );
      },

      toggleUserStatus(id: string) {
        const u = state.users.find((x) => x.id === id);
        if (!u) return;
        const suspend = u.status !== "Suspended";
        edit((s) => ({ users: replace(s.users, id, { status: suspend ? "Suspended" : "Active" }) }));
        save(() => api("PATCH", `users/${id}`, { is_active: !suspend }));
      },
      moderateReport(id: string, status: ReportStatus, note?: string) {
        const old = state.reports.find((r) => r.id === id);
        if (!old) return;
        const moderationNote = note ?? old.moderationNote;
        edit((s) => ({ reports: replace(s.reports, id, { status, moderationNote }) }));
        save(() =>
          api("PATCH", `panel/reviews/${id}`, {
            hidden: status === "Rejected",
            extras: { status, note: moderationNote },
          })
        );
      },
      updateBookingStatus(id: string, status: TransactionStatus) {
        edit((s) => ({ payments: replace(s.payments, id, { status }) }));
        save(() => api("PATCH", `bookings/${id}`, { status: status.toLowerCase() }));
      },

      createAdminAccount(input: { email: string; role: AdminRole }) {
        save(() =>
          api("POST", "panel/staff", {
            email: input.email,
            role: input.role === "MODERATOR" ? "moderator" : "admin",
          })
        );
      },
      updateAdminAccount(id: string, patch: Partial<Pick<AdminAccount, "role" | "status">>) {
        edit((s) => ({ adminAccounts: replace<AdminAccount>(s.adminAccounts, id, patch) }));
        save(() =>
          api("PATCH", `users/${id}`, {
            role: patch.role ? (patch.role === "MODERATOR" ? "moderator" : "admin") : undefined,
            is_active: patch.status ? patch.status === "ACTIVE" : undefined,
          })
        );
      },
      updateSettings(next: PlatformSettings) {
        edit(() => ({ settings: next }));
        save(() => record("settings", "platform", { ...next }));
      },

      markAllNotificationsRead: () => markRead(state.notifications.map((n) => n.id)),
      markNotificationRead: (id: string) => markRead([id]),

      can: (permission: string) => hasPermission(session.role, permission),
      async signOut() {
        for (const t of [...typed.current.values()]) t.send();
        await queue.current;
        await fetch("/api/auth/logout", { method: "POST" }).catch(() => undefined);
        window.location.assign("/login");
      },
    };
  }, [state, session, save, saveTyped]);

  if (!state || !session || !actions) {
    return (
      <div className="flex min-h-screen flex-col items-center justify-center gap-3 p-6 text-center text-sm text-muted-foreground">
        {loadError ? (
          <>
            <ServerCrash className="h-6 w-6 text-red-600" />
            <p role="alert">{loadError}</p>
            <Button variant="outline" size="sm" onClick={() => void refresh()}>
              Try again
            </Button>
          </>
        ) : (
          <>
            <Loader2 className="h-6 w-6 animate-spin" />
            <p>Loading data…</p>
          </>
        )}
      </div>
    );
  }

  return (
    <AdminStoreContext.Provider value={{ ...state, session, ...actions }}>
      {loadError && (
        <div role="alert" className="bg-red-600 px-4 py-1.5 text-center text-xs text-white">
          The latest data could not be loaded: {loadError}
        </div>
      )}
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
