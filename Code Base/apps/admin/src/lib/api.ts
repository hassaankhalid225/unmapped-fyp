"use client";

interface ErrorBody {
  detail?: string | { msg?: string; loc?: (string | number)[] }[];
}

function readableDetail(body: ErrorBody | null, status: number): string {
  if (typeof body?.detail === "string") return body.detail;
  if (Array.isArray(body?.detail)) {
    return body.detail.map((d) => `${d.loc?.at(-1) ?? "value"}: ${d.msg ?? "invalid"}`).join("; ");
  }
  return `The server answered with an error (${status}).`;
}

/** Calls the backend's /admin/<path> through this server, which holds the login token. */
export async function api<T = void>(
  method: "GET" | "POST" | "PUT" | "PATCH" | "DELETE",
  path: string,
  body?: unknown,
  keepalive = false
): Promise<T> {
  const res = await fetch(`/api/backend/${path}`, {
    method,
    keepalive,
    ...(body === undefined
      ? {}
      : { headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }),
  });
  if (res.status === 401) {
    window.location.assign(`/login?next=${encodeURIComponent(window.location.pathname)}`);
    throw new Error("Your session has ended. Please sign in again.");
  }
  if (!res.ok) {
    throw new Error(readableDetail((await res.json().catch(() => null)) as ErrorBody | null, res.status));
  }
  return (res.status === 204 ? undefined : await res.json()) as T;
}
