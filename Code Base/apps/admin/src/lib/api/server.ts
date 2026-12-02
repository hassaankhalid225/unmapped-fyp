import "server-only";

import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { site } from "@/config/site";
import {
  addMockHazard,
  approveMockCandidate,
  expireMockHazard,
  getMockAnalytics,
  getMockAuditLogs,
  getMockBookings,
  getMockCandidates,
  getMockHazards,
  getMockPlaces,
  getMockStats,
  getMockUsers,
  patchMockUser,
  rejectMockCandidate,
  patchMockBooking,
} from "../dummy/mock-data";

export class ApiError extends Error {
  constructor(message: string, public status: number, public code?: string) {
    super(message);
  }
}

/** Serves realistic dummy mock data for all admin dashboard routes and actions. */
function handleMockRoute<T>(path: string, init: RequestInit): T {
  const method = (init.method || "GET").toUpperCase();
  const url = new URL(path, "http://localhost");
  const pathname = url.pathname;
  const q = url.searchParams.get("q") ?? undefined;

  let body: Record<string, unknown> = {};
  if (init.body && typeof init.body === "string") {
    try {
      body = JSON.parse(init.body);
    } catch {
      // ignore
    }
  }

  // Stats
  if (pathname === "/admin/stats") {
    return getMockStats() as unknown as T;
  }
  if (pathname === "/admin/analytics") {
    return getMockAnalytics() as unknown as T;
  }
  if (pathname === "/admin/bookings") {
    return getMockBookings() as unknown as T;
  }
  const bookingPatchMatch = pathname.match(/^\/admin\/bookings\/([^/]+)$/);
  if (bookingPatchMatch && method === "PATCH") {
    patchMockBooking(bookingPatchMatch[1], body.status as "pending" | "confirmed" | "completed" | "cancelled");
    return {} as T;
  }
  if (pathname === "/users/me") {
    return { id: "demo-admin", email: "admin@unmapped.pk", full_name: "Demo Admin", role: "admin" } as unknown as T;
  }

  // Candidates Queue
  if (pathname === "/admin/candidates") {
    return getMockCandidates() as unknown as T;
  }
  const approveMatch = pathname.match(/^\/admin\/candidates\/([^/]+)\/approve$/);
  if (approveMatch && method === "POST") {
    approveMockCandidate(approveMatch[1], body);
    return {} as T;
  }
  const rejectMatch = pathname.match(/^\/admin\/candidates\/([^/]+)\/reject$/);
  if (rejectMatch && method === "POST") {
    rejectMockCandidate(rejectMatch[1], body.reason as string | undefined);
    return {} as T;
  }

  // Places
  if (pathname === "/admin/places") {
    return getMockPlaces(q) as unknown as T;
  }

  // Hazards
  if (pathname === "/hazards/active" || pathname === "/hazards") {
    return getMockHazards() as unknown as T;
  }
  if (pathname === "/admin/hazards" && method === "POST") {
    addMockHazard(body);
    return {} as T;
  }
  const expireHazardMatch = pathname.match(/^\/admin\/hazards\/([^/]+)\/expire$/);
  if (expireHazardMatch && method === "POST") {
    expireMockHazard(expireHazardMatch[1]);
    return {} as T;
  }

  // Users
  if (pathname === "/admin/users") {
    return getMockUsers(q) as unknown as T;
  }
  const userPatchMatch = pathname.match(/^\/admin\/users\/([^/]+)$/);
  if (userPatchMatch && method === "PATCH") {
    patchMockUser(userPatchMatch[1], body);
    return {} as T;
  }

  // Audit Logs
  if (pathname === "/admin/audit-logs") {
    return getMockAuditLogs() as unknown as T;
  }

  return {} as T;
}

/**
 * Server-side fetch to the backend.
 * Mock data is served only in local demo mode (USE_DUMMY_DATA not "false", or the
 * demo login). Against the real backend, errors surface instead of silently
 * showing fake data.
 */
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = (await cookies()).get(site.tokenCookie)?.value;

  const isMockToken = token?.includes("mockSignature1234");
  const forceDummy = process.env.USE_DUMMY_DATA !== "false";

  if (isMockToken || forceDummy) {
    return handleMockRoute<T>(path, init);
  }

  const res = await fetch(`${site.apiUrl}${path}`, {
    ...init,
    cache: "no-store",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...init.headers,
    },
  });
  if (res.status === 401) redirect("/login?expired=1");
  if (!res.ok) {
    const body = (await res.json().catch(() => null)) as { detail?: string; code?: string } | null;
    throw new ApiError(body?.detail ?? `Backend request failed (${res.status})`, res.status, body?.code);
  }
  return (res.status === 204 ? undefined : await res.json()) as T;
}
