"use client";

import * as React from "react";
import type { ColumnDef } from "@tanstack/react-table";
import { Eye, Lock, Search } from "lucide-react";
import { useAdminStore } from "@/components/providers/admin-store-provider";
import { DataTable } from "@/components/shared/data-table";
import { PageHeader } from "@/components/shared/page-header";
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
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { formatDateTime } from "@/lib/utils";
import type { AuditLogEntry } from "@/types";

export default function AuditLogsPage() {
  const { auditLogs } = useAdminStore();

  const [search, setSearch] = React.useState("");
  const [actionFilter, setActionFilter] = React.useState("all");
  const [adminFilter, setAdminFilter] = React.useState("all");
  const [fromDate, setFromDate] = React.useState("");
  const [toDate, setToDate] = React.useState("");
  const [viewingLog, setViewingLog] = React.useState<AuditLogEntry | null>(null);

  const uniqueActions = React.useMemo(
    () => Array.from(new Set(auditLogs.map((l) => l.actionType))),
    [auditLogs]
  );
  const uniqueAdmins = React.useMemo(
    () => Array.from(new Set(auditLogs.map((l) => l.adminEmail))),
    [auditLogs]
  );

  const filtered = React.useMemo(() => {
    const q = search.trim().toLowerCase();
    return auditLogs.filter((log) => {
      if (
        q &&
        !log.summary.toLowerCase().includes(q) &&
        !log.affectedRecord.toLowerCase().includes(q) &&
        !log.adminEmail.toLowerCase().includes(q)
      ) {
        return false;
      }
      if (actionFilter !== "all" && log.actionType !== actionFilter)
        return false;
      if (adminFilter !== "all" && log.adminEmail !== adminFilter) return false;
      if (fromDate) {
        const ts = new Date(log.timestamp).getTime();
        const start = new Date(fromDate).getTime();
        if (ts < start) return false;
      }
      if (toDate) {
        const ts = new Date(log.timestamp).getTime();
        const end = new Date(`${toDate}T23:59:59Z`).getTime();
        if (ts > end) return false;
      }
      return true;
    });
  }, [auditLogs, search, actionFilter, adminFilter, fromDate, toDate]);

  const columns: ColumnDef<AuditLogEntry>[] = [
    {
      accessorKey: "timestamp",
      header: "Timestamp",
      cell: ({ row }) => (
        <span className="font-mono text-xs text-muted-foreground">
          {formatDateTime(row.original.timestamp)}
        </span>
      ),
    },
    {
      accessorKey: "actionType",
      header: "Action",
      cell: ({ row }) => (
        <Badge
          variant={
            row.original.actionType.includes("REJECT") ||
            row.original.actionType.includes("SUSPEND") ||
            row.original.actionType.includes("DELETE")
              ? "danger"
              : row.original.actionType.includes("HAZARD") ||
                  row.original.actionType.includes("LOCATION")
                ? "warning"
                : "info"
          }
          className="font-mono text-[10px]"
        >
          {row.original.actionType}
        </Badge>
      ),
    },
    {
      accessorKey: "adminEmail",
      header: "Administrator",
      cell: ({ row }) => (
        <div className="text-xs">
          <div className="font-medium">{row.original.adminEmail}</div>
          <div className="font-mono text-[10px] text-muted-foreground">
            {row.original.adminId} · {row.original.adminRole}
          </div>
        </div>
      ),
    },
    {
      accessorKey: "affectedRecord",
      header: "Affected Record & Summary",
      cell: ({ row }) => (
        <div className="max-w-[360px]">
          <div className="truncate text-xs font-semibold">
            {row.original.affectedRecord}
          </div>
          <div className="truncate text-[11px] text-muted-foreground">
            {row.original.summary}
          </div>
        </div>
      ),
    },
    {
      accessorKey: "ipAddress",
      header: "Origin IP",
      cell: ({ row }) => (
        <span className="font-mono text-[11px] text-muted-foreground">
          {row.original.ipAddress}
        </span>
      ),
    },
    {
      id: "inspect",
      header: "Diff",
      enableSorting: false,
      cell: ({ row }) => (
        <Button
          variant="ghost"
          size="icon"
          onClick={() => setViewingLog(row.original)}
          title="Inspect immutable audit JSON"
        >
          <Eye className="h-4 w-4" />
        </Button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Security & Governance Audit Logs"
        description="Append-only record of all verification decisions, hazard dispatches, user suspensions, location accesses, and permission changes."
      />

      {/* Immutability Enforcement Banner */}
      <div className="flex items-start gap-3 rounded-xl border border-slate-300 bg-slate-100/80 p-4 text-xs text-slate-900 dark:border-slate-700 dark:bg-slate-900/60 dark:text-slate-200">
        <Lock className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
        <div>
          <span className="font-semibold">
            Immutable Audit Trail Enforced:
          </span>{" "}
          Audit log entries are append-only and cannot be edited or deleted from
          the Admin Panel UI. In production, PostgreSQL row-level append triggers
          and WORM storage enforce immutability at the backend tier.
        </div>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="grid gap-3 p-4 sm:grid-cols-2 lg:grid-cols-5">
          <div className="relative">
            <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search record or summary…"
              className="pl-8"
            />
          </div>

          <Select value={actionFilter} onValueChange={setActionFilter}>
            <SelectTrigger>
              <SelectValue placeholder="All Action Types" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Action Types</SelectItem>
              {uniqueActions.map((act) => (
                <SelectItem key={act} value={act}>
                  {act}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          <Select value={adminFilter} onValueChange={setAdminFilter}>
            <SelectTrigger>
              <SelectValue placeholder="All Admins" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Administrators</SelectItem>
              {uniqueAdmins.map((adm) => (
                <SelectItem key={adm} value={adm}>
                  {adm}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          <Input
            type="date"
            aria-label="From date"
            value={fromDate}
            onChange={(e) => setFromDate(e.target.value)}
          />
          <Input
            type="date"
            aria-label="To date"
            value={toDate}
            onChange={(e) => setToDate(e.target.value)}
          />
        </CardContent>
      </Card>

      <DataTable columns={columns} data={filtered} pageSize={10} />

      {/* Immutable JSON Change Summary Dialog */}
      <Dialog
        open={Boolean(viewingLog)}
        onOpenChange={(o) => !o && setViewingLog(null)}
      >
        {viewingLog && (
          <DialogContent className="max-w-xl">
            <DialogHeader>
              <DialogTitle className="flex items-center gap-2 font-mono text-base">
                {viewingLog.actionType}
                <Badge variant="demo" className="text-[10px]">
                  IMMUTABLE
                </Badge>
              </DialogTitle>
              <DialogDescription>
                {viewingLog.affectedRecord} · {formatDateTime(viewingLog.timestamp)}
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-3 text-xs">
              <div className="rounded-lg bg-muted/40 p-3">
                <p>
                  <strong>Actor:</strong> {viewingLog.adminEmail} (
                  {viewingLog.adminId}, {viewingLog.adminRole})
                </p>
                <p className="mt-1">
                  <strong>IP Address:</strong> {viewingLog.ipAddress}
                </p>
                <p className="mt-1">
                  <strong>Summary:</strong> {viewingLog.summary}
                </p>
              </div>

              <div className="grid gap-3 sm:grid-cols-2">
                <div className="rounded-lg border p-3">
                  <div className="mb-1.5 font-semibold text-muted-foreground">
                    Previous Values
                  </div>
                  <pre className="overflow-x-auto font-mono text-[11px]">
                    {JSON.stringify(viewingLog.previousValues ?? {}, null, 2)}
                  </pre>
                </div>
                <div className="rounded-lg border p-3">
                  <div className="mb-1.5 font-semibold text-muted-foreground">
                    New Values
                  </div>
                  <pre className="overflow-x-auto font-mono text-[11px]">
                    {JSON.stringify(viewingLog.newValues ?? {}, null, 2)}
                  </pre>
                </div>
              </div>
            </div>
          </DialogContent>
        )}
      </Dialog>
    </div>
  );
}
