"use client";

import * as React from "react";
import {
  Activity,
  AlertCircle,
  Cpu,
  Layers,
  Sparkles,
} from "lucide-react";
import { useAdminStore } from "@/components/providers/admin-store-provider";
import { PageHeader } from "@/components/shared/page-header";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { formatDateShort } from "@/lib/utils";

export default function AiMlMonitoringPage() {
  const { mlModels, candidates: allCandidates } = useAdminStore();

  const candidates = allCandidates.filter((c) => c.discoverySource === "AI Discovery");
  const totalDiscovered = candidates.length;
  const newest = [...candidates]
    .sort((a, b) => b.submittedAt.localeCompare(a.submittedAt))
    .slice(0, 5);
  const newCandidatesCount = candidates.filter(
    (c) => c.status === "New Candidate" || c.status === "Under Review"
  ).length;
  const approvedCount = candidates.filter((c) => c.status === "Approved").length;
  const rejectedCount = candidates.filter((c) => c.status === "Rejected").length;
  const avgConfidence =
    candidates.length > 0
      ? candidates.reduce((acc, c) => acc + c.aiConfidenceScore, 0) /
        candidates.length
      : 0;

  return (
    <div className="space-y-6">
      <PageHeader
        title="AI / ML Pipeline Monitoring"
        description="See which models are in use and what the discovery pipeline has found."
      />

      {/* What these numbers mean */}
      <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50/80 p-4 text-xs text-amber-950 dark:border-amber-900 dark:bg-amber-950/30 dark:text-amber-200">
        <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
        <div>
          <span className="font-semibold">About accuracy:</span> no model has
          been measured on field data yet, so no score is shown. M4 and M5 run
          inside the backend; the other models run in the discovery pipeline
          and fill the Verification Queue.
        </div>
      </div>

      {/* Top Discovery & Decision KPIs */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Total AI Discovered</p>
            <p className="mt-1 font-mono text-2xl font-bold">{totalDiscovered}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Pending / New</p>
            <p className="mt-1 font-mono text-2xl font-bold text-amber-600">
              {newCandidatesCount}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Avg M3 Confidence</p>
            <p className="mt-1 font-mono text-2xl font-bold text-blue-600">
              {(avgConfidence * 100).toFixed(1)}%
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Approved Candidates</p>
            <p className="mt-1 font-mono text-2xl font-bold text-emerald-600">
              {approvedCount}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Rejected Candidates</p>
            <p className="mt-1 font-mono text-2xl font-bold text-red-600">
              {rejectedCount}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Model Status Grid (M1, M2, Spatial Resolver, HDBSCAN, M3, M3b, M4, M5) */}
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {mlModels.map((model) => (
          <Card key={model.id} className="flex flex-col justify-between">
            <CardHeader className="pb-2">
              <div className="flex items-center justify-between gap-2">
                <Badge variant="info" className="font-mono">
                  {model.code}
                </Badge>
                <Badge
                  variant={model.status === "In use" ? "success" : "demo"}
                  className="font-mono text-[10px]"
                >
                  {model.status}
                </Badge>
              </div>
              <CardTitle className="pt-2 text-sm leading-snug">
                {model.name}
              </CardTitle>
              <CardDescription className="text-[11px] leading-relaxed">
                {model.purpose}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              <div className="flex items-center justify-between rounded-lg bg-muted/40 px-2.5 py-1.5">
                <span className="text-muted-foreground">Accuracy</span>
                <span className="text-right font-semibold">
                  {model.accuracy}
                </span>
              </div>
              <div className="flex items-center justify-between text-[11px] text-muted-foreground">
                <span>Version: {model.version}</span>
              </div>
              <div className="flex items-center justify-between border-t border-border/60 pt-2 text-[11px] text-muted-foreground">
                <span>Training data: {model.trainingData}</span>
                {model.trainedAt && <span>{formatDateShort(model.trainedAt)}</span>}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Newest candidates + rules used by the pipeline */}
      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm">
              <Activity className="h-4 w-4 text-accent" />
              Newest AI Candidates
            </CardTitle>
            <CardDescription>
              Latest places the discovery pipeline sent for checking
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2.5">
            {newest.length === 0 && (
              <p className="py-6 text-center text-xs text-muted-foreground">
                The pipeline has not sent any candidates yet.
              </p>
            )}
            {newest.map((c) => (
              <div
                key={c.id}
                className="flex items-center justify-between gap-2 rounded-xl border border-border p-3 text-xs"
              >
                <div>
                  <p className="font-semibold">{c.locationName}</p>
                  <p className="text-[11px] text-muted-foreground">
                    {formatDateShort(c.submittedAt)} · {c.status}
                  </p>
                </div>
                <span className="font-mono">
                  {(c.aiConfidenceScore * 100).toFixed(0)}%
                </span>
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm">
              <Cpu className="h-4 w-4 text-accent" />
              How the Models Are Used
            </CardTitle>
            <CardDescription>
              AI suggests, people decide, and the app shows the result
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 text-xs">
            <div className="rounded-xl border border-border bg-muted/30 p-3">
              <p className="flex items-center gap-1.5 font-semibold">
                <Layers className="h-3.5 w-3.5 text-accent" />
                Discovery
              </p>
              <p className="mt-1 text-[11px] text-muted-foreground">
                A candidate reaches travellers only after a moderator approves
                it in the Verification Queue.
              </p>
            </div>
            <div className="rounded-xl border border-border bg-muted/30 p-3">
              <p className="flex items-center gap-1.5 font-semibold">
                <Sparkles className="h-3.5 w-3.5 text-accent" />
                Trip planning
              </p>
              <p className="mt-1 text-[11px] text-muted-foreground">
                M4 and M5 give travel time and visit time to the planner. If a
                model file is missing, the planner uses a basic estimate.
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
