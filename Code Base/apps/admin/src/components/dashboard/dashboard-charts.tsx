"use client";

import * as React from "react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { DEMO_ANALYTICS_SERIES } from "@/data/demo-data";
import type { TouristSpot, VerificationCandidate } from "@/types";

interface DashboardChartsProps {
  spots: TouristSpot[];
  candidates: VerificationCandidate[];
}

export function DashboardCharts({ spots, candidates }: DashboardChartsProps) {
  const popularityData = React.useMemo(
    () =>
      [...spots]
        .filter((s) => s.verificationStatus === "Verified")
        .sort((a, b) => b.popularityScore - a.popularityScore)
        .slice(0, 6)
        .map((s) => ({
          name: s.name.length > 18 ? `${s.name.slice(0, 16)}…` : s.name,
          popularity: s.popularityScore,
          reviews: s.reviewCount,
        })),
    [spots]
  );

  const verificationStatsData = React.useMemo(() => {
    const counts = {
      "New / Review": candidates.filter(
        (c) => c.status === "New Candidate" || c.status === "Under Review"
      ).length,
      Approved: candidates.filter((c) => c.status === "Approved").length,
      Rejected: candidates.filter((c) => c.status === "Rejected").length,
      "Needs Evidence": candidates.filter(
        (c) => c.status === "Needs More Evidence"
      ).length,
      Merged: candidates.filter((c) => c.status === "Merged / Duplicate").length,
    };

    return [
      { name: "New / Review", value: counts["New / Review"], color: "#2563eb" },
      { name: "Approved", value: counts.Approved, color: "#059669" },
      { name: "Needs Evidence", value: counts["Needs Evidence"], color: "#d97706" },
      { name: "Rejected", value: counts.Rejected, color: "#dc2626" },
      { name: "Merged", value: counts.Merged, color: "#64748b" },
    ].filter((d) => d.value > 0);
  }, [candidates]);

  return (
    <div className="grid gap-5 lg:grid-cols-2">
      {/* User Registration Growth */}
      <Card>
        <CardHeader>
          <CardTitle>User Registration Growth (Sample)</CardTitle>
          <CardDescription>
            Cumulative registered mobile users vs planned journeys across Pakistan
          </CardDescription>
        </CardHeader>
        <CardContent className="h-[260px]">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={DEMO_ANALYTICS_SERIES.userGrowth}>
              <defs>
                <linearGradient id="userGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#2563eb" stopOpacity={0.28} />
                  <stop offset="95%" stopColor="#2563eb" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis dataKey="month" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip
                contentStyle={{
                  borderRadius: "8px",
                  border: "1px solid hsl(var(--border))",
                  backgroundColor: "hsl(var(--card))",
                  fontSize: "12px",
                }}
              />
              <Legend wrapperStyle={{ fontSize: "11px" }} />
              <Area
                type="monotone"
                dataKey="users"
                name="Registered Users"
                stroke="#2563eb"
                strokeWidth={2}
                fillOpacity={1}
                fill="url(#userGrad)"
              />
              <Area
                type="monotone"
                dataKey="journeys"
                name="Total Journeys"
                stroke="#059669"
                strokeWidth={2}
                fillOpacity={0.08}
                fill="#059669"
              />
            </AreaChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {/* Active vs Completed Journeys */}
      <Card>
        <CardHeader>
          <CardTitle>Active vs Completed Journeys (Sample)</CardTitle>
          <CardDescription>
            Monthly trip execution across northern and coastal corridors
          </CardDescription>
        </CardHeader>
        <CardContent className="h-[260px]">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={DEMO_ANALYTICS_SERIES.journeyBreakdown}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis dataKey="month" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip
                contentStyle={{
                  borderRadius: "8px",
                  border: "1px solid hsl(var(--border))",
                  backgroundColor: "hsl(var(--card))",
                  fontSize: "12px",
                }}
              />
              <Legend wrapperStyle={{ fontSize: "11px" }} />
              <Bar dataKey="active" name="Active" fill="#2563eb" radius={[4, 4, 0, 0]} />
              <Bar
                dataKey="completed"
                name="Completed"
                fill="#059669"
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {/* Tourist Spot Discoveries Over Time */}
      <Card>
        <CardHeader>
          <CardTitle>AI Spot Discoveries & Verification Throughput</CardTitle>
          <CardDescription>
            Weekly M1–M3 candidate ingestion compared with moderator outcomes
          </CardDescription>
        </CardHeader>
        <CardContent className="h-[260px]">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={DEMO_ANALYTICS_SERIES.discoveriesOverTime}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis dataKey="week" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip
                contentStyle={{
                  borderRadius: "8px",
                  border: "1px solid hsl(var(--border))",
                  backgroundColor: "hsl(var(--card))",
                  fontSize: "12px",
                }}
              />
              <Legend wrapperStyle={{ fontSize: "11px" }} />
              <Bar
                dataKey="aiDiscovered"
                name="AI Discovered"
                fill="#d97706"
                radius={[4, 4, 0, 0]}
              />
              <Bar
                dataKey="verified"
                name="Verified"
                fill="#059669"
                radius={[4, 4, 0, 0]}
              />
              <Bar
                dataKey="rejected"
                name="Rejected"
                fill="#dc2626"
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {/* Destination Popularity & Verification Split */}
      <div className="grid gap-5 sm:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm">Destination Popularity</CardTitle>
            <CardDescription>Top verified Pakistan spots (0–100)</CardDescription>
          </CardHeader>
          <CardContent className="h-[260px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={popularityData}
                layout="vertical"
                margin={{ left: 10, right: 12 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 10 }} />
                <YAxis
                  dataKey="name"
                  type="category"
                  width={98}
                  tick={{ fontSize: 10 }}
                />
                <Tooltip
                  contentStyle={{
                    borderRadius: "8px",
                    border: "1px solid hsl(var(--border))",
                    backgroundColor: "hsl(var(--card))",
                    fontSize: "11px",
                  }}
                />
                <Bar
                  dataKey="popularity"
                  name="Popularity Score"
                  fill="#0f203d"
                  radius={[0, 4, 4, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-sm">Verification Outcomes</CardTitle>
            <CardDescription>Live queue state breakdown</CardDescription>
          </CardHeader>
          <CardContent className="h-[260px]">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={verificationStatsData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="45%"
                  innerRadius={45}
                  outerRadius={74}
                  paddingAngle={3}
                >
                  {verificationStatsData.map((entry) => (
                    <Cell key={entry.name} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    borderRadius: "8px",
                    border: "1px solid hsl(var(--border))",
                    backgroundColor: "hsl(var(--card))",
                    fontSize: "11px",
                  }}
                />
                <Legend wrapperStyle={{ fontSize: "11px" }} />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
