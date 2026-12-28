"use client";

import * as React from "react";
import {
  Car,
  Clock,
  Compass,
  Edit3,
  MapPin,
  Plus,
  Search,
  ShieldCheck,
  Utensils,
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
import { ACCESSIBILITY_TYPES, PAKISTAN_REGIONS } from "@/lib/constants";
import { formatCoords, formatDurationMinutes, formatPkr } from "@/lib/utils";
import type { TouristSpotFormValues } from "@/schemas";
import type { TouristSpot } from "@/types";

export default function DestinationManagementPage() {
  const { spots, can, createSpot, updateSpot } = useAdminStore();
  const { toast } = useToast();

  const [search, setSearch] = React.useState("");
  const [regionFilter, setRegionFilter] = React.useState("all");
  const [accessFilter, setAccessFilter] = React.useState("all");

  const [formOpen, setFormOpen] = React.useState(false);
  const [editingSpot, setEditingSpot] = React.useState<TouristSpot | null>(null);
  const [nearbyEditSpot, setNearbyEditSpot] = React.useState<TouristSpot | null>(null);
  const [attractionsText, setAttractionsText] = React.useState("");
  const [restaurantsText, setRestaurantsText] = React.useState("");
  const [facilitiesText, setFacilitiesText] = React.useState("");

  const canManage = can("destinations:manage");

  const filtered = React.useMemo(() => {
    const q = search.trim().toLowerCase();
    return spots.filter((s) => {
      if (
        q &&
        !s.name.toLowerCase().includes(q) &&
        !s.city.toLowerCase().includes(q)
      )
        return false;
      if (regionFilter !== "all" && s.region !== regionFilter) return false;
      if (accessFilter !== "all" && s.accessibilityType !== accessFilter)
        return false;
      return true;
    });
  }, [spots, search, regionFilter, accessFilter]);

  const openNearbyEditor = (spot: TouristSpot) => {
    setNearbyEditSpot(spot);
    setAttractionsText(spot.nearbyAttractions.join(", "));
    setRestaurantsText(spot.nearbyRestaurants.join(", "));
    setFacilitiesText(spot.nearbyFacilities.join(", "));
  };

  const saveNearbyMetadata = (e: React.FormEvent) => {
    e.preventDefault();
    if (!nearbyEditSpot) return;
    const splitClean = (raw: string) =>
      raw
        .split(",")
        .map((x) => x.trim())
        .filter(Boolean);
    updateSpot(nearbyEditSpot.id, {
      nearbyAttractions: splitClean(attractionsText),
      nearbyRestaurants: splitClean(restaurantsText),
      nearbyFacilities: splitClean(facilitiesText),
    });
    toast({
      title: "Nearby tourism context saved",
      description: `Updated attractions, dining, and facilities for ${nearbyEditSpot.name}.`,
      variant: "success",
    });
    setNearbyEditSpot(null);
  };

  const handleSaveSpot = (values: TouristSpotFormValues) => {
    const images = values.imageUrl?.trim() ? [values.imageUrl.trim()] : [];
    if (editingSpot) {
      updateSpot(editingSpot.id, {
        ...values,
        images: images.length > 0 ? images : editingSpot.images,
      });
      toast({
        title: "Destination metadata updated",
        description: `${values.name} tourism catalog updated.`,
        variant: "success",
      });
    } else {
      createSpot({
        ...values,
        images:
          images.length > 0
            ? images
            : [
                "https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=900&q=80",
              ],
        averageRating: 4.5,
        reviewCount: 0,
        popularityScore: 75,
        nearbyAttractions: [],
        nearbyRestaurants: [],
        nearbyFacilities: [],
      });
      toast({
        title: "Destination registered",
        description: `${values.name} added to Destination Management.`,
        variant: "success",
      });
    }
    setEditingSpot(null);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Destination & Tourism Data Management"
        description="Maintain rich visitor metadata, accessibility modes, seasonal restrictions, fees, and nearby facilities separately from the AI verification queue."
        actions={
          canManage ? (
            <Button
              onClick={() => {
                setEditingSpot(null);
                setFormOpen(true);
              }}
            >
              <Plus className="h-4 w-4" />
              New Destination Profile
            </Button>
          ) : undefined
        }
      />

      {/* Filters */}
      <Card>
        <CardContent className="grid gap-3 p-4 sm:grid-cols-3">
          <div className="relative">
            <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search destination or city…"
              className="pl-8"
            />
          </div>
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
          <Select value={accessFilter} onValueChange={setAccessFilter}>
            <SelectTrigger>
              <SelectValue placeholder="All Accessibility Types" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Accessibility Types</SelectItem>
              {ACCESSIBILITY_TYPES.map((a) => (
                <SelectItem key={a} value={a}>
                  {a}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      {/* Rich Destination Cards */}
      <div className="grid gap-5 md:grid-cols-2">
        {filtered.map((spot) => (
          <Card key={spot.id} className="overflow-hidden">
            <div className="grid sm:grid-cols-[170px_1fr]">
              <div className="relative min-h-[160px] bg-muted">
                {spot.images[0] ? (
                  /* eslint-disable-next-line @next/next/no-img-element */
                  <img
                    src={spot.images[0]}
                    alt={spot.name}
                    className="h-full w-full object-cover"
                  />
                ) : (
                  <div className="flex h-full items-center justify-center text-xs text-muted-foreground">
                    No Image
                  </div>
                )}
                <Badge
                  variant={spot.verificationStatus === "Verified" ? "success" : "warning"}
                  className="absolute left-2.5 top-2.5 shadow-sm"
                >
                  {spot.verificationStatus}
                </Badge>
              </div>

              <div className="flex flex-col justify-between p-4">
                <div className="space-y-2">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h3 className="text-sm font-bold leading-snug">{spot.name}</h3>
                      <p className="text-xs text-muted-foreground">
                        {spot.city}, {spot.region} · {spot.category}
                      </p>
                    </div>
                    <Badge variant="outline" className="font-mono">
                      Tier {spot.safetyTier}
                    </Badge>
                  </div>

                  <p className="line-clamp-2 text-xs text-muted-foreground">
                    {spot.description}
                  </p>

                  <div className="grid grid-cols-2 gap-1.5 pt-1 text-[11px] text-muted-foreground">
                    <span className="inline-flex items-center gap-1">
                      <Car className="h-3.5 w-3.5 text-accent" />
                      {spot.accessibilityType}
                    </span>
                    <span className="inline-flex items-center gap-1">
                      <Clock className="h-3.5 w-3.5 text-accent" />
                      {formatDurationMinutes(spot.estimatedVisitMinutes)} / {spot.recommendedStayDays}d
                    </span>
                    <span className="inline-flex items-center gap-1 font-mono">
                      <MapPin className="h-3.5 w-3.5 text-emerald-600" />
                      {formatCoords(spot.latitude, spot.longitude)}
                    </span>
                    <span className="inline-flex items-center gap-1">
                      <ShieldCheck className="h-3.5 w-3.5 text-amber-600" />
                      {spot.entryFeePkr === 0 ? "Free Entry" : formatPkr(spot.entryFeePkr)}
                    </span>
                  </div>

                  <div className="rounded-md bg-muted/50 px-2.5 py-1.5 text-[11px]">
                    <span className="font-medium">Season:</span> {spot.bestVisitingSeason} ·{" "}
                    <span className="text-muted-foreground">{spot.seasonalRestrictions}</span>
                  </div>

                  <div className="flex flex-wrap gap-1 pt-0.5">
                    {spot.nearbyAttractions.slice(0, 2).map((n) => (
                      <Badge key={n} variant="secondary" className="text-[10px]">
                        <Compass className="h-2.5 w-2.5" />
                        {n}
                      </Badge>
                    ))}
                    {spot.nearbyRestaurants.slice(0, 1).map((r) => (
                      <Badge key={r} variant="info" className="text-[10px]">
                        <Utensils className="h-2.5 w-2.5" />
                        {r}
                      </Badge>
                    ))}
                  </div>
                </div>

                {canManage && (
                  <div className="mt-3 flex flex-wrap gap-2 border-t border-border/60 pt-3">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => {
                        setEditingSpot(spot);
                        setFormOpen(true);
                      }}
                    >
                      <Edit3 className="h-3.5 w-3.5" />
                      Edit Core Details
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => openNearbyEditor(spot)}
                    >
                      Nearby Facilities ({spot.nearbyAttractions.length + spot.nearbyRestaurants.length + spot.nearbyFacilities.length})
                    </Button>
                  </div>
                )}
              </div>
            </div>
          </Card>
        ))}
      </div>

      <SpotFormDialog
        open={formOpen}
        onOpenChange={setFormOpen}
        editingSpot={editingSpot}
        onSave={handleSaveSpot}
      />

      {/* Nearby Attractions, Restaurants & Facilities Modal */}
      <Dialog
        open={Boolean(nearbyEditSpot)}
        onOpenChange={(o) => !o && setNearbyEditSpot(null)}
      >
        <DialogContent>
          <DialogHeader>
            <DialogTitle>
              Nearby Context — {nearbyEditSpot?.name}
            </DialogTitle>
            <DialogDescription>
              Comma-separated nearby attractions, restaurants, and emergency/support facilities.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={saveNearbyMetadata} className="space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="nearby-attr">Nearby Attractions</Label>
              <Textarea
                id="nearby-attr"
                rows={2}
                value={attractionsText}
                onChange={(e) => setAttractionsText(e.target.value)}
                placeholder="Lake Saif-ul-Muluk, Lalazar Plateau..."
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="nearby-rest">Nearby Restaurants</Label>
              <Textarea
                id="nearby-rest"
                rows={2}
                value={restaurantsText}
                onChange={(e) => setRestaurantsText(e.target.value)}
                placeholder="Moon Restaurant Naran, Pine Park..."
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="nearby-fac">Nearby Facilities &amp; Medical/Fuel</Label>
              <Textarea
                id="nearby-fac"
                rows={2}
                value={facilitiesText}
                onChange={(e) => setFacilitiesText(e.target.value)}
                placeholder="THQ Medical Camp, PSO Fuel Station..."
              />
            </div>
            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setNearbyEditSpot(null)}
              >
                Cancel
              </Button>
              <Button type="submit">Save Nearby Context</Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
}
