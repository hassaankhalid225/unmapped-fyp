"use client";

import * as React from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import {
  AlertTriangle,
  BellRing,
  CheckCircle2,
  PauseCircle,
  PlayCircle,
  Plus,
  Radio,
  ShieldAlert,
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
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import { useToast } from "@/components/ui/toast";
import {
  HAZARD_SEVERITIES,
  HAZARD_TYPES,
  PAKISTAN_REGIONS,
} from "@/lib/constants";
import { formatCoords, formatDateTime } from "@/lib/utils";
import { hazardSchema, type HazardFormValues } from "@/schemas";
import type { HazardRecord, HazardSeverity } from "@/types";

function severityVariant(sev: HazardSeverity) {
  switch (sev) {
    case "Critical":
    case "High":
      return "danger" as const;
    case "Medium":
      return "warning" as const;
    default:
      return "info" as const;
  }
}

export default function SafetyAndHazardsPage() {
  const {
    hazards,
    routes,
    settings,
    can,
    publishHazard,
    setHazardStatus,
  } = useAdminStore();
  const { toast } = useToast();

  const [severityFilter, setSeverityFilter] = React.useState("all");
  const [regionFilter, setRegionFilter] = React.useState("all");
  const [dispatcherOpen, setDispatcherOpen] = React.useState(false);
  const [selectedHazard, setSelectedHazard] = React.useState<HazardRecord | null>(
    hazards[0] ?? null
  );

  const canPublish = can("hazards:publish");

  const {
    register,
    handleSubmit,
    reset,
    setValue,
    watch,
    formState: { errors },
  } = useForm<HazardFormValues>({
    resolver: zodResolver(hazardSchema),
    defaultValues: {
      title: "",
      type: "Landslide",
      description: "",
      affectedLocation: "",
      region: "Khyber Pakhtunkhwa",
      latitude: 35.1462,
      longitude: 74.0472,
      affectedRoute: routes[0]?.name ?? "Sargodha → Naran Alpine Corridor",
      severity: "High",
      expiresInHours: 48,
      reportingSource: "NHA / Tourist Police",
      alertMessageForMobile: "",
    },
  });

  const filteredHazards = React.useMemo(() => {
    return hazards.filter((h) => {
      if (severityFilter !== "all" && h.severity !== severityFilter) return false;
      if (regionFilter !== "all" && h.region !== regionFilter) return false;
      return true;
    });
  }, [hazards, severityFilter, regionFilter]);

  const activeHazards = filteredHazards.filter(
    (h) => h.status === "Active" || h.status === "Disabled"
  );
  const historyHazards = filteredHazards.filter(
    (h) => h.status === "Resolved" || h.status === "Expired"
  );

  const onDispatch = (values: HazardFormValues) => {
    const expiresAt = new Date(
      Date.now() + values.expiresInHours * 3600 * 1000
    ).toISOString();

    const created = publishHazard({
      title: values.title,
      type: values.type,
      description: values.description,
      affectedLocation: values.affectedLocation,
      region: values.region,
      latitude: values.latitude,
      longitude: values.longitude,
      affectedRoute: values.affectedRoute,
      severity: values.severity,
      expiresAt,
      reportingSource: values.reportingSource,
      alertMessageForMobile: values.alertMessageForMobile,
    });

    setSelectedHazard(created);
    setDispatcherOpen(false);
    reset();
    toast({
      title: "Hazard alert published (Demo)",
      description: `${created.impactedPlannedStops.length} nearby stop(s) evaluated under ${settings.spatialEvictionRadiusMeters}m spatial rule.`,
      variant: "warning",
    });
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Safety & Hazard Management"
        description="Dispatch real-time road closures, landslides, and weather hazards with non-destructive PostGIS 300m spatial impact previews."
        actions={
          canPublish ? (
            <Button variant="destructive" onClick={() => setDispatcherOpen(true)}>
              <Plus className="h-4 w-4" />
              Publish Safety Alert
            </Button>
          ) : undefined
        }
      />

      {/* PostGIS Spatial Safety Rule Notice */}
      <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50/70 p-4 text-xs text-amber-950 dark:border-amber-900 dark:bg-amber-950/30 dark:text-amber-200">
        <Radio className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
        <div>
          <span className="font-semibold">
            PostGIS Spatial Safety Rule ({settings.spatialEvictionRadiusMeters}m
            Radius):
          </span>{" "}
          Planned tourist stops within {settings.spatialEvictionRadiusMeters}{" "}
          meters of an active hazard are flagged for eviction and itinerary
          replanning by the backend PostGIS spatial service. The Admin Panel
          displays impacted stops and prepares mobile alerts without performing
          destructive frontend itinerary mutations.
        </div>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-3">
        <Select value={severityFilter} onValueChange={setSeverityFilter}>
          <SelectTrigger className="w-[180px]">
            <SelectValue placeholder="Filter Severity" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Severities</SelectItem>
            {HAZARD_SEVERITIES.map((s) => (
              <SelectItem key={s} value={s}>
                {s}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Select value={regionFilter} onValueChange={setRegionFilter}>
          <SelectTrigger className="w-[220px]">
            <SelectValue placeholder="Filter Region" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Regions</SelectItem>
            {PAKISTAN_REGIONS.map((r) => (
              <SelectItem key={r} value={r}>
                {r}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {/* Interactive Hazard Map */}
      <InteractiveMap
        heightClassName="h-[340px]"
        markers={filteredHazards.map((h) => ({
          id: h.id,
          lat: h.latitude,
          lng: h.longitude,
          title: h.title,
          subtitle: `${h.type} · ${h.affectedLocation}`,
          kind: "hazard",
          badgeText: `${h.severity} · ${h.status}`,
          radiusMeters: h.status === "Active" ? settings.spatialEvictionRadiusMeters : 0,
        }))}
        onMarkerClick={(m) => {
          const found = hazards.find((h) => h.id === m.id);
          if (found) setSelectedHazard(found);
        }}
      />

      {/* Active vs Resolved Tabs */}
      <Tabs defaultValue="active">
        <TabsList>
          <TabsTrigger value="active">
            Active &amp; Paused Alerts ({activeHazards.length})
          </TabsTrigger>
          <TabsTrigger value="history">
            Resolved / Expired ({historyHazards.length})
          </TabsTrigger>
        </TabsList>

        <TabsContent value="active" className="grid gap-5 lg:grid-cols-2">
          {activeHazards.map((haz) => (
            <Card
              key={haz.id}
              className={`border-l-4 ${
                haz.severity === "Critical"
                  ? "border-l-red-600"
                  : haz.severity === "High"
                    ? "border-l-orange-500"
                    : "border-l-amber-500"
              }`}
            >
              <CardHeader className="pb-3">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <CardTitle className="text-sm">{haz.title}</CardTitle>
                    </div>
                    <CardDescription className="mt-1">
                      {haz.type} · {haz.affectedLocation}, {haz.region}
                    </CardDescription>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <Badge variant={severityVariant(haz.severity)}>
                      {haz.severity}
                    </Badge>
                    <Badge
                      variant={haz.status === "Active" ? "danger" : "secondary"}
                    >
                      {haz.status}
                    </Badge>
                  </div>
                </div>
              </CardHeader>

              <CardContent className="space-y-3 text-xs">
                <p className="text-muted-foreground">{haz.description}</p>

                <div className="grid grid-cols-2 gap-2 rounded-lg bg-muted/40 p-2.5 text-[11px]">
                  <div>
                    <span className="text-muted-foreground">Coordinates:</span>{" "}
                    <span className="font-mono">
                      {formatCoords(haz.latitude, haz.longitude)}
                    </span>
                  </div>
                  <div>
                    <span className="text-muted-foreground">Route:</span>{" "}
                    <span className="font-medium">{haz.affectedRoute}</span>
                  </div>
                  <div>
                    <span className="text-muted-foreground">Reported:</span>{" "}
                    {formatDateTime(haz.reportedAt)}
                  </div>
                  <div>
                    <span className="text-muted-foreground">TTL Expires:</span>{" "}
                    {formatDateTime(haz.expiresAt)}
                  </div>
                </div>

                {/* Mobile Alert Payload Preview */}
                <div className="rounded-lg border border-blue-200/80 bg-blue-50/50 p-2.5 dark:border-blue-900 dark:bg-blue-950/30">
                  <div className="flex items-center gap-1.5 font-semibold text-blue-800 dark:text-blue-300">
                    <BellRing className="h-3.5 w-3.5" />
                    Prepared Mobile Push Alert
                  </div>
                  <p className="mt-1 text-[11px] text-blue-900/90 dark:text-blue-200">
                    {haz.alertMessageForMobile}
                  </p>
                </div>

                {/* Spatial Rule Impacted Planned Stops */}
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between text-[11px] font-semibold">
                    <span>
                      Impacted Planned Stops ({haz.impactedPlannedStops.length})
                    </span>
                    <span className="text-muted-foreground">
                      Backend Spatial Service View
                    </span>
                  </div>
                  {haz.impactedPlannedStops.length === 0 ? (
                    <p className="text-[11px] text-muted-foreground">
                      No active journey stops within 300m radius.
                    </p>
                  ) : (
                    haz.impactedPlannedStops.map((stop) => (
                      <div
                        key={stop.stopId}
                        className="flex items-center justify-between rounded-md border border-border px-2.5 py-1.5 text-[11px]"
                      >
                        <div>
                          <span className="font-semibold">{stop.stopName}</span>{" "}
                          <span className="text-muted-foreground">
                            ({stop.journeyTitle})
                          </span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className="font-mono text-muted-foreground">
                            {stop.distanceMeters}m
                          </span>
                          <Badge
                            variant={
                              stop.replanningStatus === "Flagged for Eviction"
                                ? "danger"
                                : "warning"
                            }
                            className="text-[10px]"
                          >
                            {stop.replanningStatus}
                          </Badge>
                        </div>
                      </div>
                    ))
                  )}
                </div>

                {canPublish && (
                  <div className="flex flex-wrap gap-2 border-t border-border/60 pt-3">
                    {haz.status === "Active" ? (
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => {
                          setHazardStatus(haz.id, "Disabled");
                          toast({
                            title: "Alert temporarily disabled",
                            description: `${haz.title} paused.`,
                          });
                        }}
                      >
                        <PauseCircle className="h-3.5 w-3.5" />
                        Temporarily Disable
                      </Button>
                    ) : (
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => {
                          setHazardStatus(haz.id, "Active");
                          toast({
                            title: "Alert re-activated",
                            description: `${haz.title} is active again.`,
                            variant: "warning",
                          });
                        }}
                      >
                        <PlayCircle className="h-3.5 w-3.5" />
                        Re-activate
                      </Button>
                    )}

                    <Button
                      variant="success"
                      size="sm"
                      onClick={() => {
                        setHazardStatus(haz.id, "Resolved");
                        toast({
                          title: "Hazard resolved",
                          description: `${haz.title} marked resolved and logged.`,
                          variant: "success",
                        });
                      }}
                    >
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      Resolve Hazard
                    </Button>
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </TabsContent>

        <TabsContent value="history" className="grid gap-4 md:grid-cols-2">
          {historyHazards.map((haz) => (
            <Card key={haz.id}>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardTitle className="text-sm">{haz.title}</CardTitle>
                  <Badge variant="success">{haz.status}</Badge>
                </div>
                <CardDescription>
                  {haz.affectedLocation} · Reported{" "}
                  {formatDateTime(haz.reportedAt)}
                </CardDescription>
              </CardHeader>
              <CardContent className="text-xs text-muted-foreground">
                {haz.description}
              </CardContent>
            </Card>
          ))}
        </TabsContent>
      </Tabs>

      {/* Hazard Dispatcher Modal */}
      <Dialog open={dispatcherOpen} onOpenChange={setDispatcherOpen}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <ShieldAlert className="h-5 w-5 text-red-600" />
              Hazard Dispatcher — Publish Safety Alert
            </DialogTitle>
            <DialogDescription>
              Publishing evaluates nearby spots against the{" "}
              {settings.spatialEvictionRadiusMeters}m PostGIS spatial rule and
              prepares push delivery for mobile travelers.
            </DialogDescription>
          </DialogHeader>

          <form onSubmit={handleSubmit(onDispatch)} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5 sm:col-span-2">
                <Label htmlFor="haz-title">Hazard Title *</Label>
                <Input
                  id="haz-title"
                  {...register("title")}
                  placeholder="e.g., Landslide Blocking N-15 near Kaghan"
                />
                {errors.title && (
                  <p className="text-xs text-destructive">
                    {errors.title.message}
                  </p>
                )}
              </div>

              <div className="space-y-1.5">
                <Label>Hazard Type *</Label>
                <Select
                  value={watch("type")}
                  onValueChange={(v) =>
                    setValue("type", v as HazardFormValues["type"])
                  }
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {HAZARD_TYPES.map((t) => (
                      <SelectItem key={t} value={t}>
                        {t}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-1.5">
                <Label>Severity Level *</Label>
                <Select
                  value={watch("severity")}
                  onValueChange={(v) =>
                    setValue("severity", v as HazardFormValues["severity"])
                  }
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {HAZARD_SEVERITIES.map((s) => (
                      <SelectItem key={s} value={s}>
                        {s}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="haz-loc">Affected Location *</Label>
                <Input
                  id="haz-loc"
                  {...register("affectedLocation")}
                  placeholder="e.g., Kaghan KM-18"
                />
              </div>

              <div className="space-y-1.5">
                <Label>Region *</Label>
                <Select
                  value={watch("region")}
                  onValueChange={(v) => setValue("region", v)}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {PAKISTAN_REGIONS.map((r) => (
                      <SelectItem key={r} value={r}>
                        {r}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="haz-lat">Latitude *</Label>
                <Input
                  id="haz-lat"
                  type="number"
                  step="0.0001"
                  {...register("latitude")}
                />
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="haz-lng">Longitude *</Label>
                <Input
                  id="haz-lng"
                  type="number"
                  step="0.0001"
                  {...register("longitude")}
                />
              </div>

              <div className="space-y-1.5">
                <Label>Affected Route / Corridor *</Label>
                <Select
                  value={watch("affectedRoute")}
                  onValueChange={(v) => setValue("affectedRoute", v)}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {routes.map((r) => (
                      <SelectItem key={r.id} value={r.name}>
                        {r.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="haz-ttl">Expiry TTL (Hours) *</Label>
                <Input
                  id="haz-ttl"
                  type="number"
                  {...register("expiresInHours")}
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="haz-source">Reporting Source *</Label>
              <Input id="haz-source" {...register("reportingSource")} />
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="haz-desc">Operational Description *</Label>
              <Textarea id="haz-desc" rows={2} {...register("description")} />
              {errors.description && (
                <p className="text-xs text-destructive">
                  {errors.description.message}
                </p>
              )}
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="haz-mobile">Mobile User Alert Message *</Label>
              <Textarea
                id="haz-mobile"
                rows={2}
                {...register("alertMessageForMobile")}
                placeholder="Clear action-oriented warning to send to mobile travelers…"
              />
              {errors.alertMessageForMobile && (
                <p className="text-xs text-destructive">
                  {errors.alertMessageForMobile.message}
                </p>
              )}
            </div>

            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setDispatcherOpen(false)}
              >
                Cancel
              </Button>
              <Button type="submit" variant="destructive">
                <AlertTriangle className="h-4 w-4" />
                Dispatch Safety Alert
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {selectedHazard && (
        <p className="text-[11px] text-muted-foreground">
          Selected on map: <strong>{selectedHazard.title}</strong> (
          {selectedHazard.status})
        </p>
      )}
    </div>
  );
}
