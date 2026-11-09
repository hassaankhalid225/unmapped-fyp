import "server-only";

import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { site } from "@/config/site";

export class ApiError extends Error {
  constructor(message: string, public status: number, public code?: string) {
    super(message);
  }
}

/** Server-side fetch to the backend with the admin's bearer token from an httpOnly cookie. */
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = (await cookies()).get(site.tokenCookie)?.value;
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
    const body = await res.json().catch(() => ({}));
    throw new ApiError(body.detail ?? res.statusText, res.status, body.code);
  }
  return (res.status === 204 ? undefined : await res.json()) as T;
}
