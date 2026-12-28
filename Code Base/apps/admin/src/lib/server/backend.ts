import "server-only";

import type { NextRequest, NextResponse } from "next/server";
import { ACCESS_COOKIE, KEEP_COOKIE, REFRESH_COOKIE } from "@/lib/cookies";

/** Backend base URL, e.g. http://api:8000/api/v1. Server-side only. */
export const API_URL = (process.env.API_URL || "http://localhost:8000/api/v1").replace(/\/$/, "");

const KEEP_SIGNED_IN_SEC = 60 * 60 * 24 * 7;
const TIMEOUT_MS = 20_000;
const secure =
  process.env.COOKIE_SECURE === "true" ||
  (process.env.NODE_ENV === "production" && process.env.COOKIE_SECURE !== "false");

export interface TokenPair {
  access_token: string;
  refresh_token: string;
}

export function setSession(res: NextResponse, tokens: TokenPair, keep: boolean) {
  const options = {
    httpOnly: true,
    sameSite: "lax" as const,
    secure,
    path: "/",
    ...(keep ? { maxAge: KEEP_SIGNED_IN_SEC } : {}),
  };
  res.cookies.set(ACCESS_COOKIE, tokens.access_token, options);
  res.cookies.set(REFRESH_COOKIE, tokens.refresh_token, options);
  if (keep) res.cookies.set(KEEP_COOKIE, "1", options);
  else res.cookies.delete(KEEP_COOKIE);
}

export function clearSession(res: NextResponse) {
  for (const name of [ACCESS_COOKIE, REFRESH_COOKIE, KEEP_COOKIE]) res.cookies.delete(name);
}

export function callBackend(path: string, init: RequestInit = {}, token?: string): Promise<Response> {
  return fetch(`${API_URL}${path}`, {
    ...init,
    cache: "no-store",
    signal: AbortSignal.timeout(TIMEOUT_MS),
    headers: {
      ...(init.body ? { "Content-Type": "application/json" } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
  });
}

/**
 * The backend changes the refresh token on every use and ends all sessions when an old one
 * comes back. Requests that expire together must therefore share a single refresh.
 */
const shared = globalThis as unknown as { __refreshes?: Map<string, Promise<TokenPair | null>> };
const refreshes = (shared.__refreshes ??= new Map());

function refresh(refreshToken: string): Promise<TokenPair | null> {
  const running = refreshes.get(refreshToken);
  if (running) return running;
  const started = callBackend("/auth/refresh", {
    method: "POST",
    body: JSON.stringify({ refresh_token: refreshToken }),
  }).then(async (r) => {
    if (r.ok) return (await r.json()) as TokenPair;
    if (r.status === 401 || r.status === 403) return null;
    throw new Error(`Refresh failed (${r.status})`);
  });
  refreshes.set(refreshToken, started);
  started.catch(() => refreshes.delete(refreshToken));
  setTimeout(() => refreshes.delete(refreshToken), 60_000).unref?.();
  return started;
}

/** Calls the backend as the signed-in user and renews an expired session once. */
export async function callAsUser(
  req: NextRequest,
  path: string,
  init: RequestInit = {}
): Promise<{ response: Response; renewed?: TokenPair; expired?: boolean }> {
  const access = req.cookies.get(ACCESS_COOKIE)?.value;
  const refreshToken = req.cookies.get(REFRESH_COOKIE)?.value;
  const response = await callBackend(path, init, access);
  if (response.status !== 401) return { response };
  const renewed = refreshToken ? await refresh(refreshToken) : null;
  if (!renewed) return { response, expired: true };
  return { response: await callBackend(path, init, renewed.access_token), renewed };
}
