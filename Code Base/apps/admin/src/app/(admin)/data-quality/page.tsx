"use client";

import * as React from "react";
import {
  AlertTriangle,
  CheckCircle2,
  DatabaseZap,
  Edit3,
  ImageOff,
  MapPinOff,
} from "lucide-react";
import { useAdminStore } from "@/components/providers/admin-store-provider";
import { PageHeader } from "@/components/shared/page-header";
import { SpotFormDialog } from "@/components/spots/spot-form-dialog";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useToast } from "@/components/ui/toast";
import type { TouristSpotFormValues } from "@/schemas";
import type { TouristSpot } from "@/types";

interface QualityIssue {
  spot: TouristSpot;
  score: number;
  missingFields: string[];
}

function evaluateSpotQuality(spot: TouristSpot): QualityIssue {
  const checks: { label: string; ok: boolean }[] = [
    {
      label: "Valid Coordinates",
      ok: spot.latitude !== 0 && spot.longitude !== 0,
    },
    { label: "Image Gallery", ok: spot.images.length > 0 },
    {
      label: "Rich Description (≥25 chars)",
      ok: spot.description.trim().length >= 25,
    },
    { label: "Safety Tier", ok: Boolean(spot.safetyTier) },
    {
      label: "Seasonal Info",
      ok:
        Boolean(spot.bestVisitingSeason.trim()) &&
        Boolean(spot.seasonalRestrictions.trim()),
    },
    {
      label: "Travel / Visit Time",
      ok: spot.estimatedVisitMinutes > 0,
    },
    {
      label: "Accessibility Notes",
      ok: spot.accessibilityNotes.trim().length >= 5,
    },
    {
      label: "Verified Rating",
      ok: spot.verificationStatus === "Verified" && spot.averageRating > 0,
    },
  ];

  const passed = checks.filter((c) => c.ok).length;
  const missingFields = checks.filter((c) => !c.ok).map((c) => c.label);
  return {
    spot,
    score: Math.round((passed / checks.length) * 100),
    missingFields,
  };
}

export default function DataQualityPage() {
  const { spots, candidates, can, updateSpot } = useAdminStore();
  const { toast } = useToast();

  const [issueFilter, setIssueFilter] = React.useState("all");
  const [editingSpot, setEditingSpot] = React.useState<TouristSpot | null>(null);
  const [dialogOpen, setDialogOpen] = React.useState(false);

  const canManage = can("quality:manage");

  const qualityReports = React.useMemo(
    () => spots.map(evaluateSpotQuality).sort((a, b) => a.score - b.score),
    [spots]
  );

  const potentialDuplicates = React.useMemo(
    () =>
      candidates.filter(
        (c) =>
          c.duplicateSuggestions.length > 0 &&
          c.status !== "Merged / Duplicate"
      ),
    [candidates]
  );

  const completeCount = qualityReports.filter((r) => r.score === 100).length;
  const incompleteCount = qualityReports.length - completeCount;
  const missingCoordsCount = qualityReports.filter((r) =>
    r.missingFields.includes("Valid Coordinates")
  ).length;
  const missingImagesCount = qualityReports.filter((r) =>
    r.missingFields.includes("Image Gallery")
  ).length;

  const filteredReports = React.useMemo(() => {
    if (issueFilter === "all") return qualityReports;
    if (issueFilter === "incomplete")
      return qualityReports.filter((r) => r.score < 100);
    if (issueFilter === "complete")
      return qualityReports.filter((r) => r.score === 100);
    return qualityReports.filter((r) =>
      r.missingFields.includes(issueFilter)
    );
  }, [qualityReports, issueFilter]);

  const handleFixSave = (values: TouristSpotFormValues) => {
    if (!editingSpot) return;
    const images = values.imageUrl?.trim() ? [values.imageUrl.trim()] : [];
    updateSpot(editingSpot.id, {
      ...values,
      images: images.length > 0 ? images : editingSpot.images,
    });
    toast({
      title: "Destination data repaired",
      description: `${values.name} completeness score recalculated.`,
      variant: "success",
    });
    setEditingSpot(null);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Data Quality & Completeness Management"
        description="Continuously audit destination coordinates, images, safety tiers, seasonal advisories, and potential HDBSCAN duplicates."
      />

      {/* Quality Summary Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Total Records Checked</p>
            <p className="mt-1 font-mono text-2xl font-bold">{spots.length}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Complete (100%)</p>
            <p className="mt-1 font-mono text-2xl font-bold text-emerald-600">
              {completeCount}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Incomplete Records</p>
            <p className="mt-1 font-mono text-2xl font-bold text-amber-600">
              {incompleteCount}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Missing Coordinates</p>
            <p className="mt-1 font-mono text-2xl font-bold text-red-600">
              {missingCoordsCount}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Potential Duplicates</p>
            <p className="mt-1 font-mono text-2xl font-bold text-blue-600">
              {potentialDuplicates.length}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Filter Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Select value={issueFilter} onValueChange={setIssueFilter}>
          <SelectTrigger className="w-[260px]">
            <SelectValue placeholder="Filter by Quality Check" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Audited Destinations</SelectItem>
            <SelectItem value="incomplete">Incomplete (&lt;100%)</SelectItem>
            <SelectItem value="complete">100% Complete</SelectItem>
            <SelectItem value="Valid Coordinates">Missing Coordinates</SelectItem>
            <SelectItem value="Image Gallery">Missing Images</SelectItem>
            <SelectItem value="Rich Description (≥25 chars)">
              Incomplete Description
            </SelectItem>
            <SelectItem value="Seasonal Info">
              Missing Seasonal Info
            </SelectItem>
            <SelectItem value="Travel / Visit Time">
              Incomplete Travel Time
            </SelectItem>
          </SelectContent>
        </Select>

        <div className="flex items-center gap-3 text-xs text-muted-foreground">
          <span className="inline-flex items-center gap-1">
            <MapPinOff className="h-3.5 w-3.5 text-red-500" />
            {missingCoordsCount} missing coords
          </span>
          <span className="inline-flex items-center gap-1">
            <ImageOff className="h-3.5 w-3.5 text-amber-500" />
            {missingImagesCount} missing images
          </span>
        </div>
      </div>

      {/* Potential Duplicates Alert */}
      {potentialDuplicates.length > 0 && (
        <Card className="border-amber-200 bg-amber-50/50 dark:border-amber-900 dark:bg-amber-950/20">
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-sm">
              <AlertTriangle className="h-4 w-4 text-amber-600" />
              Potential Duplicate Candidates Flagged ({potentialDuplicates.length})
            </CardTitle>
            <CardDescription>
              Candidates overlapping existing verified destinations — resolve via
              Merge Duplicate in the Verification Queue.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-xs">
            {potentialDuplicates.map((c) => (
              <div
                key={c.id}
                className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border bg-card px-3 py-2"
              >
                <span className="font-semibold">{c.locationName}</span>
                <span className="font-mono text-[11px] text-muted-foreground">
                  Matches {c.duplicateSuggestions[0]?.name} (
                  {c.duplicateSuggestions[0]?.distanceMeters}m apart)
                </span>
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      {/* Completeness Score List */}
      <div className="space-y-3">
        {filteredReports.map(({ spot, score, missingFields }) => (
          <Card key={spot.id}>
            <CardContent className="flex flex-col gap-4 p-4 sm:flex-row sm:items-center sm:justify-between">
              <div className="min-w-0 flex-1 space-y-2">
                <div className="flex flex-wrap items-center gap-2">
                  <DatabaseZap className="h-4 w-4 text-accent" />
                  <span className="text-sm font-bold">{spot.name}</span>
                  <Badge
                    variant={
                      score === 100
                        ? "success"
                        : score >= 75
                          ? "warning"
                          : "danger"
                    }
                    className="font-mono"
                  >
                    {score}% Complete
                  </Badge>
                </div>

                {/* Progress Bar */}
                <div className="h-2 w-full max-w-md overflow-hidden rounded-full bg-muted">
                  <div
                    className={`h-full transition-all ${
                      score === 100
                        ? "bg-emerald-600"
                        : score >= 75
                          ? "bg-amber-500"
                          : "bg-red-600"
                    }`}
                    style={{ width: `${score}%` }}
                  />
                </div>

                {missingFields.length === 0 ? (
                  <p className="inline-flex items-center gap-1 text-xs text-emerald-700 dark:text-emerald-400">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    All 8 completeness criteria satisfied.
                  </p>
                ) : (
                  <div className="flex flex-wrap gap-1.5">
                    {missingFields.map((field) => (
                      <Badge key={field} variant="danger" className="text-[10px]">
                        Missing: {field}
                      </Badge>
                    ))}
                  </div>
                )}
              </div>

              {canManage && (
                <Button
                  variant={score < 100 ? "default" : "outline"}
                  size="sm"
                  onClick={() => {
                    setEditingSpot(spot);
                    setDialogOpen(true);
                  }}
                >
                  <Edit3 className="h-3.5 w-3.5" />
                  {score < 100 ? "Fix Record" : "Edit Record"}
                </Button>
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      <SpotFormDialog
        open={dialogOpen}
        onOpenChange={setDialogOpen}
        editingSpot={editingSpot}
        onSave={handleFixSave}
      />
    </div>
  );
}
