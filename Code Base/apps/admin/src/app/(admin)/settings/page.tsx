"use client";

import * as React from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import {
  Check,
  Plus,
  RotateCcw,
  Save,
  Shield,
  UserPlus,
} from "lucide-react";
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
import { Switch } from "@/components/ui/switch";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { useToast } from "@/components/ui/toast";
import { ROLE_LABELS, ROLE_PERMISSIONS } from "@/lib/constants";
import { formatDateShort } from "@/lib/utils";
import { adminCreateSchema, type AdminCreateFormValues } from "@/schemas";
import type { AdminRole, PlatformSettings } from "@/types";

export default function AdminSettingsPage() {
  const {
    session,
    adminAccounts,
    settings,
    can,
    createAdminAccount,
    updateAdminAccount,
    updateSettings,
    resetDemoStore,
  } = useAdminStore();
  const { toast } = useToast();

  const [localSettings, setLocalSettings] =
    React.useState<PlatformSettings>(settings);
  const [createOpen, setCreateOpen] = React.useState(false);

  React.useEffect(() => {
    setLocalSettings(settings);
  }, [settings]);

  const canManageAdmins = can("admins:manage");
  const canManageSettings = can("settings:manage");

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    reset,
    formState: { errors },
  } = useForm<AdminCreateFormValues>({
    resolver: zodResolver(adminCreateSchema),
    defaultValues: { name: "", email: "", role: "MODERATOR" },
  });

  const onCreateAdmin = (values: AdminCreateFormValues) => {
    createAdminAccount(values);
    toast({
      title: "Administrator provisioned (Demo)",
      description: `${values.name} added as ${ROLE_LABELS[values.role]}.`,
      variant: "success",
    });
    reset();
    setCreateOpen(false);
  };

  const handleSaveSettings = (e: React.FormEvent) => {
    e.preventDefault();
    updateSettings(localSettings);
    toast({
      title: "Platform settings saved",
      description: "Configuration updated and logged in audit trail.",
      variant: "success",
    });
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Admin Settings & RBAC Permissions"
        description="Manage your administrator profile, role-based access control, spatial safety thresholds, and demo store utilities."
      />

      <Tabs defaultValue="profile">
        <TabsList>
          <TabsTrigger value="profile">My Profile</TabsTrigger>
          <TabsTrigger value="admins">
            Admins &amp; Roles ({adminAccounts.length})
          </TabsTrigger>
          <TabsTrigger value="platform">
            Platform &amp; Notifications
          </TabsTrigger>
        </TabsList>

        {/* PROFILE TAB */}
        <TabsContent value="profile" className="grid gap-5 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Administrator Profile</CardTitle>
              <CardDescription>
                Demo profile (this panel has no login)
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4 text-xs">
              <div className="flex items-center gap-3.5">
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-primary text-sm font-bold text-primary-foreground">
                  {session.name
                    .split(" ")
                    .map((w) => w[0])
                    .join("")
                    .slice(0, 2)
                    .toUpperCase()}
                </div>
                <div>
                  <p className="text-sm font-bold">{session.name}</p>
                  <p className="text-muted-foreground">{session.email}</p>
                  <Badge variant="info" className="mt-1">
                    {ROLE_LABELS[session.role]}
                  </Badge>
                </div>
              </div>

              <div className="rounded-xl border border-border bg-muted/30 p-3.5">
                <p className="font-semibold">Assigned Role Permissions</p>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {ROLE_PERMISSIONS[session.role].map((perm) => (
                    <Badge key={perm} variant="outline" className="font-mono text-[10px]">
                      {perm}
                    </Badge>
                  ))}
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* ADMINS & RBAC TAB */}
        <TabsContent value="admins" className="space-y-5">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-sm font-bold">Administrator Directory</h2>
              <p className="text-xs text-muted-foreground">
                {canManageAdmins
                  ? "Super Admin access: provision accounts, change roles, or deactivate admins."
                  : "Read-only view. Only Super Admins can modify administrator accounts."}
              </p>
            </div>
            {canManageAdmins && (
              <Button size="sm" onClick={() => setCreateOpen(true)}>
                <UserPlus className="h-4 w-4" />
                Add Administrator
              </Button>
            )}
          </div>

          <div className="grid gap-4 md:grid-cols-3">
            {adminAccounts.map((acc) => (
              <Card key={acc.id}>
                <CardHeader className="pb-2">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <CardTitle className="text-sm">{acc.name}</CardTitle>
                      <CardDescription>{acc.email}</CardDescription>
                    </div>
                    <Badge
                      variant={acc.status === "ACTIVE" ? "success" : "danger"}
                    >
                      {acc.status}
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent className="space-y-3 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="text-muted-foreground">Role</span>
                    {canManageAdmins ? (
                      <Select
                        value={acc.role}
                        onValueChange={(r) => {
                          updateAdminAccount(acc.id, { role: r as AdminRole });
                          toast({
                            title: "Role updated",
                            description: `${acc.name} set to ${ROLE_LABELS[r as AdminRole]}.`,
                            variant: "success",
                          });
                        }}
                      >
                        <SelectTrigger className="h-7 w-[140px] text-xs">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="SUPER_ADMIN">Super Admin</SelectItem>
                          <SelectItem value="ADMIN">Admin</SelectItem>
                          <SelectItem value="MODERATOR">Moderator</SelectItem>
                        </SelectContent>
                      </Select>
                    ) : (
                      <Badge variant="outline">{ROLE_LABELS[acc.role]}</Badge>
                    )}
                  </div>

                  <p className="text-[11px] text-muted-foreground">
                    Created {formatDateShort(acc.createdAt)}
                  </p>

                  {canManageAdmins && acc.email !== session.email && (
                    <Button
                      variant="outline"
                      size="sm"
                      className="w-full"
                      onClick={() =>
                        updateAdminAccount(acc.id, {
                          status: acc.status === "ACTIVE" ? "INACTIVE" : "ACTIVE",
                        })
                      }
                    >
                      {acc.status === "ACTIVE" ? "Deactivate" : "Activate"}
                    </Button>
                  )}
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Role Permission Matrix */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-sm">
                <Shield className="h-4 w-4 text-accent" />
                Role-Based Access Control (RBAC) Matrix
              </CardTitle>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b text-muted-foreground">
                    <th className="py-2 pr-4">Capability</th>
                    <th className="px-4 py-2">Super Admin</th>
                    <th className="px-4 py-2">Admin</th>
                    <th className="px-4 py-2">Moderator</th>
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {[
                    {
                      label: "Verification Queue & Reports Moderation",
                      roles: ["SUPER_ADMIN", "ADMIN", "MODERATOR"],
                    },
                    {
                      label: "Tourist Spots & Destinations CRUD",
                      roles: ["SUPER_ADMIN", "ADMIN"],
                    },
                    {
                      label: "Publish Safety Hazards & View Location Audits",
                      roles: ["SUPER_ADMIN", "ADMIN"],
                    },
                    {
                      label: "Suspend Users & View Audit Logs",
                      roles: ["SUPER_ADMIN", "ADMIN"],
                    },
                    {
                      label: "Approve Refunds, Manage Admins & Platform Settings",
                      roles: ["SUPER_ADMIN"],
                    },
                  ].map((row) => (
                    <tr key={row.label}>
                      <td className="py-2.5 pr-4 font-medium">{row.label}</td>
                      {(["SUPER_ADMIN", "ADMIN", "MODERATOR"] as AdminRole[]).map(
                        (r) => (
                          <td key={r} className="px-4 py-2.5">
                            {row.roles.includes(r) ? (
                              <Check className="h-4 w-4 text-emerald-600" />
                            ) : (
                              <span className="text-muted-foreground">—</span>
                            )}
                          </td>
                        )
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>
        </TabsContent>

        {/* PLATFORM & NOTIFICATIONS TAB */}
        <TabsContent value="platform">
          <form onSubmit={handleSaveSettings} className="grid gap-5 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Safety &amp; Verification Configuration</CardTitle>
                <CardDescription>
                  Thresholds synchronized with PostGIS and AI verification services
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4 text-xs">
                <div className="space-y-1.5">
                  <Label htmlFor="set-radius">
                    PostGIS Spatial Eviction Radius (meters)
                  </Label>
                  <Input
                    id="set-radius"
                    type="number"
                    disabled={!canManageSettings}
                    value={localSettings.spatialEvictionRadiusMeters}
                    onChange={(e) =>
                      setLocalSettings((s) => ({
                        ...s,
                        spatialEvictionRadiusMeters: Number(e.target.value) || 300,
                      }))
                    }
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="set-lead">Hazard Alert Lead Window (hours)</Label>
                  <Input
                    id="set-lead"
                    type="number"
                    disabled={!canManageSettings}
                    value={localSettings.hazardAlertLeadHours}
                    onChange={(e) =>
                      setLocalSettings((s) => ({
                        ...s,
                        hazardAlertLeadHours: Number(e.target.value) || 24,
                      }))
                    }
                  />
                </div>
                <div className="flex items-center justify-between rounded-lg border p-3">
                  <div>
                    <p className="font-semibold">Require Dual-Source Verification</p>
                    <p className="text-muted-foreground">
                      Enforce 2+ sources or local guide check before approval
                    </p>
                  </div>
                  <Switch
                    disabled={!canManageSettings}
                    checked={localSettings.requireDualSourceVerification}
                    onCheckedChange={(v) =>
                      setLocalSettings((s) => ({
                        ...s,
                        requireDualSourceVerification: v,
                      }))
                    }
                  />
                </div>
                <div className="flex items-center justify-between rounded-lg border p-3">
                  <div>
                    <p className="font-semibold">Guardian Safety Monitoring Access</p>
                    <p className="text-muted-foreground">
                      Allow authorized guardians to request consent-gated pings
                    </p>
                  </div>
                  <Switch
                    disabled={!canManageSettings}
                    checked={localSettings.enableGuardianLocationAccess}
                    onCheckedChange={(v) =>
                      setLocalSettings((s) => ({
                        ...s,
                        enableGuardianLocationAccess: v,
                      }))
                    }
                  />
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Notification Preferences &amp; Demo Store</CardTitle>
                <CardDescription>
                  Control operator alerts and prototype local storage state
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4 text-xs">
                <div className="flex items-center justify-between rounded-lg border p-3">
                  <div>
                    <p className="font-semibold">Critical Hazard Alerts</p>
                    <p className="text-muted-foreground">
                      Highlight critical landslides and road closures immediately
                    </p>
                  </div>
                  <Switch
                    disabled={!canManageSettings}
                    checked={localSettings.notifyCriticalHazards}
                    onCheckedChange={(v) =>
                      setLocalSettings((s) => ({
                        ...s,
                        notifyCriticalHazards: v,
                      }))
                    }
                  />
                </div>
                <div className="flex items-center justify-between rounded-lg border p-3">
                  <div>
                    <p className="font-semibold">High-Confidence AI Candidates</p>
                    <p className="text-muted-foreground">
                      Notify moderators when M3 credibility exceeds 90%
                    </p>
                  </div>
                  <Switch
                    disabled={!canManageSettings}
                    checked={localSettings.notifyHighConfidenceCandidates}
                    onCheckedChange={(v) =>
                      setLocalSettings((s) => ({
                        ...s,
                        notifyHighConfidenceCandidates: v,
                      }))
                    }
                  />
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2 border-t pt-4">
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      resetDemoStore();
                      toast({
                        title: "Demo store reset",
                        description: "All sample records restored to initial defaults.",
                      });
                    }}
                  >
                    <RotateCcw className="h-3.5 w-3.5" />
                    Reset Demo Data
                  </Button>

                  {canManageSettings && (
                    <Button type="submit" size="sm">
                      <Save className="h-3.5 w-3.5" />
                      Save Settings
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>
          </form>
        </TabsContent>
      </Tabs>

      {/* Add Admin Modal */}
      <Dialog open={createOpen} onOpenChange={setCreateOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Provision New Administrator</DialogTitle>
            <DialogDescription>
              Assign an UNMAPPED administrative role. Recorded in audit logs.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleSubmit(onCreateAdmin)} className="space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="adm-name">Full Name</Label>
              <Input id="adm-name" {...register("name")} />
              {errors.name && (
                <p className="text-xs text-destructive">{errors.name.message}</p>
              )}
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="adm-email">Work Email</Label>
              <Input id="adm-email" type="email" {...register("email")} />
              {errors.email && (
                <p className="text-xs text-destructive">{errors.email.message}</p>
              )}
            </div>
            <div className="space-y-1.5">
              <Label>Role</Label>
              <Select
                value={watch("role")}
                onValueChange={(v) => setValue("role", v as AdminRole)}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="SUPER_ADMIN">Super Admin</SelectItem>
                  <SelectItem value="ADMIN">Admin</SelectItem>
                  <SelectItem value="MODERATOR">Moderator</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setCreateOpen(false)}
              >
                Cancel
              </Button>
              <Button type="submit">
                <Plus className="h-4 w-4" />
                Create Admin
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
}
