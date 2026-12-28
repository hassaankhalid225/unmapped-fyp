"use client";

import * as React from "react";
import type { ColumnDef } from "@tanstack/react-table";
import {
  CreditCard,
  Eye,
  Lock,
  Search,
  ShieldCheck,
} from "lucide-react";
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
  DialogFooter,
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
import { useToast } from "@/components/ui/toast";
import { formatDateTime, formatPkr } from "@/lib/utils";
import type { PaymentTransaction } from "@/types";

export default function PaymentsAndTransactionsPage() {
  const { payments, can, updateRefundStatus } = useAdminStore();
  const { toast } = useToast();

  const [search, setSearch] = React.useState("");
  const [statusFilter, setStatusFilter] = React.useState("all");
  const [selectedTxn, setSelectedTxn] =
    React.useState<PaymentTransaction | null>(null);

  const canRefund = can("payments:refund");

  const filtered = React.useMemo(() => {
    const q = search.trim().toLowerCase();
    return payments.filter((p) => {
      if (
        q &&
        !p.transactionRef.toLowerCase().includes(q) &&
        !p.userName.toLowerCase().includes(q) &&
        !p.userEmail.toLowerCase().includes(q)
      ) {
        return false;
      }
      if (statusFilter !== "all" && p.status !== statusFilter) return false;
      return true;
    });
  }, [payments, search, statusFilter]);

  const totalSuccessfulPkr = payments
    .filter((p) => p.status === "Successful")
    .reduce((sum, p) => sum + p.amountPkr, 0);
  const pendingRefundCount = payments.filter(
    (p) => p.refundStatus === "Requested"
  ).length;

  const columns: ColumnDef<PaymentTransaction>[] = [
    {
      accessorKey: "transactionRef",
      header: "Transaction ID",
      cell: ({ row }) => (
        <span className="font-mono text-xs font-semibold">
          {row.original.transactionRef}
        </span>
      ),
    },
    {
      accessorKey: "userName",
      header: "Customer",
      cell: ({ row }) => (
        <div>
          <div className="font-medium">{row.original.userName}</div>
          <div className="text-[11px] text-muted-foreground">
            {row.original.userEmail}
          </div>
        </div>
      ),
    },
    {
      accessorKey: "serviceType",
      header: "Plan / Pack",
      cell: ({ row }) => (
        <span className="text-xs">{row.original.serviceType}</span>
      ),
    },
    {
      accessorKey: "provider",
      header: "Provider",
      cell: ({ row }) => (
        <Badge variant="outline">{row.original.provider}</Badge>
      ),
    },
    {
      accessorKey: "amountPkr",
      header: "Amount",
      cell: ({ row }) => (
        <span className="font-mono text-xs font-semibold">
          {formatPkr(row.original.amountPkr)}
        </span>
      ),
    },
    {
      accessorKey: "status",
      header: "Status",
      cell: ({ row }) => {
        const s = row.original.status;
        return (
          <Badge
            variant={
              s === "Successful"
                ? "success"
                : s === "Failed"
                  ? "danger"
                  : s === "Refunded"
                    ? "secondary"
                    : "warning"
            }
          >
            {s}
          </Badge>
        );
      },
    },
    {
      accessorKey: "refundStatus",
      header: "Refund",
      cell: ({ row }) => (
        <Badge
          variant={
            row.original.refundStatus === "Requested"
              ? "warning"
              : row.original.refundStatus === "Approved"
                ? "info"
                : "secondary"
          }
        >
          {row.original.refundStatus}
        </Badge>
      ),
    },
    {
      id: "actions",
      header: "Details",
      enableSorting: false,
      cell: ({ row }) => (
        <Button
          variant="ghost"
          size="icon"
          onClick={() => setSelectedTxn(row.original)}
          title="Inspect transaction metadata"
        >
          <Eye className="h-4 w-4" />
        </Button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Payments & Transactions"
        description="Monitor permitted subscription metadata, local Pakistani payment gateway settlements, and refund workflows."
      />

      {/* PCI / Security Notice */}
      <div className="flex items-start gap-3 rounded-xl border border-emerald-200 bg-emerald-50/70 p-4 text-xs text-emerald-950 dark:border-emerald-900 dark:bg-emerald-950/30 dark:text-emerald-200">
        <Lock className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
        <div>
          <span className="font-semibold">
            Zero Card Credential Storage Policy:
          </span>{" "}
          Payment processing is delegated exclusively to external providers
          (JazzCash, Easypaisa, PayFast, Stripe). UNMAPPED Admin Panel never
          stores card numbers, CVVs, or banking credentials—only permitted
          transaction references and statuses.
        </div>
      </div>

      {/* Stats */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">
              Cleared Revenue (Sample)
            </p>
            <p className="mt-1 font-mono text-2xl font-bold text-emerald-600">
              {formatPkr(totalSuccessfulPkr)}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Total Transactions</p>
            <p className="mt-1 font-mono text-2xl font-bold">
              {payments.length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">
              Pending Refund Requests
            </p>
            <p className="mt-1 font-mono text-2xl font-bold text-amber-600">
              {pendingRefundCount}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Active Gateways</p>
            <p className="mt-1 flex items-center gap-1.5 text-sm font-semibold">
              <CreditCard className="h-4 w-4 text-accent" />
              JazzCash · Easypaisa · PayFast · Stripe
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="grid gap-3 p-4 sm:grid-cols-2">
          <div className="relative">
            <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search transaction reference or user…"
              className="pl-8"
            />
          </div>
          <Select value={statusFilter} onValueChange={setStatusFilter}>
            <SelectTrigger>
              <SelectValue placeholder="Filter Status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Statuses</SelectItem>
              <SelectItem value="Successful">Successful</SelectItem>
              <SelectItem value="Pending">Pending</SelectItem>
              <SelectItem value="Failed">Failed</SelectItem>
              <SelectItem value="Refunded">Refunded</SelectItem>
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      <DataTable columns={columns} data={filtered} />

      {/* Transaction Detail & Refund Review Modal */}
      <Dialog
        open={Boolean(selectedTxn)}
        onOpenChange={(o) => !o && setSelectedTxn(null)}
      >
        {selectedTxn && (
          <DialogContent className="max-w-md">
            <DialogHeader>
              <DialogTitle className="font-mono">
                {selectedTxn.transactionRef}
              </DialogTitle>
              <DialogDescription>
                {selectedTxn.serviceType} · {selectedTxn.provider}
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-2.5 text-xs">
              <div className="flex justify-between border-b py-1.5">
                <span className="text-muted-foreground">Traveler</span>
                <span className="font-medium">{selectedTxn.userName}</span>
              </div>
              <div className="flex justify-between border-b py-1.5">
                <span className="text-muted-foreground">Amount</span>
                <span className="font-mono font-semibold">
                  {formatPkr(selectedTxn.amountPkr)}
                </span>
              </div>
              <div className="flex justify-between border-b py-1.5">
                <span className="text-muted-foreground">Date</span>
                <span>{formatDateTime(selectedTxn.paymentDate)}</span>
              </div>
              <div className="flex justify-between border-b py-1.5">
                <span className="text-muted-foreground">Status</span>
                <Badge>{selectedTxn.status}</Badge>
              </div>
              <div className="flex justify-between py-1.5">
                <span className="text-muted-foreground">Refund Status</span>
                <Badge variant="outline">{selectedTxn.refundStatus}</Badge>
              </div>
              {selectedTxn.refundReason && (
                <div className="rounded-lg bg-muted/40 p-2.5">
                  <span className="font-semibold">Refund Reason:</span>{" "}
                  {selectedTxn.refundReason}
                </div>
              )}
            </div>

            {canRefund && selectedTxn.refundStatus === "Requested" && (
              <DialogFooter>
                <Button
                  variant="outline"
                  onClick={() => {
                    updateRefundStatus(selectedTxn.id, "Declined");
                    toast({
                      title: "Refund declined",
                      description: `${selectedTxn.transactionRef} marked Declined.`,
                    });
                    setSelectedTxn(null);
                  }}
                >
                  Decline Refund
                </Button>
                <Button
                  variant="success"
                  onClick={() => {
                    updateRefundStatus(selectedTxn.id, "Approved");
                    toast({
                      title: "Refund approved (Demo)",
                      description: `${selectedTxn.transactionRef} marked Refunded.`,
                      variant: "success",
                    });
                    setSelectedTxn(null);
                  }}
                >
                  <ShieldCheck className="h-4 w-4" />
                  Approve Refund
                </Button>
              </DialogFooter>
            )}
          </DialogContent>
        )}
      </Dialog>
    </div>
  );
}
