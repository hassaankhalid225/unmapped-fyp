"use client";

import * as React from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Button } from "@/components/ui/button";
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
import {
  ACCESSIBILITY_TYPES,
  DISCOVERY_SOURCES,
  PAKISTAN_REGIONS,
  SPOT_CATEGORIES,
} from "@/lib/constants";
import { useAdminStore } from "@/components/providers/admin-store-provider";
import { regionAt } from "@/lib/panel-state";
import { touristSpotSchema, type TouristSpotFormValues } from "@/schemas";
import type { TouristSpot } from "@/types";

interface SpotFormDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  editingSpot: TouristSpot | null;
  onSave: (values: TouristSpotFormValues) => void;
}

export function SpotFormDialog({
  open,
  onOpenChange,
  editingSpot,
  onSave,
}: SpotFormDialogProps) {
  const { regions } = useAdminStore();
  const {
    register,
    handleSubmit,
    reset,
    setError,
    setValue,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<TouristSpotFormValues>({
    resolver: zodResolver(touristSpotSchema),
    defaultValues: {
      name: "",
      description: "",
      region: "Khyber Pakhtunkhwa",
      city: "",
      latitude: 34.8,
      longitude: 72.57,
      category: "Valleys",
      estimatedVisitMinutes: 180,
      recommendedStayDays: 2,
      accessibilityType: "Car",
      accessibilityNotes: "Paved highway access; check seasonal advisories.",
      openingHours: "Sunrise to Sunset",
      entryFeePkr: 0,
      bestVisitingSeason: "May – October",
      seasonalRestrictions: "Winter snow closure Nov – Apr",
      safetyTier: "A",
      verificationStatus: "Verified",
      discoverySource: "Manual Admin",
      safetyNotes: "Follow local weather & NHA road updates.",
      imageUrl: "",
    },
  });

  React.useEffect(() => {
    if (editingSpot) {
      reset({
        name: editingSpot.name,
        description: editingSpot.description,
        region: editingSpot.region,
        city: editingSpot.city,
        latitude: editingSpot.latitude || 35.0,
        longitude: editingSpot.longitude || 73.5,
        category: editingSpot.category,
        estimatedVisitMinutes: editingSpot.estimatedVisitMinutes || 180,
        recommendedStayDays: editingSpot.recommendedStayDays || 1,
        accessibilityType: editingSpot.accessibilityType,
        accessibilityNotes: editingSpot.accessibilityNotes || "Check road access.",
        openingHours: editingSpot.openingHours || "Open 24 Hours",
        entryFeePkr: editingSpot.entryFeePkr,
        bestVisitingSeason: editingSpot.bestVisitingSeason || "May – October",
        seasonalRestrictions: editingSpot.seasonalRestrictions || "None",
        safetyTier: editingSpot.safetyTier,
        verificationStatus: editingSpot.verificationStatus,
        discoverySource: editingSpot.discoverySource,
        safetyNotes: editingSpot.safetyNotes || "Standard mountain precautions apply.",
        imageUrl: editingSpot.images[0] || "",
      });
    } else {
      reset({
        name: "",
        description: "",
        region: "Khyber Pakhtunkhwa",
        city: "",
        latitude: 34.8,
        longitude: 72.57,
        category: "Valleys",
        estimatedVisitMinutes: 180,
        recommendedStayDays: 2,
        accessibilityType: "Car",
        accessibilityNotes: "Paved highway access; check seasonal advisories.",
        openingHours: "Sunrise to Sunset",
        entryFeePkr: 0,
        bestVisitingSeason: "May – October",
        seasonalRestrictions: "None",
        safetyTier: "A",
        verificationStatus: "Verified",
        discoverySource: "Manual Admin",
        safetyNotes: "Follow local weather & NHA road updates.",
        imageUrl: "",
      });
    }
  }, [editingSpot, open, reset]);

  const submitForm = (values: TouristSpotFormValues) => {
    if (!regionAt(regions, values.latitude, values.longitude)) {
      setError("latitude", {
        message: `The app covers only ${regions.map((r) => r.name).join(" and ")}. Choose a point inside one of them.`,
      });
      return;
    }
    onSave(values);
    onOpenChange(false);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-3xl">
        <DialogHeader>
          <DialogTitle>
            {editingSpot ? `Edit ${editingSpot.name}` : "Add New Tourist Spot"}
          </DialogTitle>
          <DialogDescription>
            Validated against Pakistan geographic bounds (23.5°–37.2° N, 60.8°–77.9° E).
          </DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit(submitForm)} className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-1.5">
              <Label htmlFor="spot-name">Destination Name *</Label>
              <Input id="spot-name" {...register("name")} placeholder="e.g., Attabad Lake" />
              {errors.name && <p className="text-xs text-destructive">{errors.name.message}</p>}
            </div>

            <div className="space-y-1.5">
              <Label>Category *</Label>
              <Select
                value={watch("category")}
                onValueChange={(v) => setValue("category", v as TouristSpotFormValues["category"])}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {SPOT_CATEGORIES.map((cat) => (
                    <SelectItem key={cat} value={cat}>
                      {cat}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-1.5">
              <Label>Region / Province *</Label>
              <Select
                value={watch("region")}
                onValueChange={(v) => setValue("region", v)}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {PAKISTAN_REGIONS.map((reg) => (
                    <SelectItem key={reg} value={reg}>
                      {reg}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="spot-city">City / Valley Hub *</Label>
              <Input id="spot-city" {...register("city")} placeholder="e.g., Hunza" />
              {errors.city && <p className="text-xs text-destructive">{errors.city.message}</p>}
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="spot-lat">Latitude (°N) *</Label>
              <Input
                id="spot-lat"
                type="number"
                step="any"
                {...register("latitude")}
              />
              {errors.latitude && (
                <p className="text-xs text-destructive">{errors.latitude.message}</p>
              )}
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="spot-lng">Longitude (°E) *</Label>
              <Input
                id="spot-lng"
                type="number"
                step="any"
                {...register("longitude")}
              />
              {errors.longitude && (
                <p className="text-xs text-destructive">{errors.longitude.message}</p>
              )}
            </div>
          </div>

          <div className="space-y-1.5">
            <Label htmlFor="spot-desc">Description *</Label>
            <Textarea
              id="spot-desc"
              rows={3}
              {...register("description")}
              placeholder="Describe terrain, highlights, and traveler orientation..."
            />
            {errors.description && (
              <p className="text-xs text-destructive">{errors.description.message}</p>
            )}
          </div>

          <div className="grid gap-4 sm:grid-cols-3">
            <div className="space-y-1.5">
              <Label>Accessibility Type</Label>
              <Select
                value={watch("accessibilityType")}
                onValueChange={(v) =>
                  setValue("accessibilityType", v as TouristSpotFormValues["accessibilityType"])
                }
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {ACCESSIBILITY_TYPES.map((acc) => (
                    <SelectItem key={acc} value={acc}>
                      {acc}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-1.5">
              <Label>Safety Tier</Label>
              <Select
                value={watch("safetyTier")}
                onValueChange={(v) => setValue("safetyTier", v as "A" | "B" | "C")}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="A">Tier A — Standard Paved</SelectItem>
                  <SelectItem value="B">Tier B — Mountain / 4x4</SelectItem>
                  <SelectItem value="C">Tier C — High Risk / Trek</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-1.5">
              <Label>Verification Status</Label>
              <Select
                value={watch("verificationStatus")}
                onValueChange={(v) =>
                  setValue(
                    "verificationStatus",
                    v as TouristSpotFormValues["verificationStatus"]
                  )
                }
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="Verified">Verified</SelectItem>
                  <SelectItem value="Under Review">Under Review</SelectItem>
                  <SelectItem value="Pending">Pending</SelectItem>
                  <SelectItem value="Rejected">Rejected</SelectItem>
                  <SelectItem value="Archived">Archived</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-4">
            <div className="space-y-1.5">
              <Label htmlFor="spot-visit-min">Visit Duration (min)</Label>
              <Input id="spot-visit-min" type="number" {...register("estimatedVisitMinutes")} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="spot-stay-days">Rec. Stay (days)</Label>
              <Input id="spot-stay-days" type="number" step="0.5" {...register("recommendedStayDays")} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="spot-fee">Entry Fee (PKR)</Label>
              <Input id="spot-fee" type="number" {...register("entryFeePkr")} />
            </div>
            <div className="space-y-1.5">
              <Label>Discovery Source</Label>
              <Select
                value={watch("discoverySource")}
                onValueChange={(v) =>
                  setValue("discoverySource", v as TouristSpotFormValues["discoverySource"])
                }
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {DISCOVERY_SOURCES.map((src) => (
                    <SelectItem key={src} value={src}>
                      {src}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-1.5">
              <Label htmlFor="spot-season">Best Visiting Season</Label>
              <Input id="spot-season" {...register("bestVisitingSeason")} />
              {errors.bestVisitingSeason && (
                <p className="text-xs text-destructive">
                  {errors.bestVisitingSeason.message}
                </p>
              )}
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="spot-restrict">Seasonal Restrictions</Label>
              <Input id="spot-restrict" {...register("seasonalRestrictions")} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="spot-access-notes">Accessibility Notes</Label>
              <Input id="spot-access-notes" {...register("accessibilityNotes")} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="spot-safety-notes">Safety Notes</Label>
              <Input id="spot-safety-notes" {...register("safetyNotes")} />
            </div>
          </div>

          <div className="space-y-1.5">
            <Label htmlFor="spot-img">Primary Image URL (optional)</Label>
            <Input
              id="spot-img"
              {...register("imageUrl")}
              placeholder="https://images.unsplash.com/..."
            />
          </div>

          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
              Cancel
            </Button>
            <Button type="submit" disabled={isSubmitting}>
              {editingSpot ? "Save Changes" : "Create Tourist Spot"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
