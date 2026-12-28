/**
 * Central API Client for UNMAPPED Admin Panel.
 * Configured via NEXT_PUBLIC_BACKEND_API_URL for future FastAPI + PostgreSQL/PostGIS integration.
 * When no backend URL is configured, service adapters transparently use the local Demo Store.
 */

export class ApiError extends Error {
  status: number;
  details?: unknown;

  constructor(message: string, status = 500, details?: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.details = details;
  }
}

export const API_CONFIG = {
  baseUrl: process.env.NEXT_PUBLIC_BACKEND_API_URL?.replace(/\/$/, "") || "",
  isDemoMode: !process.env.NEXT_PUBLIC_BACKEND_API_URL,
  timeoutMs: 8000,
};

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const url = path.startsWith("http")
    ? path
    : API_CONFIG.baseUrl
      ? `${API_CONFIG.baseUrl}${path}`
      : path;

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), API_CONFIG.timeoutMs);

  try {
    const response = await fetch(url, {
      ...options,
      signal: controller.signal,
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
    });

    const contentType = response.headers.get("content-type") || "";
    const payload = contentType.includes("application/json")
      ? await response.json()
      : await response.text();

    if (!response.ok) {
      const msg =
        typeof payload === "object" && payload !== null && "error" in payload
          ? String((payload as { error: unknown }).error)
          : `Request failed with status ${response.status}`;
      throw new ApiError(msg, response.status, payload);
    }

    return payload as T;
  } catch (err) {
    if (err instanceof ApiError) throw err;
    if (err instanceof DOMException && err.name === "AbortError") {
      throw new ApiError("Request timed out while contacting UNMAPPED backend.", 504);
    }
    throw new ApiError(
      err instanceof Error ? err.message : "Network error communicating with backend.",
      503
    );
  } finally {
    clearTimeout(timer);
  }
}
