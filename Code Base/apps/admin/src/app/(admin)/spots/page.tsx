"use client";

import * as React from "react";
import type { ColumnDef } from "@tanstack/react-table";
import {
  CheckCircle2,
  Edit3,
  Eye,
  Map as MapIcon,
  MapPin,
  Plus,
  Search,
  Star,
  TableProperties,
  Trash2,
} from "lucide-react";
import { InteractiveMap, type MapMarkerItem } from "@/components/maps/interactive-map";
import { useAdminStore } from "@/components/providers/admin-store-provider";
import { DataTable } from "@/components/shared/data-table";
import { PageHeader } from "@/components/shared/page-header";
import { SpotFormDialog } from "@/components/spots/spot-form-dialog";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { useToast } from "@/components/ui/toast";
import { PAKISTAN_REGIONS, SPOT_CATEGORIES } from "@/lib/constants";
import {
  formatCoords,
  formatDateShort,
  formatDurationMinutes,
  formatPkr,
} from "@/lib/utils";
import type { TouristSpotFormValues } from "@/schemas";
import type { TouristSpot, VerificationStatus } from "@/types";

export default function TouristSpotsPage() {
  const {
    spots,
    can,
    createSpot,
    updateSpot,
    deleteSpot,
    changeSpotStatus,
  } = useAdminStore();
  const { toast } = useToast();

  const [search, setSearch] = React.useState("");
  const [categoryFilter, setCategoryFilter] = React.useState<string>("all");
  const [regionFilter, setRegionFilter] = React.useState<string>("all");
  const [statusFilter, setStatusFilter] = React.useState<string>("all");

  const [formOpen, setFormOpen] = React.useState(false);
  const [editingSpot, setEditingSpot] = React.useState<TouristSpot | null>(null);
  const [viewingSpot, setViewingSpot] = React.useState<TouristSpot | null>(null);
  const [deletingSpot, setDeletingSpot] = React.useState<TouristSpot | null>(null);

  const canManage = can("spots:manage");

  const filteredSpots = React.useMemo(() => {
    const q = search.trim().toLowerCase();
    return spots.filter((spot) => {
      if (
        q &&
        !spot.name.toLowerCase().includes(q) &&
        !spot.city.toLowerCase().includes(q) &&
        !spot.region.toLowerCase().includes(q)
      ) {
        return false;
      }
      if (categoryFilter !== "all" && spot.category !== categoryFilter) return false;
      if (regionFilter !== "all" && spot.region !== regionFilter) return false;
      if (statusFilter !== "all" && spot.verificationStatus !== statusFilter)
        return false;
      return true;
    });
  }, [spots, search, categoryFilter, regionFilter, statusFilter]);

  const mapMarkers: MapMarkerItem[] = React.useMemo(
    () =>
      filteredSpots
        .filter((s) => s.latitude !== 0 || s.longitude !== 0)
        .map((s) => ({
          id: s.id,
          lat: s.latitude,
          lng: s.longitude,
          title: s.name,
          subtitle: `${s.category} · ${s.city}, ${s.region}`,
          kind: s.verificationStatus === "Verified" ? "spot" : "candidate",
          badgeText: `Tier ${s.safetyTier} · ${s.verificationStatus}`,
        })),
    [filteredSpots]
  );

  const handleSaveSpot = (values: TouristSpotFormValues) => {
    const images = values.imageUrl?.trim() ? [values.imageUrl.trim()] : [];
    if (editingSpot) {
      updateSpot(editingSpot.id, {
        ...values,
        images: images.length > 0 ? images : editingSpot.images,
      });
      toast({
        title: "Destination updated",
        description: `${values.name} changes recorded in local demo store & audit log.`,
        variant: "success",
      });
    } else {
      createSpot({
        ...values,
        images:
          images.length > 0
            ? images
            : [
                "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=900&q=80",
              ],
        averageRating: 4.5,
        reviewCount: 0,
        popularityScore: 70,
        nearbyAttractions: [],
        nearbyRestaurants: [],
        nearbyFacilities: [],
      });
      toast({
        title: "Tourist spot created",
        description: `${values.name} added to UNMAPPED catalog.`,
        variant: "success",
      });
    }
    setEditingSpot(null);
  };

  const columns: ColumnDef<TouristSpot>[] = [
    {
      accessorKey: "name",
      header: "Destination",
      cell: ({ row }) => (
        <div className="max-w-[230px]">
          <div className="truncate font-semibold text-foreground">
            {row.original.name}
          </div>
          <div className="truncate text-[11px] text-muted-foreground">
            {row.original.city}, {row.original.region}
          </div>
        </div>
      ),
    },
    {
      accessorKey: "category",
      header: "Category",
      cell: ({ row }) => (
        <Badge variant="secondary">{row.original.category}</Badge>
      ),
    },
    {
      accessorKey: "safetyTier",
      header: "Safety",
      cell: ({ row }) => {
        const tier = row.original.safetyTier;
        return (
          <Badge
            variant={
              tier === "A" ? "success" : tier === "B" ? "warning" : "danger"
            }
            className="font-mono"
          >
            Tier {tier}
          </Badge>
        );
      },
    },
    {
      accessorKey: "averageRating",
      header: "Rating",
      cell: ({ row }) => (
        <span className="inline-flex items-center gap-1 font-mono text-xs">
          <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
          {row.original.averageRating.toFixed(1)}
          <span className="text-muted-foreground">
            ({row.original.reviewCount})
          </span>
        </span>
      ),
    },
    {
      accessorKey: "popularityScore",
      header: "Popularity",
      cell: ({ row }) => (
        <span className="font-mono text-xs font-medium">
          {row.original.popularityScore}/100
        </span>
      ),
    },
    {
      accessorKey: "verificationStatus",
      header: "Status",
      cell: ({ row }) => {
        const status = row.original.verificationStatus;
        const variant =
          status === "Verified"
            ? "success"
            : status === "Rejected"
              ? "danger"
              : status === "Pending" || status === "Under Review"
                ? "warning"
                : "secondary";
        return <Badge variant={variant}>{status}</Badge>;
      },
    },
    {
      accessorKey: "discoverySource",
      header: "Source",
      cell: ({ row }) => (
        <span className="text-xs text-muted-foreground">
          {row.original.discoverySource}
        </span>
      ),
    },
    {
      id: "actions",
      header: "Actions",
      enableSorting: false,
      cell: ({ row }) => {
        const spot = row.original;
        return (
          <div className="flex items-center gap-1">
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setViewingSpot(spot)}
              title="View details"
              aria-label={`View ${spot.name}`}
            >
              <Eye className="h-4 w-4" />
            </Button>
            {canManage && (
              <>
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={() => {
                    setEditingSpot(spot);
                    setFormOpen(true);
                  }}
                  title="Edit spot"
                  aria-label={`Edit ${spot.name}`}
                >
                  <Edit3 className="h-4 w-4" />
                </Button>
                <DropdownMenu>
                  <DropdownMenuTrigger asChild>
                    <Button variant="ghost" size="sm" className="h-8 px-2 text-xs">
                      Status
                    </Button>
                  </DropdownMenuTrigger>
                  <DropdownMenuContent align="end">
                    {(
                      [
                        "Verified",
                        "Under Review",
                        "Pending",
                        "Rejected",
                        "Archived",
                      ] as VerificationStatus[]
                    ).map((st) => (
                      <DropdownMenuItem
                        key={st}
                        onClick={() => {
                          changeSpotStatus(spot.id, st);
                          toast({
                            title: "Status updated",
                            description: `${spot.name} marked as ${st}.`,
                            variant: "success",
                          });
                        }}
                      >
                        <CheckCircle2 className="h-3.5 w-3.5" />
                        Set {st}
                      </DropdownMenuItem>
                    ))}
                  </DropdownMenuContent>
                </DropdownMenu>
                <Button
                  variant="ghost"
                  size="icon"
                  className="text-destructive hover:text-destructive"
                  onClick={() => setDeletingSpot(spot)}
                  title="Delete spot"
                  aria-label={`Delete ${spot.name}`}
                >
                  <Trash2 className="h-4 w-4" />
                </Button>
              </>
            )}
          </div>
        );
      },
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Tourist Spots Management"
        description="Manage verified Pakistan destinations, geographic coordinates, safety tiers, and discovery sources."
        actions={
          canManage ? (
            <Button
              onClick={() => {
                setEditingSpot(null);
                setFormOpen(true);
              }}
            >
              <Plus className="h-4 w-4" />
              Add Tourist Spot
            </Button>
          ) : undefined
        }
      />

      {/* Filter Bar */}
      <Card>
        <CardContent className="grid gap-3 p-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="relative">
            <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search spot, city, region…"
              className="pl-8"
            />
          </div>

          <Select value={categoryFilter} onValueChange={setCategoryFilter}>
            <SelectTrigger>
              <SelectValue placeholder="All Categories" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Categories</SelectItem>
              {SPOT_CATEGORIES.map((c) => (
                <SelectItem key={c} value={c}>
                  {c}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          <Select value={regionFilter} onValueChange={setRegionFilter}>
            <SelectTrigger>
              <SelectValue placeholder="All Regions" />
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

          <Select value={statusFilter} onValueChange={setStatusFilter}>
            <SelectTrigger>
              <SelectValue placeholder="All Statuses" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Statuses</SelectItem>
              <SelectItem value="Verified">Verified</SelectItem>
              <SelectItem value="Under Review">Under Review</SelectItem>
              <SelectItem value="Pending">Pending</SelectItem>
              <SelectItem value="Rejected">Rejected</SelectItem>
              <SelectItem value="Archived">Archived</SelectItem>
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      {/* Table / Map Tabs */}
      <Tabs defaultValue="table">
        <TabsList>
          <TabsTrigger value="table" className="gap-1.5">
            <TableProperties className="h-3.5 w-3.5" />
            Table View ({filteredSpots.length})
          </TabsTrigger>
          <TabsTrigger value="map" className="gap-1.5">
            <MapIcon className="h-3.5 w-3.5" />
            Interactive Map ({mapMarkers.length})
          </TabsTrigger>
        </TabsList>

        <TabsContent value="table">
          <DataTable columns={columns} data={filteredSpots} />
        </TabsContent>

        <TabsContent value="map">
          <InteractiveMap
            markers={mapMarkers}
            heightClassName="h-[520px]"
            onMarkerClick={(m) => {
              const found = spots.find((s) => s.id === m.id);
              if (found) setViewingSpot(found);
            }}
          />
        </TabsContent>
      </Tabs>

      {/* Add / Edit Dialog */}
      <SpotFormDialog
        open={formOpen}
        onOpenChange={setFormOpen}
        editingSpot={editingSpot}
        onSave={handleSaveSpot}
      />

      {/* Detailed View Dialog */}
      <Dialog open={Boolean(viewingSpot)} onOpenChange={(o) => !o && setViewingSpot(null)}>
        {viewingSpot && (
          <DialogContent className="max-w-3xl">
            <DialogHeader>
              <div className="flex flex-wrap items-center gap-2">
                <DialogTitle>{viewingSpot.name}</DialogTitle>
                <Badge variant={viewingSpot.verificationStatus === "Verified" ? "success" : "warning"}>
                  {viewingSpot.verificationStatus}
                </Badge>
                <Badge variant="outline">Tier {viewingSpot.safetyTier}</Badge>
              </div>
              <DialogDescription>
                {viewingSpot.city}, {viewingSpot.region} · Added{" "}
                {formatDateShort(viewingSpot.createdAt)} · Source:{" "}
                {viewingSpot.discoverySource}
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-4 text-sm">
              {viewingSpot.images[0] && (
                <div className="overflow-hidden rounded-lg border border-border">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={viewingSpot.images[0]}
                    alt={viewingSpot.name}
                    className="h-48 w-full object-cover"
                  />
                </div>
              )}

              <p className="leading-relaxed text-muted-foreground">
                {viewingSpot.description}
              </p>

              <div className="grid gap-3 rounded-xl border border-border bg-muted/30 p-3.5 text-xs sm:grid-cols-3">
                <div>
                  <span className="text-muted-foreground">Coordinates</span>
                  <p className="mt-0.5 font-mono font-semibold">
                    {formatCoords(viewingSpot.latitude, viewingSpot.longitude)}
                  </p>
                </div>
                <div>
                  <span className="text-muted-foreground">Visit / Stay</span>
                  <p className="mt-0.5 font-semibold">
                    {formatDurationMinutes(viewingSpot.estimatedVisitMinutes)} ·{" "}
                    {viewingSpot.recommendedStayDays}d stay
                  </p>
                </div>
                <div>
                  <span className="text-muted-foreground">Entry Fee</span>
                  <p className="mt-0.5 font-semibold">
                    {viewingSpot.entryFeePkr === 0
                      ? "Free Public Access"
                      : formatPkr(viewingSpot.entryFeePkr)}
                  </p>
                </div>
                <div>
                  <span className="text-muted-foreground">Accessibility</span>
                  <p className="mt-0.5 font-semibold">
                    {viewingSpot.accessibilityType}
                  </p>
                </div>
                <div>
                  <span className="text-muted-foreground">Best Season</span>
                  <p className="mt-0.5 font-semibold">
                    {viewingSpot.bestVisitingSeason}
                  </p>
                </div>
                <div>
                  <span className="text-muted-foreground">Restrictions</span>
                  <p className="mt-0.5 font-semibold">
                    {viewingSpot.seasonalRestrictions}
                  </p>
                </div>
              </div>

              <div className="rounded-lg border border-amber-200 bg-amber-50/60 p-3 text-xs dark:border-amber-900 dark:bg-amber-950/30">
                <span className="font-semibold">Safety &amp; Access Advisory:</span>{" "}
                {viewingSpot.safetyNotes} ({viewingSpot.accessibilityNotes})
              </div>

              {viewingSpot.latitude !== 0 && (
                <InteractiveMap
                  center={[viewingSpot.latitude, viewingSpot.longitude]}
                  zoom={12}
                  heightClassName="h-[220px]"
                  showLegend={false}
                  markers={[
                    {
                      id: viewingSpot.id,
                      lat: viewingSpot.latitude,
                      lng: viewingSpot.longitude,
                      title: viewingSpot.name,
                      kind: "spot",
                      badgeText: viewingSpot.category,
                    },
                  ]}
                />
              )}
            </div>
          </DialogContent>
        )}
      </Dialog>

      {/* Delete Confirmation */}
      <AlertDialog
        open={Boolean(deletingSpot)}
        onOpenChange={(o) => !o && setDeletingSpot(null)}
      >
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Delete Tourist Spot?</AlertDialogTitle>
            <AlertDialogDescription>
              Are you sure you want to remove{" "}
              <strong>{deletingSpot?.name}</strong> from the UNMAPPED demo
              catalog? This action is recorded in the immutable audit log.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction
              onClick={() => {
                if (deletingSpot) {
                  deleteSpot(deletingSpot.id);
                  toast({
                    title: "Spot removed",
                    description: `${deletingSpot.name} deleted and logged.`,
                    variant: "warning",
                  });
                  setDeletingSpot(null);
                }
              }}
            >
              Confirm Delete
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}
