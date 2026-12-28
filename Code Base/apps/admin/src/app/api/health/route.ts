import { NextResponse, type NextRequest } from "next/server";
import { KEEP_COOKIE } from "@/lib/cookies";
import { API_URL, callAsUser, setSession } from "@/lib/server/backend";
import type { SystemServiceStatus } from "@/types";

/** Real status of each service, as the backend reports it. */
export async function GET(req: NextRequest) {
  const checkedAt = new Date().toISOString();
  const row = (
    id: string,
    name: string,
    technology: string,
    up: boolean,
    note: string
  ): SystemServiceStatus => ({
    id,
    name,
    technology,
    status: up ? "Connected" : "Degraded",
    endpointConfigured: true,
    lastCheckedAt: checkedAt,
    note,
  });

  const [ready, ml] = await Promise.all([
    fetch(`${new URL(API_URL).origin}/ready`, { cache: "no-store", signal: AbortSignal.timeout(5000) })
      .then(async (r) => ({ up: true, checks: (await r.json()) as Record<string, string> }))
      .catch(() => ({ up: false, checks: {} as Record<string, string> })),
    callAsUser(req, "/admin/ml/models").catch(() => null),
  ]);
  const models = ml?.response.ok
    ? ((await ml.response.json()) as { serving: Record<string, string> }).serving
    : {};
  const served = Object.values(models).filter((v) => v && !v.startsWith("fallback"));
  const db = ready.checks.db === "ok";
  const redis = ready.checks.redis === "ok";

  const res = NextResponse.json({
    services: [
      row("backend-api", "Backend API", "FastAPI", ready.up, ready.up ? "Also serves the mobile app." : "No answer."),
      row("database", "Database", "PostgreSQL + PostGIS", db, db ? "All panel data is stored here." : "Not available."),
      row("cache", "Cache", "Redis", redis, redis ? "Weather and travel times." : "Not available; the app works without it."),
      row(
        "ai-ml",
        "ML models in the backend",
        "M4, M5",
        served.length > 0,
        served.length > 0 ? `${served.length} trained model(s) in use.` : "Basic estimates are used instead."
      ),
    ],
    checkedAt,
  });
  if (ml?.renewed) setSession(res, ml.renewed, req.cookies.has(KEEP_COOKIE));
  return res;
}
