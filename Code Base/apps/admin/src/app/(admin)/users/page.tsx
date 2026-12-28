"use client";

import * as React from "react";
import type { ColumnDef } from "@tanstack/react-table";
import {
  Eye,
  Lock,
  Navigation,
  Search,
  UserCheck,
  UserX,
  UsersRound,
} from "lucide-react";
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
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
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
import { formatDateShort, formatDateTime } from "@/lib/utils";
import type { JourneyRecord, PlatformUser } from "@/types";

export default function UsersAndGroupsPage() {
  const {
    users,
    groups,
    journeys,
    can,
    toggleUserStatus,
  } = useAdminStore();
  const { toast } = useToast();

  const [userSearch, setUserSearch] = React.useState("");
  const [userStatusFilter, setUserStatusFilter] = React.useState("all");
  const [viewingUser, setViewingUser] = React.useState<PlatformUser | null>(null);
  const [confirmSuspendUser, setConfirmSuspendUser] =
    React.useState<PlatformUser | null>(null);

  const [viewingJourney, setViewingJourney] =
    React.useState<JourneyRecord | null>(null);

  const canSuspend = can("users:suspend");

  const filteredUsers = React.useMemo(() => {
    const q = userSearch.trim().toLowerCase();
    return users.filter((u) => {
      if (
        q &&
        !u.name.toLowerCase().includes(q) &&
        !u.email.toLowerCase().includes(q)
      )
        return false;
      if (userStatusFilter !== "all" && u.status !== userStatusFilter)
        return false;
      return true;
    });
  }, [users, userSearch, userStatusFilter]);

  const userColumns: ColumnDef<PlatformUser>[] = [
    {
      accessorKey: "name",
      header: "Traveler",
      cell: ({ row }) => (
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-xs font-bold text-primary">
            {row.original.name
              .split(" ")
              .map((w) => w[0])
              .join("")
              .slice(0, 2)}
          </div>
          <div>
            <div className="font-semibold">{row.original.name}</div>
            <div className="text-[11px] text-muted-foreground">
              {row.original.email}
            </div>
          </div>
        </div>
      ),
    },
    {
      accessorKey: "status",
      header: "Account Status",
      cell: ({ row }) => (
        <Badge
          variant={
            row.original.status === "Active"
              ? "success"
              : row.original.status === "Suspended"
                ? "danger"
                : "warning"
          }
        >
          {row.original.status}
        </Badge>
      ),
    },
    {
      accessorKey: "totalJourneys",
      header: "Journeys",
      cell: ({ row }) => (
        <span className="font-mono text-xs">{row.original.totalJourneys}</span>
      ),
    },
    {
      accessorKey: "lastActiveAt",
      header: "Last Active",
      cell: ({ row }) => (
        <span className="text-xs text-muted-foreground">
          {formatDateShort(row.original.lastActiveAt)}
        </span>
      ),
    },
    {
      id: "actions",
      header: "Actions",
      enableSorting: false,
      cell: ({ row }) => {
        const u = row.original;
        return (
          <div className="flex items-center gap-1">
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setViewingUser(u)}
              title="View profile"
            >
              <Eye className="h-4 w-4" />
            </Button>
            {canSuspend && (
              <Button
                variant="ghost"
                size="sm"
                className={
                  u.status === "Suspended"
                    ? "text-emerald-600"
                    : "text-destructive"
                }
                onClick={() => setConfirmSuspendUser(u)}
              >
                {u.status === "Suspended" ? (
                  <>
                    <UserCheck className="h-3.5 w-3.5" />
                    Reactivate
                  </>
                ) : (
                  <>
                    <UserX className="h-3.5 w-3.5" />
                    Suspend
                  </>
                )}
              </Button>
            )}
          </div>
        );
      },
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Users, Groups & Journey Monitoring"
        description="Manage traveler accounts, shared expedition groups, and journeys planned in the app."
      />

      {/* Privacy Notice */}
      <div className="flex items-start gap-3 rounded-xl border border-blue-200 bg-blue-50/70 p-4 text-xs text-blue-950 dark:border-blue-900 dark:bg-blue-950/30 dark:text-blue-200">
        <Lock className="mt-0.5 h-4 w-4 shrink-0 text-blue-600" />
        <div>
          <span className="font-semibold">
            Privacy-First Location Governance:
          </span>{" "}
          Live location is shared only with the family contact the traveller
          chose in the app. It is never sent to this panel.
        </div>
      </div>

      <Tabs defaultValue="users">
        <TabsList>
          <TabsTrigger value="users">Users ({users.length})</TabsTrigger>
          <TabsTrigger value="groups">Travel Groups ({groups.length})</TabsTrigger>
          <TabsTrigger value="journeys">
            Journey Monitoring ({journeys.length})
          </TabsTrigger>
        </TabsList>

        {/* USERS TAB */}
        <TabsContent value="users" className="space-y-4">
          <Card>
            <CardContent className="grid gap-3 p-4 sm:grid-cols-2">
              <div className="relative">
                <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
                <Input
                  value={userSearch}
                  onChange={(e) => setUserSearch(e.target.value)}
                  placeholder="Search user name or email…"
                  className="pl-8"
                />
              </div>
              <Select
                value={userStatusFilter}
                onValueChange={setUserStatusFilter}
              >
                <SelectTrigger>
                  <SelectValue placeholder="All Statuses" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Statuses</SelectItem>
                  <SelectItem value="Active">Active</SelectItem>
                  <SelectItem value="Suspended">Suspended</SelectItem>
                </SelectContent>
              </Select>
            </CardContent>
          </Card>

          <DataTable columns={userColumns} data={filteredUsers} />
        </TabsContent>

        {/* GROUPS TAB */}
        <TabsContent value="groups" className="grid gap-4 md:grid-cols-3">
          {groups.map((grp) => (
            <Card key={grp.id}>
              <CardHeader>
                <div className="flex items-start justify-between gap-2">
                  <CardTitle className="flex items-center gap-2 text-sm">
                    <UsersRound className="h-4 w-4 text-accent" />
                    {grp.name}
                  </CardTitle>
                  <Badge
                    variant={grp.status === "Active" ? "success" : "secondary"}
                  >
                    {grp.status}
                  </Badge>
                </div>
                <CardDescription>
                  Owner: {grp.ownerName} · {grp.members.length} participants
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3 text-xs">
                <div className="rounded-lg bg-muted/40 p-2.5">
                  <span className="text-muted-foreground">Journey:</span>{" "}
                  <span className="font-medium">
                    {grp.associatedJourneyName}
                  </span>
                </div>
                <div className="space-y-1.5">
                  {grp.members.map((m) => (
                    <div
                      key={m.id}
                      className="flex items-center justify-between rounded border border-border/60 px-2.5 py-1.5"
                    >
                      <span>{m.name}</span>
                      <Badge
                        variant={m.role === "Guardian" ? "info" : "outline"}
                        className="text-[10px]"
                      >
                        {m.role}
                      </Badge>
                    </div>
                  ))}
                </div>
                <p className="text-[11px] text-muted-foreground">
                  Created {formatDateShort(grp.createdAt)}
                </p>
              </CardContent>
            </Card>
          ))}
        </TabsContent>

        {/* JOURNEYS TAB */}
        <TabsContent value="journeys" className="grid gap-4 md:grid-cols-2">
          {journeys.map((j) => (
            <Card key={j.id}>
              <CardHeader>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <CardTitle className="flex items-center gap-2 text-sm">
                      <Navigation className="h-4 w-4 text-accent" />
                      {j.title}
                    </CardTitle>
                    <CardDescription>
                      Owner: {j.ownerName} ·{" "}
                      {j.groupName
                        ? `${j.groupName} (${j.groupMemberCount} members)`
                        : "Solo traveler"}
                    </CardDescription>
                  </div>
                  <Badge
                    variant={
                      j.status === "Active"
                        ? "success"
                        : j.status === "Paused"
                          ? "warning"
                          : "secondary"
                    }
                  >
                    {j.status}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent className="space-y-3 text-xs">
                <div className="grid grid-cols-2 gap-2 rounded-lg bg-muted/40 p-3">
                  <div>
                    <span className="text-muted-foreground">Corridor:</span>
                    <p className="font-medium">
                      {j.startLocation} → {j.destination}
                    </p>
                  </div>
                  <div>
                    <span className="text-muted-foreground">Next Stop:</span>
                    <p className="font-medium">{j.nextPlannedStop}</p>
                  </div>
                  <div>
                    <span className="text-muted-foreground">Duration:</span>
                    <p className="font-mono">{j.plannedDays} days</p>
                  </div>
                  <div>
                    <span className="text-muted-foreground">Last Updated:</span>
                    <p>{formatDateTime(j.lastLocationUpdateAt)}</p>
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-1.5">
                    <Badge variant="secondary" className="text-[10px]">
                      Location Hidden
                    </Badge>
                  </div>

                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setViewingJourney(j)}
                  >
                    Inspect Journey
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </TabsContent>
      </Tabs>

      {/* User Profile Modal */}
      <Dialog
        open={Boolean(viewingUser)}
        onOpenChange={(o) => !o && setViewingUser(null)}
      >
        {viewingUser && (
          <DialogContent className="max-w-md">
            <DialogHeader>
              <DialogTitle>{viewingUser.name}</DialogTitle>
              <DialogDescription>{viewingUser.email}</DialogDescription>
            </DialogHeader>
            <div className="space-y-2 text-xs">
              <div className="flex justify-between border-b py-1.5">
                <span className="text-muted-foreground">Status</span>
                <Badge
                  variant={
                    viewingUser.status === "Active" ? "success" : "danger"
                  }
                >
                  {viewingUser.status}
                </Badge>
              </div>
              <div className="flex justify-between border-b py-1.5">
                <span className="text-muted-foreground">Registered</span>
                <span>{formatDateShort(viewingUser.registeredAt)}</span>
              </div>
              <div className="flex justify-between border-b py-1.5">
                <span className="text-muted-foreground">Total Journeys</span>
                <span className="font-mono">{viewingUser.totalJourneys}</span>
              </div>
              <div className="flex justify-between border-b py-1.5">
                <span className="text-muted-foreground">Reviews Written</span>
                <span className="font-mono">{viewingUser.reviewsCount}</span>
              </div>
            </div>
          </DialogContent>
        )}
      </Dialog>

      {/* Suspend / Reactivate Confirmation */}
      <AlertDialog
        open={Boolean(confirmSuspendUser)}
        onOpenChange={(o) => !o && setConfirmSuspendUser(null)}
      >
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>
              {confirmSuspendUser?.status === "Suspended"
                ? "Reactivate Traveler Account?"
                : "Suspend Traveler Account?"}
            </AlertDialogTitle>
            <AlertDialogDescription>
              This changes account access for{" "}
              <strong>{confirmSuspendUser?.name}</strong> and writes an
              immutable entry to Audit Logs.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction
              onClick={() => {
                if (confirmSuspendUser) {
                  toggleUserStatus(confirmSuspendUser.id);
                  toast({
                    title: "Account status updated",
                    description: `${confirmSuspendUser.name} updated.`,
                    variant: "warning",
                  });
                  setConfirmSuspendUser(null);
                }
              }}
            >
              Confirm
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>

      {/* Journey Detail & Privacy-Gated Location Inspection */}
      <Dialog
        open={Boolean(viewingJourney)}
        onOpenChange={(o) => !o && setViewingJourney(null)}
      >
        {viewingJourney && (
          <DialogContent className="max-w-xl">
            <DialogHeader>
              <DialogTitle>{viewingJourney.title}</DialogTitle>
              <DialogDescription>
                {viewingJourney.startLocation} → {viewingJourney.destination} ·{" "}
                Status: {viewingJourney.status}
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-4 text-xs">
              <div className="grid grid-cols-2 gap-3 rounded-xl border bg-muted/30 p-3">
                <div>
                  <span className="text-muted-foreground">Journey Owner</span>
                  <p className="font-semibold">{viewingJourney.ownerName}</p>
                </div>
                <div>
                  <span className="text-muted-foreground">Next Planned Stop</span>
                  <p className="font-semibold">{viewingJourney.nextPlannedStop}</p>
                </div>
                <div>
                  <span className="text-muted-foreground">Started</span>
                  <p>{formatDateTime(viewingJourney.startedAt)}</p>
                </div>
              </div>

              <div className="flex items-start gap-2.5 rounded-xl border border-slate-300 bg-muted/50 p-3.5">
                <Lock className="mt-0.5 h-4 w-4 shrink-0 text-muted-foreground" />
                <div>
                  <p className="font-semibold">Live Location Is Private</p>
                  <p className="mt-0.5 text-muted-foreground">
                    Live location is shared only with the family contact the
                    traveller chose. It is never sent to this panel.
                  </p>
                </div>
              </div>
            </div>
          </DialogContent>
        )}
      </Dialog>
    </div>
  );
}
