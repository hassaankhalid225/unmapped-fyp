import "server-only";

import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { site } from "@/config/site";
import {
  addMockHazard,
  approveMockCandidate,
  expireMockHazard,
  getMockAuditLogs,
  getMockCandidates,
  getMockHazards,
  getMockPlaces,
  getMockStats,
  getMockUsers,
  patchMockUser,
  rejectMockCandidate,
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

/** Server-side fetch to the backend with seamless automatic dummy data fallback. */
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = (await cookies()).get(site.tokenCookie)?.value;

  // If logged in with the demo password (1234), or in standalone dummy mode:
  const isMockToken = token?.includes("mockSignature1234");
  const forceDummy = process.env.USE_DUMMY_DATA !== "false";

  if (isMockToken || forceDummy) {
    return handleMockRoute<T>(path, init);
  }

  try {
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
      // Fallback to mock data if API is degraded or missing seed data
      return handleMockRoute<T>(path, init);
    }
    return (res.status === 204 ? undefined : await res.json()) as T;
  } catch {
    // If backend server is unreachable or offline, serve dummy data
    return handleMockRoute<T>(path, init);
  }
}
