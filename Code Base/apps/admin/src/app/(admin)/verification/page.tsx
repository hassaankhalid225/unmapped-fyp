"use client";

import * as React from "react";
import {
  AlertCircle,
  CheckCircle2,
  Compass,
  ExternalLink,
  GitMerge,
  History,
  Layers,
  MapPin,
  Search,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  UserCheck,
  XCircle,
} from "lucide-react";
import { InteractiveMap } from "@/components/maps/interactive-map";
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
import { Checkbox } from "@/components/ui/checkbox";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { useToast } from "@/components/ui/toast";
import { formatCoords, formatDateTime, formatRelativeTime } from "@/lib/utils";
import type { CandidateStatus, SafetyTier } from "@/types";

const STATUS_FILTERS: ("All" | CandidateStatus)[] = [
  "All",
  "New Candidate",
  "Under Review",
  "Needs More Evidence",
  "Approved",
  "Rejected",
  "Merged / Duplicate",
];

function statusBadgeVariant(status: CandidateStatus) {
  switch (status) {
    case "Approved":
      return "success" as const;
    case "Rejected":
      return "danger" as const;
    case "Needs More Evidence":
      return "warning" as const;
    case "Merged / Duplicate":
      return "secondary" as const;
    default:
      return "info" as const;
  }
}

export default function VerificationQueuePage() {
  const {
    candidates,
    spots,
    adminAccounts,
    can,
    updateCandidateChecklist,
    assignCandidateModerator,
    approveCandidate,
    rejectCandidate,
    requestCandidateEvidence,
    mergeCandidateDuplicate,
  } = useAdminStore();
  const { toast } = useToast();

  const [statusFilter, setStatusFilter] = React.useState<"All" | CandidateStatus>("All");
  const [search, setSearch] = React.useState("");
  const [selectedId, setSelectedId] = React.useState<string>(candidates[0]?.id ?? "");

  const [rejectDialogOpen, setRejectDialogOpen] = React.useState(false);
  const [rejectionReason, setRejectionReason] = React.useState("");
  const [evidenceDialogOpen, setEvidenceDialogOpen] = React.useState(false);
  const [evidenceNote, setEvidenceNote] = React.useState("");
  const [mergeDialogOpen, setMergeDialogOpen] = React.useState(false);
  const [mergeTargetSpotId, setMergeTargetSpotId] = React.useState("");

  const canDecide = can("verification:decide");

  const filteredCandidates = React.useMemo(() => {
    const q = search.trim().toLowerCase();
    return candidates.filter((c) => {
      if (statusFilter !== "All" && c.status !== statusFilter) return false;
      if (
        q &&
        !c.locationName.toLowerCase().includes(q) &&
        !c.region.toLowerCase().includes(q) &&
        !c.discoverySource.toLowerCase().includes(q)
      ) {
        return false;
      }
      return true;
    });
  }, [candidates, statusFilter, search]);

  const activeCandidate =
    candidates.find((c) => c.id === selectedId) ?? filteredCandidates[0] ?? null;

  const checklistCompleteCount = activeCandidate
    ? [
        activeCandidate.checklist.dualSourceConfirmed,
        activeCandidate.checklist.satellitePinpointed,
        Boolean(activeCandidate.checklist.safetyTierAssigned),
        activeCandidate.checklist.seasonalAccessibilityVerified,
        activeCandidate.checklist.landRightsAndSafetyConfirmed,
      ].filter(Boolean).length
    : 0;

  const handleApprove = () => {
    if (!activeCandidate) return;
    const res = approveCandidate(activeCandidate.id);
    if (!res.ok) {
      toast({
        title: "Checklist incomplete",
        description: res.error,
        variant: "error",
      });
      return;
    }
    toast({
      title: "Candidate approved & published",
      description: `${activeCandidate.locationName} is now a verified public destination.`,
      variant: "success",
    });
  };

  const handleReject = (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeCandidate) return;
    const res = rejectCandidate(activeCandidate.id, rejectionReason);
    if (!res.ok) {
      toast({
        title: "Rejection reason required",
        description: res.error,
        variant: "error",
      });
      return;
    }
    toast({
      title: "Candidate rejected",
      description: `${activeCandidate.locationName} rejected and logged.`,
      variant: "warning",
    });
    setRejectionReason("");
    setRejectDialogOpen(false);
  };

  const handleRequestEvidence = (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeCandidate) return;
    requestCandidateEvidence(activeCandidate.id, evidenceNote);
    toast({
      title: "Marked as Needs More Evidence",
      description: `Evidence request recorded for ${activeCandidate.locationName}.`,
      variant: "info" as never,
    });
    setEvidenceNote("");
    setEvidenceDialogOpen(false);
  };

  const handleMerge = (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeCandidate || !mergeTargetSpotId) return;
    mergeCandidateDuplicate(activeCandidate.id, mergeTargetSpotId);
    toast({
      title: "Candidate merged as duplicate",
      description: `Linked ${activeCandidate.locationName} into existing verified destination.`,
      variant: "success",
    });
    setMergeDialogOpen(false);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="AI Discovery Verification Queue"
        description="People check every place found by AI or sent by a traveller before the app shows it."
      />

      {/* Status Filter Pills + Search */}
      <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
        <div className="flex flex-wrap gap-1.5">
          {STATUS_FILTERS.map((st) => {
            const count =
              st === "All"
                ? candidates.length
                : candidates.filter((c) => c.status === st).length;
            const active = statusFilter === st;
            return (
              <button
                key={st}
                type="button"
                onClick={() => setStatusFilter(st)}
                className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium transition-colors ${
                  active
                    ? "border-primary bg-primary text-primary-foreground"
                    : "border-border bg-card text-muted-foreground hover:bg-secondary hover:text-foreground"
                }`}
              >
                <span>{st}</span>
                <span className="font-mono text-[10px] opacity-80">{count}</span>
              </button>
            );
          })}
        </div>

        <div className="relative w-full lg:w-72">
          <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
          <Input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filter candidates or regions…"
            className="pl-8"
          />
        </div>
      </div>

      {/* Master-Detail Queue Workspace */}
      <div className="grid gap-6 xl:grid-cols-[360px_1fr]">
        {/* Left Queue List */}
        <Card className="h-fit">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm">
              Queue ({filteredCandidates.length})
            </CardTitle>
            <CardDescription>
              Select a candidate to inspect evidence &amp; run the 5-point check
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2.5">
            {filteredCandidates.length === 0 ? (
              <p className="py-8 text-center text-xs text-muted-foreground">
                No candidates match the selected filter.
              </p>
            ) : (
              filteredCandidates.map((cand) => {
                const isSelected = activeCandidate?.id === cand.id;
                return (
                  <button
                    key={cand.id}
                    type="button"
                    onClick={() => setSelectedId(cand.id)}
                    className={`w-full rounded-xl border p-3.5 text-left transition-all ${
                      isSelected
                        ? "border-accent bg-accent/5 ring-1 ring-accent"
                        : "border-border bg-card hover:bg-muted/40"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <span className="text-xs font-bold leading-snug text-foreground">
                        {cand.locationName}
                      </span>
                      <Badge variant={statusBadgeVariant(cand.status)} className="shrink-0">
                        {cand.status}
                      </Badge>
                    </div>
                    <p className="mt-1 text-[11px] text-muted-foreground">
                      {cand.city}, {cand.region} · {cand.discoverySource}
                    </p>
                    <div className="mt-2.5 flex items-center justify-between text-[11px]">
                      <span className="inline-flex items-center gap-1 font-mono font-medium text-accent">
                        <Sparkles className="h-3 w-3" />
                        {cand.discoverySource === "Community Submission"
                          ? "From a traveller"
                          : `${(cand.aiConfidenceScore * 100).toFixed(0)}% AI conf.`}
                      </span>
                      <span className="text-muted-foreground">
                        {cand.assignedModeratorName ?? "Unassigned"} ·{" "}
                        {formatRelativeTime(cand.submittedAt)}
                      </span>
                    </div>
                  </button>
                );
              })
            )}
          </CardContent>
        </Card>

        {/* Right Detailed Review Workspace */}
        {activeCandidate ? (
          <div className="space-y-5">
            {/* State Machine & Top Summary */}
            <Card>
              <CardHeader className="gap-3 border-b border-border/70 pb-4">
                <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <h2 className="text-lg font-bold tracking-tight">
                        {activeCandidate.locationName}
                      </h2>
                      <Badge variant={statusBadgeVariant(activeCandidate.status)}>
                        {activeCandidate.status}
                      </Badge>
                    </div>
                    <p className="mt-1 text-xs text-muted-foreground">
                      {activeCandidate.city}, {activeCandidate.region} · Category:{" "}
                      <span className="font-medium text-foreground">
                        {activeCandidate.category}
                      </span>{" "}
                      · Submitted {formatDateTime(activeCandidate.submittedAt)}
                    </p>
                  </div>

                  {/* Moderator Assignment */}
                  <div className="flex items-center gap-2">
                    <UserCheck className="h-4 w-4 text-muted-foreground" />
                    <Select
                      value={activeCandidate.assignedModeratorId ?? ""}
                      disabled={!canDecide}
                      onValueChange={(modId) => {
                        const mod = adminAccounts.find((a) => a.id === modId);
                        if (mod) {
                          assignCandidateModerator(
                            activeCandidate.id,
                            mod.id,
                            mod.name
                          );
                          toast({
                            title: "Moderator assigned",
                            description: `${activeCandidate.locationName} assigned to ${mod.name}.`,
                            variant: "success",
                          });
                        }
                      }}
                    >
                      <SelectTrigger className="h-8 w-[180px] text-xs">
                        <SelectValue placeholder="Assign moderator" />
                      </SelectTrigger>
                      <SelectContent>
                        {adminAccounts.map((acc) => (
                          <SelectItem key={acc.id} value={acc.id}>
                            {acc.name} ({acc.role})
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                {/* State Machine Stepper */}
                <div className="grid grid-cols-3 gap-2 pt-2 text-[11px]">
                  <div className="rounded-lg border border-blue-200 bg-blue-50/70 px-3 py-1.5 font-medium text-blue-800 dark:border-blue-900 dark:bg-blue-950/40 dark:text-blue-200">
                    1. New Candidate
                  </div>
                  <div
                    className={`rounded-lg border px-3 py-1.5 font-medium ${
                      activeCandidate.status !== "New Candidate"
                        ? "border-amber-200 bg-amber-50/70 text-amber-800 dark:border-amber-900 dark:bg-amber-950/40 dark:text-amber-200"
                        : "border-border bg-muted/40 text-muted-foreground"
                    }`}
                  >
                    2. Moderation Review
                  </div>
                  <div
                    className={`rounded-lg border px-3 py-1.5 font-medium ${
                      activeCandidate.status === "Approved"
                        ? "border-emerald-200 bg-emerald-50 text-emerald-800 dark:border-emerald-900 dark:bg-emerald-950/40 dark:text-emerald-200"
                        : activeCandidate.status === "Rejected"
                          ? "border-red-200 bg-red-50 text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-200"
                          : activeCandidate.status === "Merged / Duplicate"
                            ? "border-slate-300 bg-slate-100 text-slate-800 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                            : "border-border bg-muted/40 text-muted-foreground"
                    }`}
                  >
                    3.{" "}
                    {activeCandidate.status === "Approved" ||
                    activeCandidate.status === "Rejected" ||
                    activeCandidate.status === "Merged / Duplicate"
                      ? activeCandidate.status
                      : "Pending Outcome"}
                  </div>
                </div>
              </CardHeader>

              <CardContent className="grid gap-5 pt-5 lg:grid-cols-2">
                {/* Left Column: AI Description, Coordinates, Sources, Nearby & Duplicates */}
                <div className="space-y-4">
                  <div className="rounded-xl border border-border bg-muted/25 p-3.5">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-semibold">
                        Description
                      </span>
                      <Badge variant="info" className="font-mono">
                        {activeCandidate.discoverySource === "Community Submission"
                          ? "No AI score"
                          : `M3 Credibility: ${(activeCandidate.aiConfidenceScore * 100).toFixed(0)}%`}
                      </Badge>
                    </div>
                    <p className="mt-2 text-xs leading-relaxed text-muted-foreground">
                      {activeCandidate.aiGeneratedDescription}
                    </p>
                    <div className="mt-3 flex flex-wrap items-center gap-3 font-mono text-[11px] text-foreground">
                      <span className="inline-flex items-center gap-1">
                        <MapPin className="h-3.5 w-3.5 text-accent" />
                        {formatCoords(
                          activeCandidate.latitude,
                          activeCandidate.longitude
                        )}
                      </span>
                      <span className="text-muted-foreground">
                        Source: {activeCandidate.discoverySource}
                      </span>
                    </div>
                  </div>

                  {/* Source Evidence & Social Media References */}
                  <div className="space-y-2">
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                      Original Source Evidence ({activeCandidate.sourceReferences.length})
                    </h3>
                    {activeCandidate.sourceReferences.map((src) => (
                      <div
                        key={src.id}
                        className="rounded-lg border border-border p-3 text-xs"
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-semibold">
                            {src.platform} · {src.authorHandle}
                          </span>
                          {src.url && (
                            <a
                              href={src.url}
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-center gap-1 text-[11px] font-medium text-accent hover:underline"
                            >
                              Source Link
                              <ExternalLink className="h-3 w-3" />
                            </a>
                          )}
                        </div>
                        <p className="mt-1 text-muted-foreground">{src.snippet}</p>
                      </div>
                    ))}
                  </div>

                  {/* Nearby Known Destinations & Duplicate Suggestions */}
                  <div className="grid gap-3 sm:grid-cols-2">
                    <div className="rounded-xl border border-border p-3">
                      <div className="flex items-center gap-1.5 text-xs font-semibold">
                        <Compass className="h-3.5 w-3.5 text-emerald-600" />
                        Nearby Known Spots
                      </div>
                      {activeCandidate.nearbyKnownDestinations.length === 0 ? (
                        <p className="mt-2 text-[11px] text-muted-foreground">
                          No registered spots within 50 km.
                        </p>
                      ) : (
                        <ul className="mt-2 space-y-1.5 text-xs">
                          {activeCandidate.nearbyKnownDestinations.map((n) => (
                            <li
                              key={n.id}
                              className="flex items-center justify-between gap-2"
                            >
                              <span className="truncate">{n.name}</span>
                              <span className="font-mono text-[11px] text-muted-foreground">
                                {n.distanceKm} km
                              </span>
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>

                    <div className="rounded-xl border border-border p-3">
                      <div className="flex items-center gap-1.5 text-xs font-semibold">
                        <Layers className="h-3.5 w-3.5 text-amber-600" />
                        Duplicate Suggestions
                      </div>
                      {activeCandidate.duplicateSuggestions.length === 0 ? (
                        <p className="mt-2 text-[11px] text-muted-foreground">
                          No similar spot close by.
                        </p>
                      ) : (
                        <ul className="mt-2 space-y-1.5 text-xs">
                          {activeCandidate.duplicateSuggestions.map((d) => (
                            <li
                              key={d.id}
                              className="rounded-md bg-amber-50 p-2 dark:bg-amber-950/30"
                            >
                              <div className="font-semibold">{d.name}</div>
                              <div className="font-mono text-[10px] text-amber-800 dark:text-amber-300">
                                {(d.similarityScore * 100).toFixed(0)}% match ·{" "}
                                {d.distanceMeters}m apart
                              </div>
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  </div>
                </div>

                {/* Right Column: Satellite View + Five-Point Verification Checklist */}
                <div className="space-y-4">
                  <InteractiveMap
                    key={activeCandidate.id}
                    center={[activeCandidate.latitude, activeCandidate.longitude]}
                    zoom={13}
                    defaultTileMode="satellite"
                    heightClassName="h-[240px]"
                    showLegend={false}
                    markers={[
                      {
                        id: activeCandidate.id,
                        lat: activeCandidate.latitude,
                        lng: activeCandidate.longitude,
                        title: activeCandidate.locationName,
                        subtitle: "Extracted AI Coordinate (200m target buffer)",
                        kind: "candidate",
                        radiusMeters: 200,
                      },
                    ]}
                  />

                  {/* Five-Point Verification Checklist */}
                  <div className="rounded-xl border border-border bg-card p-4">
                    <div className="flex items-center justify-between border-b border-border/70 pb-3">
                      <div>
                        <h3 className="text-sm font-bold">
                          Five-Point Verification Checklist
                        </h3>
                        <p className="text-[11px] text-muted-foreground">
                          All 5 items required before public spot promotion
                        </p>
                      </div>
                      <Badge
                        variant={checklistCompleteCount === 5 ? "success" : "warning"}
                        className="font-mono"
                      >
                        {checklistCompleteCount}/5 Ready
                      </Badge>
                    </div>

                    <div className="mt-3.5 space-y-3.5 text-xs">
                      {/* 1. Dual-Source Confirmation */}
                      <div className="space-y-1.5 rounded-lg border border-border/70 p-2.5">
                        <div className="flex items-start gap-2">
                          <Checkbox
                            id="chk-dual"
                            disabled={!canDecide}
                            checked={activeCandidate.checklist.dualSourceConfirmed}
                            onCheckedChange={(checked) =>
                              updateCandidateChecklist(activeCandidate.id, {
                                ...activeCandidate.checklist,
                                dualSourceConfirmed: Boolean(checked),
                              })
                            }
                          />
                          <Label htmlFor="chk-dual" className="cursor-pointer leading-snug">
                            1. Dual-Source Confirmation (2+ independent posts OR 1 local guide field confirmation)
                          </Label>
                        </div>
                        <Input
                          disabled={!canDecide}
                          value={activeCandidate.checklist.dualSourceNote}
                          onChange={(e) =>
                            updateCandidateChecklist(activeCandidate.id, {
                              ...activeCandidate.checklist,
                              dualSourceNote: e.target.value,
                            })
                          }
                          placeholder="Source confirmation notes…"
                          className="h-7 text-xs"
                        />
                      </div>

                      {/* 2. Satellite Pinpoint */}
                      <div className="space-y-1.5 rounded-lg border border-border/70 p-2.5">
                        <div className="flex items-start gap-2">
                          <Checkbox
                            id="chk-sat"
                            disabled={!canDecide}
                            checked={activeCandidate.checklist.satellitePinpointed}
                            onCheckedChange={(checked) =>
                              updateCandidateChecklist(activeCandidate.id, {
                                ...activeCandidate.checklist,
                                satellitePinpointed: Boolean(checked),
                              })
                            }
                          />
                          <Label htmlFor="chk-sat" className="cursor-pointer leading-snug">
                            2. Satellite Pinpoint (plausible terrain verified within 200m target)
                          </Label>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className="text-[11px] text-muted-foreground">
                            Estimated spatial offset (m):
                          </span>
                          <Input
                            type="number"
                            disabled={!canDecide}
                            value={activeCandidate.checklist.satelliteOffsetMeters ?? ""}
                            onChange={(e) =>
                              updateCandidateChecklist(activeCandidate.id, {
                                ...activeCandidate.checklist,
                                satelliteOffsetMeters: Number(e.target.value) || 0,
                              })
                            }
                            className="h-7 w-24 font-mono text-xs"
                          />
                        </div>
                      </div>

                      {/* 3. Safety Tier Assignment */}
                      <div className="space-y-1.5 rounded-lg border border-border/70 p-2.5">
                        <Label className="block">
                          3. Safety Tier Assignment (A / B / C) &amp; Justification
                        </Label>
                        <div className="grid gap-2 sm:grid-cols-[150px_1fr]">
                          <Select
                            disabled={!canDecide}
                            value={activeCandidate.checklist.safetyTierAssigned ?? ""}
                            onValueChange={(tier) =>
                              updateCandidateChecklist(activeCandidate.id, {
                                ...activeCandidate.checklist,
                                safetyTierAssigned: tier as SafetyTier,
                              })
                            }
                          >
                            <SelectTrigger className="h-8 text-xs">
                              <SelectValue placeholder="Select Tier" />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="A">Tier A (Standard)</SelectItem>
                              <SelectItem value="B">Tier B (Moderate)</SelectItem>
                              <SelectItem value="C">Tier C (High Risk)</SelectItem>
                            </SelectContent>
                          </Select>
                          <Input
                            disabled={!canDecide}
                            value={activeCandidate.checklist.safetyTierReason}
                            onChange={(e) =>
                              updateCandidateChecklist(activeCandidate.id, {
                                ...activeCandidate.checklist,
                                safetyTierReason: e.target.value,
                              })
                            }
                            placeholder="Reason for assigned tier…"
                            className="h-8 text-xs"
                          />
                        </div>
                      </div>

                      {/* 4. Seasonal Accessibility */}
                      <div className="space-y-1.5 rounded-lg border border-border/70 p-2.5">
                        <div className="flex items-start gap-2">
                          <Checkbox
                            id="chk-season"
                            disabled={!canDecide}
                            checked={activeCandidate.checklist.seasonalAccessibilityVerified}
                            onCheckedChange={(checked) =>
                              updateCandidateChecklist(activeCandidate.id, {
                                ...activeCandidate.checklist,
                                seasonalAccessibilityVerified: Boolean(checked),
                              })
                            }
                          />
                          <Label htmlFor="chk-season" className="cursor-pointer leading-snug">
                            4. Seasonal Accessibility &amp; Winter/Monsoon Restrictions Verified
                          </Label>
                        </div>
                        <Input
                          disabled={!canDecide}
                          value={activeCandidate.checklist.seasonalRestrictionNote}
                          onChange={(e) =>
                            updateCandidateChecklist(activeCandidate.id, {
                              ...activeCandidate.checklist,
                              seasonalRestrictionNote: e.target.value,
                            })
                          }
                          placeholder="e.g., Open June–September; closed in winter snow"
                          className="h-7 text-xs"
                        />
                      </div>

                      {/* 5. Land Rights & Safety */}
                      <div className="space-y-1.5 rounded-lg border border-border/70 p-2.5">
                        <div className="flex items-start gap-2">
                          <Checkbox
                            id="chk-land"
                            disabled={!canDecide}
                            checked={activeCandidate.checklist.landRightsAndSafetyConfirmed}
                            onCheckedChange={(checked) =>
                              updateCandidateChecklist(activeCandidate.id, {
                                ...activeCandidate.checklist,
                                landRightsAndSafetyConfirmed: Boolean(checked),
                              })
                            }
                          />
                          <Label htmlFor="chk-land" className="cursor-pointer leading-snug">
                            5. Land Rights &amp; Safety (not restricted military land, private farmland, or unsafe cliff)
                          </Label>
                        </div>
                        <Input
                          disabled={!canDecide}
                          value={activeCandidate.checklist.landRightsNote}
                          onChange={(e) =>
                            updateCandidateChecklist(activeCandidate.id, {
                              ...activeCandidate.checklist,
                              landRightsNote: e.target.value,
                            })
                          }
                          placeholder="Land access & terrain clearance notes…"
                          className="h-7 text-xs"
                        />
                      </div>
                    </div>

                    {/* Action Bar */}
                    {canDecide && (
                      <div className="mt-4 flex flex-wrap gap-2 border-t border-border/70 pt-4">
                        <Button
                          variant="success"
                          size="sm"
                          onClick={handleApprove}
                          disabled={activeCandidate.status === "Approved"}
                        >
                          <CheckCircle2 className="h-4 w-4" />
                          Approve Candidate
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => setEvidenceDialogOpen(true)}
                        >
                          <AlertCircle className="h-4 w-4" />
                          Request Evidence
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => {
                            setMergeTargetSpotId(
                              activeCandidate.duplicateSuggestions[0]?.id ??
                                spots[0]?.id ??
                                ""
                            );
                            setMergeDialogOpen(true);
                          }}
                        >
                          <GitMerge className="h-4 w-4" />
                          Merge Duplicate
                        </Button>
                        <Button
                          variant="destructive"
                          size="sm"
                          onClick={() => setRejectDialogOpen(true)}
                        >
                          <XCircle className="h-4 w-4" />
                          Reject
                        </Button>
                      </div>
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Rejection Notice + Review History */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="flex items-center gap-2 text-sm">
                  <History className="h-4 w-4 text-muted-foreground" />
                  Candidate Review History
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {activeCandidate.rejectionReason && (
                  <div className="flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-200">
                    <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" />
                    <div>
                      <span className="font-semibold">Rejection Reason:</span>{" "}
                      {activeCandidate.rejectionReason}
                    </div>
                  </div>
                )}

                <div className="space-y-2">
                  {activeCandidate.reviewHistory.map((item) => (
                    <div
                      key={item.id}
                      className="flex flex-col gap-0.5 rounded-lg border border-border/60 bg-muted/20 px-3 py-2 text-xs sm:flex-row sm:items-center sm:justify-between"
                    >
                      <div>
                        <span className="font-semibold">{item.action}</span> —{" "}
                        <span className="text-muted-foreground">{item.note}</span>
                      </div>
                      <span className="shrink-0 font-mono text-[10px] text-muted-foreground">
                        {item.actorName} · {formatDateTime(item.timestamp)}
                      </span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        ) : null}
      </div>

      {/* Reject Reason Dialog */}
      <Dialog open={rejectDialogOpen} onOpenChange={setRejectDialogOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Reject Candidate Location</DialogTitle>
            <DialogDescription>
              Provide a clear moderation reason (minimum 8 characters). This is
              permanently recorded in the audit log.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleReject} className="space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="reject-reason">Rejection Reason *</Label>
              <Textarea
                id="reject-reason"
                required
                rows={3}
                value={rejectionReason}
                onChange={(e) => setRejectionReason(e.target.value)}
                placeholder="e.g., Coordinates fall inside restricted area or unsafe cliff edge without guardrails."
              />
            </div>
            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setRejectDialogOpen(false)}
              >
                Cancel
              </Button>
              <Button type="submit" variant="destructive">
                Confirm Rejection
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Request More Evidence Dialog */}
      <Dialog open={evidenceDialogOpen} onOpenChange={setEvidenceDialogOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Request Additional Evidence</DialogTitle>
            <DialogDescription>
              Move candidate to &ldquo;Needs More Evidence&rdquo; until a second
              independent source or local guide confirmation arrives.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleRequestEvidence} className="space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="evidence-note">Moderator Note</Label>
              <Textarea
                id="evidence-note"
                rows={3}
                value={evidenceNote}
                onChange={(e) => setEvidenceNote(e.target.value)}
                placeholder="Specify missing source or coordinate clarification needed…"
              />
            </div>
            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setEvidenceDialogOpen(false)}
              >
                Cancel
              </Button>
              <Button type="submit">Update Status</Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Merge Duplicate Dialog */}
      <Dialog open={mergeDialogOpen} onOpenChange={setMergeDialogOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Merge Duplicate Candidate</DialogTitle>
            <DialogDescription>
              Link this candidate into an existing verified UNMAPPED tourist spot.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleMerge} className="space-y-4">
            <div className="space-y-1.5">
              <Label>Target Verified Spot</Label>
              <Select
                value={mergeTargetSpotId}
                onValueChange={setMergeTargetSpotId}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Choose verified spot" />
                </SelectTrigger>
                <SelectContent>
                  {spots
                    .filter((s) => s.verificationStatus === "Verified")
                    .map((s) => (
                      <SelectItem key={s.id} value={s.id}>
                        {s.name} ({s.city})
                      </SelectItem>
                    ))}
                </SelectContent>
              </Select>
            </div>
            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setMergeDialogOpen(false)}
              >
                Cancel
              </Button>
              <Button type="submit">Merge Duplicate</Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
}
