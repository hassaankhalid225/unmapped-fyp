"use client";

import * as React from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import type { ColumnDef } from "@tanstack/react-table";
import {
  CheckCircle2,
  Edit3,
  Map as MapIcon,
  Phone,
  Plus,
  Search,
  Star,
  TableProperties,
  Trash2,
} from "lucide-react";
import { InteractiveMap } from "@/components/maps/interactive-map";
import { useAdminStore } from "@/components/providers/admin-store-provider";
import { DataTable } from "@/components/shared/data-table";
import { PageHeader } from "@/components/shared/page-header";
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
import { PAKISTAN_REGIONS, SERVICE_CATEGORIES } from "@/lib/constants";
import { servicePlaceSchema, type ServicePlaceFormValues } from "@/schemas";
import type { ServicePlace } from "@/types";

export default function RestaurantsAndServicesPage() {
  const {
    services,
    can,
    createService,
    updateService,
    deleteService,
    toggleServiceVerification,
  } = useAdminStore();
  const { toast } = useToast();

  const [search, setSearch] = React.useState("");
  const [categoryFilter, setCategoryFilter] = React.useState("all");
  const [verifiedFilter, setVerifiedFilter] = React.useState("all");

  const [formOpen, setFormOpen] = React.useState(false);
  const [editing, setEditing] = React.useState<ServicePlace | null>(null);
  const [deleting, setDeleting] = React.useState<ServicePlace | null>(null);

  const canManage = can("services:manage");

  const {
    register,
    handleSubmit,
    reset,
    setValue,
    watch,
    formState: { errors },
  } = useForm<ServicePlaceFormValues>({
    resolver: zodResolver(servicePlaceSchema),
    defaultValues: {
      name: "",
      category: "Restaurant",
      location: "",
      region: "Khyber Pakhtunkhwa",
      latitude: 34.909,
      longitude: 73.651,
      contactPhone: "",
      rating: 4.5,
      openingHours: "08:00 – 22:00",
      description: "",
      associatedDestinationOrRoute: "Naran Valley Hub",
      verificationStatus: "Verified",
    },
  });

  React.useEffect(() => {
    if (editing) {
      reset({
        name: editing.name,
        category: editing.category,
        location: editing.location,
        region: editing.region,
        latitude: editing.latitude,
        longitude: editing.longitude,
        contactPhone: editing.contactPhone ?? "",
        rating: editing.rating,
        openingHours: editing.openingHours ?? "",
        description: editing.description,
        associatedDestinationOrRoute: editing.associatedDestinationOrRoute,
        verificationStatus: editing.verificationStatus,
      });
    } else {
      reset({
        name: "",
        category: "Restaurant",
        location: "",
        region: "Khyber Pakhtunkhwa",
        latitude: 34.909,
        longitude: 73.651,
        contactPhone: "",
        rating: 4.5,
        openingHours: "08:00 – 22:00",
        description: "",
        associatedDestinationOrRoute: "Naran Valley Hub",
        verificationStatus: "Verified",
      });
    }
  }, [editing, formOpen, reset]);

  const filtered = React.useMemo(() => {
    const q = search.trim().toLowerCase();
    return services.filter((s) => {
      if (
        q &&
        !s.name.toLowerCase().includes(q) &&
        !s.location.toLowerCase().includes(q) &&
        !s.associatedDestinationOrRoute.toLowerCase().includes(q)
      ) {
        return false;
      }
      if (categoryFilter !== "all" && s.category !== categoryFilter) return false;
      if (verifiedFilter !== "all" && s.verificationStatus !== verifiedFilter)
        return false;
      return true;
    });
  }, [services, search, categoryFilter, verifiedFilter]);

  const onSubmit = (values: ServicePlaceFormValues) => {
    if (editing) {
      updateService(editing.id, values);
      toast({
        title: "Service updated",
        description: `${values.name} updated in local demo store.`,
        variant: "success",
      });
    } else {
      createService(values);
      toast({
        title: "Service added",
        description: `${values.name} added to route support directory.`,
        variant: "success",
      });
    }
    setFormOpen(false);
    setEditing(null);
  };

  const columns: ColumnDef<ServicePlace>[] = [
    {
      accessorKey: "name",
      header: "Place & Location",
      cell: ({ row }) => (
        <div>
          <div className="font-semibold">{row.original.name}</div>
          <div className="text-[11px] text-muted-foreground">
            {row.original.location}, {row.original.region}
          </div>
        </div>
      ),
    },
    {
      accessorKey: "category",
      header: "Category",
      cell: ({ row }) => <Badge variant="info">{row.original.category}</Badge>,
    },
    {
      accessorKey: "associatedDestinationOrRoute",
      header: "Corridor / Spot",
      cell: ({ row }) => (
        <span className="text-xs text-muted-foreground">
          {row.original.associatedDestinationOrRoute}
        </span>
      ),
    },
    {
      accessorKey: "contactPhone",
      header: "Contact / Hours",
      cell: ({ row }) => (
        <div className="text-xs">
          <div className="inline-flex items-center gap-1 font-mono">
            <Phone className="h-3 w-3 text-muted-foreground" />
            {row.original.contactPhone || "N/A"}
          </div>
          <div className="text-[11px] text-muted-foreground">
            {row.original.openingHours || "Hours unspecified"}
          </div>
        </div>
      ),
    },
    {
      accessorKey: "rating",
      header: "Rating",
      cell: ({ row }) => (
        <span className="inline-flex items-center gap-1 font-mono text-xs">
          <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
          {row.original.rating.toFixed(1)}
        </span>
      ),
    },
    {
      accessorKey: "verificationStatus",
      header: "Verification",
      cell: ({ row }) => (
        <div className="flex items-center gap-1.5">
          <Badge
            variant={
              row.original.verificationStatus === "Verified"
                ? "success"
                : "warning"
            }
          >
            {row.original.verificationStatus}
          </Badge>
          {row.original.isDemoData && (
            <Badge variant="demo" className="text-[10px]">
              Sample
            </Badge>
          )}
        </div>
      ),
    },
    {
      id: "actions",
      header: "Actions",
      enableSorting: false,
      cell: ({ row }) => {
        const s = row.original;
        if (!canManage) return <span className="text-xs text-muted-foreground">View only</span>;
        return (
          <div className="flex items-center gap-1">
            <Button
              variant="ghost"
              size="icon"
              onClick={() => toggleServiceVerification(s.id)}
              title="Toggle verification"
            >
              <CheckCircle2 className="h-4 w-4 text-emerald-600" />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              onClick={() => {
                setEditing(s);
                setFormOpen(true);
              }}
              title="Edit service"
            >
              <Edit3 className="h-4 w-4" />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              className="text-destructive"
              onClick={() => setDeleting(s)}
              title="Delete service"
            >
              <Trash2 className="h-4 w-4" />
            </Button>
          </div>
        );
      },
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Restaurants & Route Services"
        description="Manage dining, accommodations, fuel stations, hospitals, 1122 emergency posts, and mechanics along tourist routes."
        actions={
          canManage ? (
            <Button
              onClick={() => {
                setEditing(null);
                setFormOpen(true);
              }}
            >
              <Plus className="h-4 w-4" />
              Add Service
            </Button>
          ) : undefined
        }
      />

      <Card>
        <CardContent className="grid gap-3 p-4 sm:grid-cols-3">
          <div className="relative">
            <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search service, location, route…"
              className="pl-8"
            />
          </div>
          <Select value={categoryFilter} onValueChange={setCategoryFilter}>
            <SelectTrigger>
              <SelectValue placeholder="All Categories" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Categories</SelectItem>
              {SERVICE_CATEGORIES.map((c) => (
                <SelectItem key={c} value={c}>
                  {c}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <Select value={verifiedFilter} onValueChange={setVerifiedFilter}>
            <SelectTrigger>
              <SelectValue placeholder="All Verification States" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Verification States</SelectItem>
              <SelectItem value="Verified">Verified</SelectItem>
              <SelectItem value="Unverified">Unverified</SelectItem>
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      <Tabs defaultValue="table">
        <TabsList>
          <TabsTrigger value="table" className="gap-1.5">
            <TableProperties className="h-3.5 w-3.5" />
            Services Directory ({filtered.length})
          </TabsTrigger>
          <TabsTrigger value="map" className="gap-1.5">
            <MapIcon className="h-3.5 w-3.5" />
            Map Overlay
          </TabsTrigger>
        </TabsList>

        <TabsContent value="table">
          <DataTable columns={columns} data={filtered} />
        </TabsContent>

        <TabsContent value="map">
          <InteractiveMap
            heightClassName="h-[480px]"
            markers={filtered.map((s) => ({
              id: s.id,
              lat: s.latitude,
              lng: s.longitude,
              title: s.name,
              subtitle: `${s.category} · ${s.location}`,
              kind: "service",
              badgeText: s.verificationStatus,
            }))}
          />
        </TabsContent>
      </Tabs>

      {/* Add / Edit Service Modal */}
      <Dialog open={formOpen} onOpenChange={setFormOpen}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>
              {editing ? `Edit ${editing.name}` : "Add Route Service / Facility"}
            </DialogTitle>
            <DialogDescription>
              Essential traveler support points along Pakistan tourism routes.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="srv-name">Service Name *</Label>
                <Input id="srv-name" {...register("name")} />
                {errors.name && (
                  <p className="text-xs text-destructive">{errors.name.message}</p>
                )}
              </div>
              <div className="space-y-1.5">
                <Label>Category *</Label>
                <Select
                  value={watch("category")}
                  onValueChange={(v) =>
                    setValue("category", v as ServicePlaceFormValues["category"])
                  }
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {SERVICE_CATEGORIES.map((c) => (
                      <SelectItem key={c} value={c}>
                        {c}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="srv-loc">Location / Street *</Label>
                <Input id="srv-loc" {...register("location")} />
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
                <Label htmlFor="srv-lat">Latitude *</Label>
                <Input
                  id="srv-lat"
                  type="number"
                  step="0.0001"
                  {...register("latitude")}
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="srv-lng">Longitude *</Label>
                <Input
                  id="srv-lng"
                  type="number"
                  step="0.0001"
                  {...register("longitude")}
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="srv-phone">Contact Phone</Label>
                <Input id="srv-phone" {...register("contactPhone")} />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="srv-hours">Opening Hours</Label>
                <Input id="srv-hours" {...register("openingHours")} />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="srv-route">Associated Spot / Route *</Label>
                <Input
                  id="srv-route"
                  {...register("associatedDestinationOrRoute")}
                />
              </div>
              <div className="space-y-1.5">
                <Label>Verification Status</Label>
                <Select
                  value={watch("verificationStatus")}
                  onValueChange={(v) =>
                    setValue(
                      "verificationStatus",
                      v as "Verified" | "Unverified"
                    )
                  }
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="Verified">Verified</SelectItem>
                    <SelectItem value="Unverified">Unverified</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="srv-desc">Description *</Label>
              <Textarea id="srv-desc" rows={2} {...register("description")} />
              {errors.description && (
                <p className="text-xs text-destructive">
                  {errors.description.message}
                </p>
              )}
            </div>
            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setFormOpen(false)}
              >
                Cancel
              </Button>
              <Button type="submit">
                {editing ? "Save Changes" : "Create Service"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Delete Confirmation */}
      <AlertDialog
        open={Boolean(deleting)}
        onOpenChange={(o) => !o && setDeleting(null)}
      >
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Delete Service?</AlertDialogTitle>
            <AlertDialogDescription>
              Remove <strong>{deleting?.name}</strong> from the route services
              directory?
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction
              onClick={() => {
                if (deleting) {
                  deleteService(deleting.id);
                  toast({
                    title: "Service deleted",
                    description: `${deleting.name} removed.`,
                    variant: "warning",
                  });
                  setDeleting(null);
                }
              }}
            >
              Delete
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}
