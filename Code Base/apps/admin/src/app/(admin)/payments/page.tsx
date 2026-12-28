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
import type { PaymentTransaction, TransactionStatus } from "@/types";

const NEXT_STEPS: Record<TransactionStatus, { to: TransactionStatus; label: string }[]> = {
  Pending: [
    { to: "Cancelled", label: "Cancel Booking" },
    { to: "Confirmed", label: "Confirm Booking" },
  ],
  Confirmed: [
    { to: "Cancelled", label: "Cancel Booking" },
    { to: "Completed", label: "Mark Completed" },
  ],
  Completed: [],
  Cancelled: [],
};

export default function PaymentsAndTransactionsPage() {
  const { payments, can, updateBookingStatus } = useAdminStore();
  const { toast } = useToast();

  const [search, setSearch] = React.useState("");
  const [statusFilter, setStatusFilter] = React.useState("all");
  const [selectedTxn, setSelectedTxn] =
    React.useState<PaymentTransaction | null>(null);

  const canManage = can("payments:refund");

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
    .filter((p) => p.status === "Confirmed" || p.status === "Completed")
    .reduce((sum, p) => sum + p.amountPkr, 0);
  const pendingCount = payments.filter((p) => p.status === "Pending").length;

  const columns: ColumnDef<PaymentTransaction>[] = [
    {
      accessorKey: "transactionRef",
      header: "Booking Code",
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
      header: "Booked",
      cell: ({ row }) => (
        <span className="text-xs">{row.original.serviceType}</span>
      ),
    },
    {
      accessorKey: "provider",
      header: "Payment",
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
              s === "Completed"
                ? "success"
                : s === "Confirmed"
                  ? "info"
                  : s === "Cancelled"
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
      id: "actions",
      header: "Details",
      enableSorting: false,
      cell: ({ row }) => (
        <Button
          variant="ghost"
          size="icon"
          onClick={() => setSelectedTxn(row.original)}
          title="Open booking"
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
        description="Guide and experience bookings made in the app, with their value and status."
      />

      {/* PCI / Security Notice */}
      <div className="flex items-start gap-3 rounded-xl border border-emerald-200 bg-emerald-50/70 p-4 text-xs text-emerald-950 dark:border-emerald-900 dark:bg-emerald-950/30 dark:text-emerald-200">
        <Lock className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
        <div>
          <span className="font-semibold">
            No Online Payments:
          </span>{" "}
          The app takes no online payments. Travellers pay the guide or host
          directly, so no card or bank details exist here. This page shows the
          bookings made in the app and their status.
        </div>
      </div>

      {/* Stats */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">
              Confirmed Booking Value
            </p>
            <p className="mt-1 font-mono text-2xl font-bold text-emerald-600">
              {formatPkr(totalSuccessfulPkr)}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Total Bookings</p>
            <p className="mt-1 font-mono text-2xl font-bold">
              {payments.length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">
              Waiting for Confirmation
            </p>
            <p className="mt-1 font-mono text-2xl font-bold text-amber-600">
              {pendingCount}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-xs text-muted-foreground">Payment Method</p>
            <p className="mt-1 flex items-center gap-1.5 text-sm font-semibold">
              <CreditCard className="h-4 w-4 text-accent" />
              Paid on site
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
              <SelectItem value="Pending">Pending</SelectItem>
              <SelectItem value="Confirmed">Confirmed</SelectItem>
              <SelectItem value="Completed">Completed</SelectItem>
              <SelectItem value="Cancelled">Cancelled</SelectItem>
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
            </div>

            {canManage && NEXT_STEPS[selectedTxn.status].length > 0 && (
              <DialogFooter>
                {NEXT_STEPS[selectedTxn.status].map(({ to, label }) => (
                  <Button
                    key={to}
                    variant={to === "Cancelled" ? "outline" : "success"}
                    onClick={() => {
                      updateBookingStatus(selectedTxn.id, to);
                      toast({
                        title: `Booking ${to.toLowerCase()}`,
                        description: `${selectedTxn.transactionRef} is now ${to}. The traveller sees this in the app.`,
                        variant: to === "Cancelled" ? "warning" : "success",
                      });
                      setSelectedTxn(null);
                    }}
                  >
                    {to !== "Cancelled" && <ShieldCheck className="h-4 w-4" />}
                    {label}
                  </Button>
                ))}
              </DialogFooter>
            )}
          </DialogContent>
        )}
      </Dialog>
    </div>
  );
}
