"use client";

import * as React from "react";
import {
  CheckCircle2,
  Flag,
  MessageSquareWarning,
  Search,
  Star,
  XCircle,
} from "lucide-react";
import { useAdminStore } from "@/components/providers/admin-store-provider";
import { PageHeader } from "@/components/shared/page-header";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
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
import { formatDateTime } from "@/lib/utils";
import type { ReportItem, ReportStatus } from "@/types";

export default function RatingsAndReportsPage() {
  const { reports, can, moderateReport } = useAdminStore();
  const { toast } = useToast();

  const [search, setSearch] = React.useState("");
  const [statusFilter, setStatusFilter] = React.useState("all");
  const [selectedReport, setSelectedReport] = React.useState<ReportItem | null>(
    null
  );
  const [modNote, setModNote] = React.useState("");

  const canModerate = can("reports:moderate");

  const filtered = React.useMemo(() => {
    const q = search.trim().toLowerCase();
    return reports.filter((r) => {
      if (
        q &&
        !r.targetName.toLowerCase().includes(q) &&
        !r.comment.toLowerCase().includes(q) &&
        !r.reporterName.toLowerCase().includes(q)
      ) {
        return false;
      }
      if (statusFilter !== "all" && r.status !== statusFilter) return false;
      return true;
    });
  }, [reports, search, statusFilter]);

  const applyAction = (report: ReportItem, status: ReportStatus, note?: string) => {
    moderateReport(report.id, status, note);
    toast({
      title: `Report marked ${status}`,
      description: `Action recorded in immutable audit logs.`,
      variant: status === "Resolved" ? "success" : "warning",
    });
    setSelectedReport(null);
    setModNote("");
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Ratings & Content Reports"
        description="Moderate traveler reviews, coordinate inaccuracy reports, safety complaints, and outdated facility information."
      />

      <Card>
        <CardContent className="grid gap-3 p-4 sm:grid-cols-2">
          <div className="relative">
            <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search spot, reporter, or comment…"
              className="pl-8"
            />
          </div>
          <Select value={statusFilter} onValueChange={setStatusFilter}>
            <SelectTrigger>
              <SelectValue placeholder="Filter Status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Report Statuses</SelectItem>
              <SelectItem value="Open">Open</SelectItem>
              <SelectItem value="Under Review">Under Review</SelectItem>
              <SelectItem value="Flagged">Flagged</SelectItem>
              <SelectItem value="Resolved">Resolved</SelectItem>
              <SelectItem value="Rejected">Rejected</SelectItem>
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      <div className="grid gap-4 md:grid-cols-2">
        {filtered.map((rep) => (
          <Card key={rep.id}>
            <CardHeader className="pb-3">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <div className="flex items-center gap-2">
                    <Badge variant="outline">{rep.type}</Badge>
                    <Badge
                      variant={
                        rep.status === "Resolved"
                          ? "success"
                          : rep.status === "Rejected"
                            ? "secondary"
                            : rep.status === "Flagged"
                              ? "danger"
                              : "warning"
                      }
                    >
                      {rep.status}
                    </Badge>
                  </div>
                  <CardTitle className="mt-2 text-sm">{rep.targetName}</CardTitle>
                </div>
                {typeof rep.rating === "number" && (
                  <span className="inline-flex items-center gap-1 rounded-md bg-amber-50 px-2 py-1 font-mono text-xs font-semibold text-amber-800 dark:bg-amber-950/40 dark:text-amber-300">
                    <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                    {rep.rating}.0
                  </span>
                )}
              </div>
            </CardHeader>
            <CardContent className="space-y-3 text-xs">
              <p className="rounded-lg bg-muted/40 p-3 leading-relaxed">
                &ldquo;{rep.comment}&rdquo;
              </p>
              <div className="flex items-center justify-between text-[11px] text-muted-foreground">
                <span>
                  Submitted by <strong>{rep.reporterName}</strong> ({rep.targetType})
                </span>
                <span>{formatDateTime(rep.createdAt)}</span>
              </div>
              {rep.moderationNote && (
                <p className="text-[11px] text-blue-700 dark:text-blue-300">
                  Moderation Note: {rep.moderationNote}
                </p>
              )}

              {canModerate && (
                <div className="flex flex-wrap gap-2 border-t border-border/60 pt-3">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      setSelectedReport(rep);
                      setModNote(rep.moderationNote ?? "");
                    }}
                  >
                    <MessageSquareWarning className="h-3.5 w-3.5" />
                    Review &amp; Note
                  </Button>
                  <Button
                    variant="success"
                    size="sm"
                    onClick={() => applyAction(rep, "Resolved")}
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    Resolve
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => applyAction(rep, "Flagged")}
                  >
                    <Flag className="h-3.5 w-3.5 text-red-600" />
                    Flag
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => applyAction(rep, "Rejected")}
                  >
                    <XCircle className="h-3.5 w-3.5" />
                    Reject
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Report Review Modal */}
      <Dialog
        open={Boolean(selectedReport)}
        onOpenChange={(o) => !o && setSelectedReport(null)}
      >
        {selectedReport && (
          <DialogContent className="max-w-md">
            <DialogHeader>
              <DialogTitle>Moderate Report — {selectedReport.targetName}</DialogTitle>
              <DialogDescription>
                {selectedReport.type} by {selectedReport.reporterName}
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4 text-xs">
              <p className="rounded-lg bg-muted/40 p-3">{selectedReport.comment}</p>
              <div className="space-y-1.5">
                <Label htmlFor="mod-note">Moderation Decision Note</Label>
                <Textarea
                  id="mod-note"
                  rows={3}
                  value={modNote}
                  onChange={(e) => setModNote(e.target.value)}
                  placeholder="Document verification check or action taken…"
                />
              </div>
            </div>
            <DialogFooter>
              <Button
                variant="outline"
                onClick={() => applyAction(selectedReport, "Under Review", modNote)}
              >
                Mark Under Review
              </Button>
              <Button
                variant="success"
                onClick={() => applyAction(selectedReport, "Resolved", modNote)}
              >
                Resolve Report
              </Button>
            </DialogFooter>
          </DialogContent>
        )}
      </Dialog>
    </div>
  );
}
