"use client";

import * as React from "react";
import {
  AlertTriangle,
  Clock,
  Cpu,
  Edit3,
  Fuel,
  Info,
  MapPin,
  Route as RouteIcon,
  Utensils,
} from "lucide-react";
import { InteractiveMap, type MapRouteLine } from "@/components/maps/interactive-map";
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
import { formatDateShort, formatDurationMinutes } from "@/lib/utils";
import type { ItineraryRecord, RouteRecord } from "@/types";

export default function RoutesAndItinerariesPage() {
  const {
    routes,
    itineraries,
    hazards,
    can,
    updateRouteRestrictions,
    addItineraryCorrection,
  } = useAdminStore();
  const { toast } = useToast();

  const [selectedRoute, setSelectedRoute] = React.useState<RouteRecord>(routes[0]);
  const [editingRoute, setEditingRoute] = React.useState<RouteRecord | null>(null);
  const [restrictionsInput, setRestrictionsInput] = React.useState("");
  const [routeStatusInput, setRouteStatusInput] =
    React.useState<RouteRecord["status"]>("Open");

  const [editingItinerary, setEditingItinerary] =
    React.useState<ItineraryRecord | null>(null);
  const [correctionNote, setCorrectionNote] = React.useState("");
  const [itineraryStatus, setItineraryStatus] =
    React.useState<ItineraryRecord["status"]>("Admin Reviewed");

  const canManage = can("routes:manage");

  const mapRoutes: MapRouteLine[] = React.useMemo(
    () =>
      routes.map((r) => ({
        id: r.id,
        name: r.name,
        waypoints: r.waypoints,
        status: r.status,
      })),
    [routes]
  );

  const selectedRouteMapMarkers = React.useMemo(() => {
    if (!selectedRoute) return [];
    const pts = selectedRoute.waypoints;
    if (pts.length === 0) return [];
    const first = pts[0];
    const last = pts[pts.length - 1];
    return [
      {
        id: `${selectedRoute.id}-start`,
        lat: first[0],
        lng: first[1],
        title: `Start: ${selectedRoute.startLocation}`,
        kind: "service" as const,
      },
      {
        id: `${selectedRoute.id}-end`,
        lat: last[0],
        lng: last[1],
        title: `Destination: ${selectedRoute.destination}`,
        kind: "spot" as const,
      },
      ...hazards
        .filter((h) => selectedRoute.activeHazardIds.includes(h.id))
        .map((h) => ({
          id: h.id,
          lat: h.latitude,
          lng: h.longitude,
          title: h.title,
          subtitle: h.affectedLocation,
          kind: "hazard" as const,
          badgeText: h.severity,
        })),
    ];
  }, [selectedRoute, hazards]);

  const openRouteEditor = (r: RouteRecord) => {
    setEditingRoute(r);
    setRestrictionsInput(r.restrictions.join("\n"));
    setRouteStatusInput(r.status);
  };

  const saveRouteEditor = (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingRoute) return;
    const list = restrictionsInput
      .split("\n")
      .map((s) => s.trim())
      .filter(Boolean);
    updateRouteRestrictions(editingRoute.id, list, routeStatusInput);
    if (selectedRoute?.id === editingRoute.id) {
      setSelectedRoute({ ...editingRoute, restrictions: list, status: routeStatusInput });
    }
    toast({
      title: "Route restrictions updated",
      description: `${editingRoute.name} saved and logged.`,
      variant: "success",
    });
    setEditingRoute(null);
  };

  const saveItineraryCorrection = (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingItinerary) return;
    addItineraryCorrection(editingItinerary.id, correctionNote, itineraryStatus);
    toast({
      title: "Itinerary correction recorded",
      description: `Data correction note attached to ${editingItinerary.name}.`,
      variant: "success",
    });
    setEditingItinerary(null);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Routes & Itinerary Management"
        description="Inspect Pakistan highway corridors, M4 mountain travel-time adjustments, hazard impacts, and optimizer-generated multi-day itineraries."
      />

      {/* Optimizer Architecture Notice */}
      <div className="flex items-start gap-3 rounded-xl border border-blue-200 bg-blue-50/70 p-4 text-xs text-blue-900 dark:border-blue-900 dark:bg-blue-950/40 dark:text-blue-200">
        <Cpu className="mt-0.5 h-4 w-4 shrink-0 text-blue-600 dark:text-blue-400" />
        <div>
          <span className="font-semibold">
            Itinerary Optimizer Separation of Concerns:
          </span>{" "}
          Multi-day optimized itineraries are generated by the external UNMAPPED
          Optimizer Service (with M4 Mountain ETA &amp; M5 Dwell predictions).
          Administrators manage route restrictions, seasonal access, and data
          corrections here rather than manually replacing the optimizer.
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Registered Corridors</p>
            <p className="mt-1 font-mono text-2xl font-bold">{routes.length}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Hazard-Impacted Routes</p>
            <p className="mt-1 font-mono text-2xl font-bold text-red-600">
              {routes.filter((r) => r.status === "Hazard Impacted").length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">
              Optimizer Itineraries (Sample)
            </p>
            <p className="mt-1 font-mono text-2xl font-bold">
              {itineraries.length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Flagged for Replan</p>
            <p className="mt-1 font-mono text-2xl font-bold text-amber-600">
              {itineraries.filter((i) => i.status === "Flagged for Replan").length}
            </p>
          </CardContent>
        </Card>
      </div>

      <Tabs defaultValue="routes">
        <TabsList>
          <TabsTrigger value="routes">Registered Routes &amp; Map</TabsTrigger>
          <TabsTrigger value="itineraries">
            Optimizer Itineraries ({itineraries.length})
          </TabsTrigger>
        </TabsList>

        <TabsContent value="routes" className="space-y-5">
          <div className="grid gap-5 lg:grid-cols-[400px_1fr]">
            {/* Route selector list */}
            <div className="space-y-3">
              {routes.map((route) => {
                const active = selectedRoute?.id === route.id;
                return (
                  <Card
                    key={route.id}
                    className={`cursor-pointer transition-all ${
                      active ? "border-accent ring-1 ring-accent" : "hover:bg-muted/30"
                    }`}
                    onClick={() => setSelectedRoute(route)}
                  >
                    <CardContent className="space-y-2.5 p-4">
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <h3 className="text-sm font-bold">{route.name}</h3>
                          <p className="text-xs text-muted-foreground">
                            {route.startLocation} → {route.destination}
                          </p>
                        </div>
                        <Badge
                          variant={
                            route.status === "Open"
                              ? "success"
                              : route.status === "Restricted"
                                ? "warning"
                                : "danger"
                          }
                        >
                          {route.status}
                        </Badge>
                      </div>

                      <div className="flex flex-wrap gap-3 text-[11px] text-muted-foreground">
                        <span className="font-mono font-semibold text-foreground">
                          {route.distanceKm} km
                        </span>
                        <span className="inline-flex items-center gap-1">
                          <Clock className="h-3 w-3" />
                          Base {formatDurationMinutes(route.estimatedTravelMinutes)} · M4{" "}
                          <strong className="text-foreground">
                            {formatDurationMinutes(route.mountainCorrectedMinutes)}
                          </strong>
                        </span>
                      </div>

                      <div className="flex items-center gap-3 text-[11px] text-muted-foreground">
                        <span className="inline-flex items-center gap-1">
                          <Utensils className="h-3 w-3" />
                          {route.restaurantsCount} dining
                        </span>
                        <span className="inline-flex items-center gap-1">
                          <Fuel className="h-3 w-3" />
                          {route.fuelStationsCount} fuel
                        </span>
                      </div>
                    </CardContent>
                  </Card>
                );
              })}
            </div>

            {/* Selected Route Map & Detail Panel */}
            {selectedRoute && (
              <div className="space-y-4">
                <InteractiveMap
                  markers={selectedRouteMapMarkers}
                  routes={mapRoutes}
                  center={selectedRoute.waypoints[Math.floor(selectedRoute.waypoints.length / 2)]}
                  zoom={7}
                  heightClassName="h-[340px]"
                />

                <Card>
                  <CardHeader className="flex flex-row items-start justify-between gap-3">
                    <div>
                      <CardTitle>{selectedRoute.name}</CardTitle>
                      <CardDescription>
                        {selectedRoute.seasonalAccess}
                      </CardDescription>
                    </div>
                    {canManage && (
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => openRouteEditor(selectedRoute)}
                      >
                        <Edit3 className="h-3.5 w-3.5" />
                        Edit Restrictions
                      </Button>
                    )}
                  </CardHeader>
                  <CardContent className="space-y-4 text-xs">
                    <div>
                      <span className="font-semibold text-muted-foreground">
                        Recommended Stops along Corridor
                      </span>
                      <div className="mt-2 flex flex-wrap gap-1.5">
                        {selectedRoute.recommendedStops.map((stop) => (
                          <Badge key={stop} variant="secondary" className="gap-1">
                            <MapPin className="h-3 w-3 text-accent" />
                            {stop}
                          </Badge>
                        ))}
                      </div>
                    </div>

                    <div>
                      <span className="font-semibold text-muted-foreground">
                        Active Restrictions &amp; Advisories
                      </span>
                      {selectedRoute.restrictions.length === 0 ? (
                        <p className="mt-1 text-muted-foreground">
                          No special restrictions logged.
                        </p>
                      ) : (
                        <ul className="mt-1.5 list-disc space-y-1 pl-4 text-foreground">
                          {selectedRoute.restrictions.map((res, idx) => (
                            <li key={idx}>{res}</li>
                          ))}
                        </ul>
                      )}
                    </div>

                    {selectedRoute.activeHazardIds.length > 0 && (
                      <div className="flex items-start gap-2 rounded-lg border border-red-200 bg-red-50/70 p-3 text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-200">
                        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
                        <span>
                          {selectedRoute.activeHazardIds.length} active safety
                          hazard(s) intersecting this route. Travelers receive
                          replanning advisories from the spatial safety service.
                        </span>
                      </div>
                    )}
                  </CardContent>
                </Card>
              </div>
            )}
          </div>
        </TabsContent>

        <TabsContent value="itineraries" className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {itineraries.map((it) => (
              <Card key={it.id} className="flex flex-col justify-between">
                <CardHeader>
                  <div className="flex items-start justify-between gap-2">
                    <CardTitle className="text-sm leading-snug">
                      {it.name}
                    </CardTitle>
                    <Badge
                      variant={
                        it.status === "Flagged for Replan"
                          ? "warning"
                          : it.status === "Admin Reviewed"
                            ? "success"
                            : "info"
                      }
                    >
                      {it.status}
                    </Badge>
                  </div>
                  <CardDescription>
                    {it.startLocation} → {it.finalDestination} · {it.daysCount} days
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-3 text-xs">
                  <div className="flex items-center justify-between rounded-lg bg-muted/40 px-3 py-2">
                    <span className="text-muted-foreground">Est. Travel Time</span>
                    <span className="font-mono font-semibold">
                      {formatDurationMinutes(it.estimatedTotalTravelMinutes)}
                    </span>
                  </div>
                  <div>
                    <span className="text-[11px] font-semibold text-muted-foreground">
                      Recommended Stops
                    </span>
                    <div className="mt-1.5 flex flex-wrap gap-1">
                      {it.recommendedStops.map((s) => (
                        <Badge key={s} variant="outline" className="text-[10px]">
                          {s}
                        </Badge>
                      ))}
                    </div>
                  </div>
                  {it.adminCorrectionNote && (
                    <div className="rounded-lg border border-amber-200 bg-amber-50/70 p-2.5 text-[11px] text-amber-900 dark:border-amber-900 dark:bg-amber-950/30 dark:text-amber-200">
                      <span className="font-semibold">Admin Note:</span>{" "}
                      {it.adminCorrectionNote}
                    </div>
                  )}
                  <div className="flex items-center justify-between border-t border-border/60 pt-2 text-[11px] text-muted-foreground">
                    <span>{it.optimizerVersion}</span>
                    <span>{formatDateShort(it.createdAt)}</span>
                  </div>
                  {canManage && (
                    <Button
                      variant="outline"
                      size="sm"
                      className="w-full"
                      onClick={() => {
                        setEditingItinerary(it);
                        setCorrectionNote(it.adminCorrectionNote ?? "");
                        setItineraryStatus(it.status);
                      }}
                    >
                      <RouteIcon className="h-3.5 w-3.5" />
                      Record Data Correction
                    </Button>
                  )}
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>
      </Tabs>

      {/* Edit Route Restrictions Dialog */}
      <Dialog
        open={Boolean(editingRoute)}
        onOpenChange={(o) => !o && setEditingRoute(null)}
      >
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Edit Route Restrictions</DialogTitle>
            <DialogDescription>{editingRoute?.name}</DialogDescription>
          </DialogHeader>
          <form onSubmit={saveRouteEditor} className="space-y-4">
            <div className="space-y-1.5">
              <Label>Corridor Status</Label>
              <Select
                value={routeStatusInput}
                onValueChange={(v) =>
                  setRouteStatusInput(v as RouteRecord["status"])
                }
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="Open">Open</SelectItem>
                  <SelectItem value="Restricted">Restricted</SelectItem>
                  <SelectItem value="Hazard Impacted">Hazard Impacted</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="route-restr">
                Restrictions (one per line)
              </Label>
              <Textarea
                id="route-restr"
                rows={4}
                value={restrictionsInput}
                onChange={(e) => setRestrictionsInput(e.target.value)}
              />
            </div>
            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setEditingRoute(null)}
              >
                Cancel
              </Button>
              <Button type="submit">Save Route</Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Itinerary Correction Dialog */}
      <Dialog
        open={Boolean(editingItinerary)}
        onOpenChange={(o) => !o && setEditingItinerary(null)}
      >
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Authorized Itinerary Correction</DialogTitle>
            <DialogDescription>
              Annotate or flag optimizer-generated itinerary without replacing
              the solver engine.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={saveItineraryCorrection} className="space-y-4">
            <div className="space-y-1.5">
              <Label>Status</Label>
              <Select
                value={itineraryStatus}
                onValueChange={(v) =>
                  setItineraryStatus(v as ItineraryRecord["status"])
                }
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="Optimizer Generated">
                    Optimizer Generated
                  </SelectItem>
                  <SelectItem value="Admin Reviewed">Admin Reviewed</SelectItem>
                  <SelectItem value="Flagged for Replan">
                    Flagged for Replan
                  </SelectItem>
                  <SelectItem value="Archived">Archived</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="corr-note">Correction / Advisory Note</Label>
              <Textarea
                id="corr-note"
                rows={3}
                value={correctionNote}
                onChange={(e) => setCorrectionNote(e.target.value)}
                placeholder="Describe seasonal stop swap or road timing correction…"
              />
            </div>
            <div className="flex items-start gap-2 rounded-lg bg-muted/50 p-2.5 text-[11px] text-muted-foreground">
              <Info className="mt-0.5 h-3.5 w-3.5 shrink-0" />
              <span>
                In production, this flags the backend Optimizer Service to
                recompute affected segments.
              </span>
            </div>
            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setEditingItinerary(null)}
              >
                Cancel
              </Button>
              <Button type="submit">Save Correction</Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
}
