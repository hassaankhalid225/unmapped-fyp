"use client";

import * as React from "react";
import {
  Activity,
  AlertCircle,
  Cpu,
  Database,
  Layers,
  Sparkles,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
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
import { formatDateTime } from "@/lib/utils";

export default function AiMlMonitoringPage() {
  const { mlModels, mlRuns, candidates, spots } = useAdminStore();

  const totalDiscovered =
    spots.filter((s) => s.discoverySource !== "Manual Admin").length +
    candidates.length;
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

  const latencyChartData = mlModels.map((m) => ({
    code: m.code,
    latencyMs: m.avgLatencyMs,
    processed: m.processedToday,
  }));

  return (
    <div className="space-y-6">
      <PageHeader
        title="AI / ML Pipeline Monitoring"
        description="Monitor UNMAPPED's M1–M5 discovery, spatial clustering, credibility ranking, and mountain travel-time models."
      />

      {/* Explicit Disconnected / Sample Telemetry Banner */}
      <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50/80 p-4 text-xs text-amber-950 dark:border-amber-900 dark:bg-amber-950/30 dark:text-amber-200">
        <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
        <div>
          <span className="font-semibold">
            External AI/ML Service Status: Demo / Not Connected —
          </span>{" "}
          <code className="font-mono">AI_ML_SERVICE_URL</code> is not configured.
          All model versions, throughput counts, and evaluation metrics below
          are clearly labeled sample telemetry from the local prototype store.
          Model training and batch inference execute on the external Python ML
          service, not in the browser.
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
                <Badge variant="demo" className="font-mono text-[10px]">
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
                <span className="text-muted-foreground">{model.metricLabel}</span>
                <span className="font-mono font-semibold">
                  {model.sampleAccuracyOrMetric}
                </span>
              </div>
              <div className="flex items-center justify-between text-[11px] text-muted-foreground">
                <span>Version: {model.version}</span>
              </div>
              <div className="flex items-center justify-between border-t border-border/60 pt-2 text-[11px] text-muted-foreground">
                <span className="font-mono">
                  {model.avgLatencyMs}ms · {model.processedToday} items
                </span>
                <span>{formatDateTime(model.lastRunAt)}</span>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Latency Chart + Recent Pipeline Runs & Dataset Info */}
      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm">
              <Activity className="h-4 w-4 text-accent" />
              Sample Model Inference Latency (ms)
            </CardTitle>
            <CardDescription>
              Reference benchmark latency per pipeline stage (Demo Sample)
            </CardDescription>
          </CardHeader>
          <CardContent className="h-[260px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={latencyChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis dataKey="code" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip
                  contentStyle={{
                    borderRadius: "8px",
                    border: "1px solid hsl(var(--border))",
                    backgroundColor: "hsl(var(--card))",
                    fontSize: "12px",
                  }}
                />
                <Bar
                  dataKey="latencyMs"
                  name="Avg Latency (ms)"
                  fill="#2563eb"
                  radius={[4, 4, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm">
              <Cpu className="h-4 w-4 text-accent" />
              Recent Pipeline Runs &amp; Processing Logs
            </CardTitle>
            <CardDescription>
              Historical sample batch runs and warning diagnostics
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {mlRuns.map((run) => (
              <div
                key={run.id}
                className="rounded-xl border border-border p-3 text-xs"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold">{run.modelCode}</span>
                  <Badge
                    variant={
                      run.status.startsWith("Completed") ? "success" : "warning"
                    }
                    className="font-mono text-[10px]"
                  >
                    {run.status}
                  </Badge>
                </div>
                <p className="mt-1 text-[11px] text-muted-foreground">
                  Processed {run.itemsProcessed} items in {run.durationSeconds}s ·{" "}
                  {formatDateTime(run.startedAt)}
                </p>
                {run.errorMessage && (
                  <p className="mt-1.5 rounded bg-amber-50 px-2 py-1 text-[11px] text-amber-800 dark:bg-amber-950/40 dark:text-amber-200">
                    Warning: {run.errorMessage}
                  </p>
                )}
              </div>
            ))}

            <div className="grid grid-cols-2 gap-3 rounded-xl border border-border bg-muted/30 p-3 text-xs">
              <div>
                <div className="flex items-center gap-1.5 font-semibold">
                  <Database className="h-3.5 w-3.5 text-accent" />
                  Training Corpus (Ref)
                </div>
                <p className="mt-1 text-[11px] text-muted-foreground">
                  PK-TopoGazetteer v2 + 14.2k labeled Roman-Urdu/English captions
                </p>
              </div>
              <div>
                <div className="flex items-center gap-1.5 font-semibold">
                  <Layers className="h-3.5 w-3.5 text-accent" />
                  Clustering Threshold
                </div>
                <p className="mt-1 text-[11px] text-muted-foreground">
                  HDBSCAN ε = 200m spatial merge window · min_samples = 2
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2 text-[11px] text-muted-foreground">
              <Sparkles className="h-3.5 w-3.5 text-accent" />
              Connect <code className="font-mono">AI_ML_SERVICE_URL</code> in{" "}
              <code className="font-mono">.env.local</code> to stream live MLflow /
              FastAPI metrics.
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
