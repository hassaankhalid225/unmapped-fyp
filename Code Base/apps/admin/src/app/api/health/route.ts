import { NextResponse } from "next/server";
import type { SystemServiceStatus } from "@/types";

async function probeService(
  url: string | undefined,
  name: string,
  id: string,
  technology: string,
  fallbackNote: string
): Promise<SystemServiceStatus> {
  const checkedAt = new Date().toISOString();
  if (!url) {
    return {
      id,
      name,
      technology,
      status: "Demo / Not Connected",
      endpointConfigured: false,
      lastCheckedAt: checkedAt,
      note: fallbackNote,
    };
  }

  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 2500);
    const res = await fetch(url, { signal: controller.signal, cache: "no-store" });
    clearTimeout(timer);
    return {
      id,
      name,
      technology,
      status: res.ok ? "Connected" : "Degraded",
      endpointConfigured: true,
      lastCheckedAt: checkedAt,
      note: res.ok
        ? `Live endpoint responded with HTTP ${res.status}`
        : `Endpoint returned HTTP ${res.status}`,
    };
  } catch {
    return {
      id,
      name,
      technology,
      status: "Degraded",
      endpointConfigured: true,
      lastCheckedAt: checkedAt,
      note: "Configured endpoint did not respond within timeout.",
    };
  }
}

export async function GET() {
  const backendUrl = process.env.BACKEND_API_INTERNAL_URL;
  const services: SystemServiceStatus[] = await Promise.all([
    probeService(
      backendUrl ? `${backendUrl.replace(/\/$/, "")}/health` : undefined,
      "Central Backend API",
      "backend-api",
      "Python FastAPI",
      "BACKEND_API_INTERNAL_URL not configured — serving local demo store."
    ),
    probeService(
      backendUrl ? `${backendUrl.replace(/\/$/, "")}/health/db` : undefined,
      "Spatial Database",
      "database",
      "PostgreSQL + PostGIS",
      "PostGIS spatial cluster not connected in standalone prototype."
    ),
    probeService(
      process.env.AI_ML_SERVICE_URL,
      "AI / ML Discovery Pipeline",
      "ai-ml",
      "M1–M5 + HDBSCAN",
      "AI_ML_SERVICE_URL not configured — displaying sample pipeline telemetry."
    ),
    probeService(
      process.env.OPTIMIZER_SERVICE_URL,
      "Itinerary Optimizer Service",
      "optimizer",
      "Multi-Day Route Solver",
      "OPTIMIZER_SERVICE_URL not configured — displaying sample optimizer outputs."
    ),
    probeService(
      process.env.MOBILE_API_HEALTH_URL,
      "Mobile App Gateway",
      "mobile-api",
      "REST / Push Alerts",
      "MOBILE_API_HEALTH_URL not configured — alert dispatch runs in dry-run demo mode."
    ),
  ]);

  return NextResponse.json({
    demoMode: !backendUrl,
    services,
    checkedAt: new Date().toISOString(),
  });
}
