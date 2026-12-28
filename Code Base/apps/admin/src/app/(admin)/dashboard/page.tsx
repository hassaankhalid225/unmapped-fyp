"use client";

import * as React from "react";
import Link from "next/link";
import {
  Activity,
  AlertTriangle,
  ArrowUpRight,
  Compass,
  Cpu,
  MapPin,
  Navigation,
  RefreshCw,
  ServerCrash,
  ShieldAlert,
  ShieldCheck,
  Star,
  TrendingUp,
  Users,
  UsersRound,
} from "lucide-react";
import { DashboardCharts } from "@/components/dashboard/dashboard-charts";
import { useAdminStore } from "@/components/providers/admin-store-provider";
import { PageHeader } from "@/components/shared/page-header";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { formatDateTime, formatRelativeTime } from "@/lib/utils";
import type { SystemServiceStatus } from "@/types";

const isRecent = (iso: string, days: number) =>
  Date.now() - new Date(iso).getTime() < days * 86_400_000;

export default function AdminDashboardPage() {
  const {
    spots,
    candidates,
    hazards,
    users,
    groups,
    journeys,
    auditLogs,
    regions,
    settings,
  } = useAdminStore();

  const [healthServices, setHealthServices] = React.useState<SystemServiceStatus[]>([]);
  const [healthLoading, setHealthLoading] = React.useState(true);
  const [healthError, setHealthError] = React.useState<string | null>(null);

  const loadHealth = React.useCallback(async () => {
    setHealthLoading(true);
    setHealthError(null);
    try {
      const res = await fetch("/api/health", { cache: "no-store" });
      if (!res.ok) throw new Error("Unable to check service status.");
      setHealthServices(((await res.json()) as { services: SystemServiceStatus[] }).services);
    } catch (err) {
      setHealthError(
        err instanceof Error ? err.message : "Unable to check service status."
      );
    } finally {
      setHealthLoading(false);
    }
  }, []);

  React.useEffect(() => {
    void loadHealth();
  }, [loadHealth]);

  const verifiedSpotsCount = spots.filter(
    (s) => s.verificationStatus === "Verified"
  ).length;
  const pendingVerificationCount = candidates.filter(
    (c) =>
      c.status === "New Candidate" ||
      c.status === "Under Review" ||
      c.status === "Needs More Evidence"
  ).length;
  const activeHazards = hazards.filter((h) => h.status === "Active");
  const activeJourneysCount = journeys.filter(
    (j) => j.status === "Active"
  ).length;
  const aiDiscoveredCount =
    candidates.filter((c) => c.discoverySource === "AI Discovery").length;

  const kpiCards = [
    {
      label: "Total Registered Users",
      value: users.length.toLocaleString(),
      sub: `${users.filter((u) => u.status === "Suspended").length} suspended`,
      trend: `+${users.filter((u) => isRecent(u.registeredAt, 30)).length} in 30 days`,
      icon: Users,
      href: "/users",
      tone: "text-blue-600 bg-blue-50 dark:bg-blue-950/50",
    },
    {
      label: "Active Journeys",
      value: activeJourneysCount,
      sub: `${journeys.length} total tracked trips`,
      trend: "From the app",
      icon: Navigation,
      href: "/users",
      tone: "text-emerald-600 bg-emerald-50 dark:bg-emerald-950/50",
    },
    {
      label: "Verified Tourist Spots",
      value: verifiedSpotsCount,
      sub: `${spots.length} total registered places`,
      trend: `+${spots.filter((s) => isRecent(s.createdAt, 7)).length} added in 7 days`,
      icon: MapPin,
      href: "/spots",
      tone: "text-emerald-600 bg-emerald-50 dark:bg-emerald-950/50",
    },
    {
      label: "Pending Verification",
      value: pendingVerificationCount,
      sub: "Requires 5-point check",
      trend: "Action needed",
      icon: ShieldCheck,
      href: "/verification",
      tone: "text-amber-600 bg-amber-50 dark:bg-amber-950/50",
    },
    {
      label: "Active Safety Alerts",
      value: activeHazards.length,
      sub: `${activeHazards.filter((h) => h.severity === "Critical").length} critical severity`,
      trend: `${settings.spatialEvictionRadiusMeters}m spatial rule`,
      icon: AlertTriangle,
      href: "/hazards",
      tone: "text-red-600 bg-red-50 dark:bg-red-950/50",
    },
    {
      label: "Registered Destinations",
      value: spots.length,
      sub: `Across ${regions.length} app regions`,
      trend: "Catalog coverage",
      icon: Compass,
      href: "/destinations",
      tone: "text-indigo-600 bg-indigo-50 dark:bg-indigo-950/50",
    },
    {
      label: "AI-Discovered Locations",
      value: aiDiscoveredCount,
      sub: "Found from travel posts",
      trend: "M1–M3 pipeline",
      icon: Cpu,
      href: "/ai-ml",
      tone: "text-purple-600 bg-purple-50 dark:bg-purple-950/50",
    },
    {
      label: "Total Travel Groups",
      value: groups.length,
      sub: `${groups.filter((g) => g.status === "Active").length} active group expeditions`,
      trend: "Shared trips",
      icon: UsersRound,
      href: "/users",
      tone: "text-slate-700 bg-slate-100 dark:text-slate-300 dark:bg-slate-800",
    },
  ];

  const verificationBreakdown = [
    {
      label: "Pending / New Candidates",
      count: candidates.filter((c) => c.status === "New Candidate" || c.status === "Under Review").length,
      badge: "info" as const,
    },
    {
      label: "Approved Candidates",
      count: candidates.filter((c) => c.status === "Approved").length,
      badge: "success" as const,
    },
    {
      label: "Needs Additional Evidence",
      count: candidates.filter((c) => c.status === "Needs More Evidence").length,
      badge: "warning" as const,
    },
    {
      label: "Rejected Candidates",
      count: candidates.filter((c) => c.status === "Rejected").length,
      badge: "danger" as const,
    },
  ];

  const popularDestinations = [...spots]
    .sort((a, b) => b.popularityScore - a.popularityScore)
    .slice(0, 5);

  const recentActivities = [
    ...auditLogs.slice(0, 3).map((log) => ({
      id: log.id,
      title: log.summary,
      meta: `${log.adminEmail} · ${formatRelativeTime(log.timestamp)}`,
      kind: log.actionType,
    })),
    ...journeys
      .filter((j) => j.status === "Completed")
      .slice(0, 1)
      .map((j) => ({
        id: j.id,
        title: `Journey completed: ${j.title}`,
        meta: `${j.ownerName} · ${formatRelativeTime(j.lastLocationUpdateAt)}`,
        kind: "JOURNEY_COMPLETED",
      })),
    ...users.slice(0, 1).map((u) => ({
      id: u.id,
      title: `Active traveler profile: ${u.name}`,
      meta: `${u.totalJourneys} journeys · ${formatRelativeTime(u.registeredAt)}`,
      kind: "USER_ACTIVITY",
    })),
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Operations Overview"
        description="Central command metrics, AI verification throughput, active Pakistan road hazards, and backend integration health."
        actions={
          <>
            <Button variant="outline" size="sm" asChild>
              <Link href="/verification">Review Queue ({pendingVerificationCount})</Link>
            </Button>
            <Button variant="accent" size="sm" asChild>
              <Link href="/hazards">Dispatch Hazard Alert</Link>
            </Button>
          </>
        }
      />

      {/* 8 KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {kpiCards.map((card) => {
          const Icon = card.icon;
          return (
            <Link key={card.label} href={card.href} className="group block">
              <Card className="h-full transition-all hover:border-accent/50 hover:shadow-elevated">
                <CardContent className="p-5">
                  <div className="flex items-start justify-between gap-3">
                    <div className="space-y-1">
                      <p className="text-xs font-medium text-muted-foreground">
                        {card.label}
                      </p>
                      <p className="font-mono text-2xl font-bold tracking-tight tabular-nums">
                        {card.value}
                      </p>
                    </div>
                    <div className={`rounded-lg p-2.5 ${card.tone}`}>
                      <Icon className="h-4 w-4" />
                    </div>
                  </div>
                  <div className="mt-3 flex items-center justify-between text-[11px]">
                    <span className="text-muted-foreground">{card.sub}</span>
                    <span className="inline-flex items-center gap-0.5 font-medium text-foreground">
                      <TrendingUp className="h-3 w-3 text-emerald-600" />
                      {card.trend}
                    </span>
                  </div>
                </CardContent>
              </Card>
            </Link>
          );
        })}
      </div>

      {/* A. Platform Analytics Charts */}
      <DashboardCharts
        spots={spots}
        candidates={candidates}
        users={users}
        journeys={journeys}
      />

      {/* B, C, D Middle Grid */}
      <div className="grid gap-5 lg:grid-cols-3">
        {/* B. Recent Activity */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0">
            <div>
              <CardTitle>Recent Activity</CardTitle>
              <CardDescription>Live actions &amp; audit trail events</CardDescription>
            </div>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent className="space-y-3">
            {recentActivities.map((item) => (
              <div
                key={item.id}
                className="flex items-start gap-2.5 rounded-lg border border-border/60 bg-muted/25 p-2.5"
              >
                <span className="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-accent" />
                <div className="min-w-0 flex-1">
                  <p className="text-xs font-medium leading-snug text-foreground">
                    {item.title}
                  </p>
                  <p className="mt-0.5 text-[11px] text-muted-foreground">
                    {item.meta}
                  </p>
                </div>
              </div>
            ))}
            <Button variant="ghost" size="sm" className="w-full" asChild>
              <Link href="/audit-logs">
                View Full Audit Trail <ArrowUpRight className="h-3.5 w-3.5" />
              </Link>
            </Button>
          </CardContent>
        </Card>

        {/* C. Verification Overview */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0">
            <div>
              <CardTitle>Verification Overview</CardTitle>
              <CardDescription>AI discovery moderation pipeline</CardDescription>
            </div>
            <ShieldCheck className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent className="space-y-3">
            {verificationBreakdown.map((row) => (
              <div
                key={row.label}
                className="flex items-center justify-between rounded-lg border border-border/60 px-3 py-2.5"
              >
                <span className="text-xs font-medium">{row.label}</span>
                <Badge variant={row.badge} className="font-mono">
                  {row.count}
                </Badge>
              </div>
            ))}
            <Button variant="outline" size="sm" className="w-full" asChild>
              <Link href="/verification">
                Open 5-Point Verification Queue{" "}
                <ArrowUpRight className="h-3.5 w-3.5" />
              </Link>
            </Button>
          </CardContent>
        </Card>

        {/* D. Active Safety Alerts */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0">
            <div>
              <CardTitle>Active Safety Alerts</CardTitle>
              <CardDescription>Corridor hazards &amp; TTL expiry</CardDescription>
            </div>
            <ShieldAlert className="h-4 w-4 text-red-600" />
          </CardHeader>
          <CardContent className="space-y-3">
            {activeHazards.length === 0 ? (
              <p className="py-6 text-center text-xs text-muted-foreground">
                No active hazards reported across monitored corridors.
              </p>
            ) : (
              activeHazards.slice(0, 3).map((haz) => (
                <div
                  key={haz.id}
                  className="rounded-lg border border-red-200/80 bg-red-50/40 p-3 dark:border-red-900/60 dark:bg-red-950/20"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="truncate text-xs font-semibold">
                      {haz.title}
                    </span>
                    <Badge
                      variant={
                        haz.severity === "Critical" ? "danger" : "warning"
                      }
                    >
                      {haz.severity}
                    </Badge>
                  </div>
                  <p className="mt-1 text-[11px] text-muted-foreground">
                    {haz.affectedLocation} · Expires{" "}
                    {formatDateTime(haz.expiresAt)}
                  </p>
                </div>
              ))
            )}
            <Button variant="outline" size="sm" className="w-full" asChild>
              <Link href="/hazards">
                Open Hazard Dispatcher <ArrowUpRight className="h-3.5 w-3.5" />
              </Link>
            </Button>
          </CardContent>
        </Card>
      </div>

      {/* E. Popular Destinations & F. System Health */}
      <div className="grid gap-5 lg:grid-cols-2">
        {/* E. Popular Destinations */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0">
            <div>
              <CardTitle>Popular Destinations</CardTitle>
              <CardDescription>
                Highest traveler demand across verified Pakistan regions
              </CardDescription>
            </div>
            <Button variant="ghost" size="sm" asChild>
              <Link href="/spots">View all</Link>
            </Button>
          </CardHeader>
          <CardContent>
            <div className="divide-y divide-border/70">
              {popularDestinations.map((spot) => (
                <div
                  key={spot.id}
                  className="flex items-center justify-between gap-3 py-2.5"
                >
                  <div className="min-w-0">
                    <p className="truncate text-xs font-semibold text-foreground">
                      {spot.name}
                    </p>
                    <p className="text-[11px] text-muted-foreground">
                      {spot.city}, {spot.region}
                    </p>
                  </div>
                  <div className="flex shrink-0 items-center gap-3">
                    <span className="inline-flex items-center gap-1 font-mono text-xs">
                      <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                      {spot.averageRating.toFixed(1)}
                    </span>
                    <span className="hidden font-mono text-[11px] text-muted-foreground sm:inline">
                      {spot.reviewCount.toLocaleString()} reviews
                    </span>
                    <Badge
                      variant={
                        spot.verificationStatus === "Verified"
                          ? "success"
                          : "warning"
                      }
                    >
                      {spot.verificationStatus}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* F. System Health */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0">
            <div>
              <CardTitle>External Services &amp; System Health</CardTitle>
              <CardDescription>
                Checked live from the backend
              </CardDescription>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={loadHealth}
              disabled={healthLoading}
            >
              <RefreshCw
                className={`h-3.5 w-3.5 ${healthLoading ? "animate-spin" : ""}`}
              />
              Refresh
            </Button>
          </CardHeader>
          <CardContent className="space-y-2.5">
            {healthError ? (
              <div className="flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
                <ServerCrash className="h-4 w-4" />
                {healthError}
              </div>
            ) : (
              healthServices.map((svc) => (
                <div
                  key={svc.id}
                  className="flex flex-col gap-1 rounded-lg border border-border/70 bg-muted/20 p-3 sm:flex-row sm:items-center sm:justify-between"
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-semibold">{svc.name}</span>
                      <span className="font-mono text-[10px] text-muted-foreground">
                        {svc.technology}
                      </span>
                    </div>
                    <p className="mt-0.5 text-[11px] text-muted-foreground">
                      {svc.note}
                    </p>
                  </div>
                  <Badge
                    variant={
                      svc.status === "Connected"
                        ? "success"
                        : "danger"
                    }
                    className="w-fit shrink-0 font-mono text-[10px]"
                  >
                    {svc.status}
                  </Badge>
                </div>
              ))
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
