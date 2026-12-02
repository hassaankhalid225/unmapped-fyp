import { revalidatePath } from "next/cache";

import { Badge, Empty, PageHeader, StatCard } from "@/components/ui";
import { api } from "@/lib/api/server";
import type { Booking, BookingStatus } from "@/lib/api/types";
import { dateTime, pkr } from "@/lib/format";

const STATUSES: BookingStatus[] = ["pending", "confirmed", "completed", "cancelled"];

const TONE: Record<BookingStatus, string> = {
  pending: "warning",
  confirmed: "info",
  completed: "ok",
  cancelled: "danger",
};

/** Allowed next steps per status. The API writes an audit-log entry for every change. */
const NEXT: Record<BookingStatus, { to: BookingStatus; label: string }[]> = {
  pending: [
    { to: "confirmed", label: "Confirm" },
    { to: "cancelled", label: "Cancel" },
  ],
  confirmed: [
    { to: "completed", label: "Mark completed" },
    { to: "cancelled", label: "Cancel" },
  ],
  completed: [],
  cancelled: [],
};

async function setStatus(form: FormData) {
  "use server";
  await api(`/admin/bookings/${form.get("id")}`, {
    method: "PATCH",
    body: JSON.stringify({ status: form.get("status") }),
  });
  revalidatePath("/bookings");
}

export default async function BookingsPage({
  searchParams,
}: {
  searchParams: Promise<{ status?: string; q?: string }>;
}) {
  const { status, q } = await searchParams;
  const all = await api<Booking[]>("/admin/bookings?limit=200");
  const needle = q?.trim().toLowerCase();
  const rows = all.filter(
    (b) =>
      (!status || b.status === status) &&
      (!needle ||
        b.booking_code.toLowerCase().includes(needle) ||
        (b.item_title ?? "").toLowerCase().includes(needle) ||
        (b.customer_name ?? "").toLowerCase().includes(needle)),
  );

  const live = all.filter((b) => b.status === "confirmed" || b.status === "completed");
  const gross = live.reduce((s, b) => s + b.total_pkr, 0);
  const commission = live.reduce((s, b) => s + b.commission_pkr, 0);
  const pending = all.filter((b) => b.status === "pending").length;

  const filterHref = (s?: string) => {
    const p = new URLSearchParams();
    if (s) p.set("status", s);
    if (q) p.set("q", q);
    const qs = p.toString();
    return qs ? `/bookings?${qs}` : "/bookings";
  };

  return (
    <>
      <PageHeader
        title="Bookings"
        subtitle="Guide and experience bookings. Commission is earned on confirmed and completed bookings."
        action={
          <form>
            {status && <input type="hidden" name="status" value={status} />}
            <input className="input w-64" name="q" defaultValue={q} placeholder="Search code, item or customer" />
          </form>
        }
      />

      <div className="mb-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard label="All bookings" value={all.length} />
        <StatCard label="Awaiting confirmation" value={pending} tone={pending > 0 ? "ember" : "pine"} />
        <StatCard label="Gross booking value" value={pkr(gross)} sublabel="Confirmed + completed" />
        <StatCard label="Platform commission" value={pkr(commission)} sublabel="Confirmed + completed" />
      </div>

      <div className="mb-4 flex flex-wrap gap-2">
        {[undefined, ...STATUSES].map((s) => (
          <a
            key={s ?? "all"}
            href={filterHref(s)}
            className={`rounded-full px-3.5 py-1.5 text-xs font-semibold capitalize transition ${
              status === s || (!status && !s)
                ? "bg-[#18181b] text-white"
                : "border border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
            }`}
          >
            {s ?? "all"} ({s ? all.filter((b) => b.status === s).length : all.length})
          </a>
        ))}
      </div>

      {rows.length === 0 ? (
        <Empty message={all.length === 0 ? "No bookings yet." : "No bookings match this filter."} />
      ) : (
        <div className="card overflow-x-auto p-0">
          <table className="w-full">
            <thead className="bg-mist">
              <tr>
                <th className="th">Booking</th>
                <th className="th">Customer</th>
                <th className="th">Trip date</th>
                <th className="th text-right">Total</th>
                <th className="th text-right">Commission</th>
                <th className="th">Status</th>
                <th className="th" />
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {rows.map((b) => (
                <tr key={b.id}>
                  <td className="td">
                    <b>{b.item_title ?? "—"}</b>
                    <br />
                    <span className="text-xs text-slate2">
                      {b.booking_code} · {b.booking_type} · {b.guests} guest{b.guests === 1 ? "" : "s"} · {b.days}{" "}
                      day{b.days === 1 ? "" : "s"}
                    </span>
                  </td>
                  <td className="td">{b.customer_name ?? "—"}</td>
                  <td className="td text-xs">
                    {b.start_date}
                    <br />
                    <span className="text-slate2">booked {dateTime(b.created_at)}</span>
                  </td>
                  <td className="td text-right tabular-nums">{pkr(b.total_pkr)}</td>
                  <td className="td text-right tabular-nums">{pkr(b.commission_pkr)}</td>
                  <td className="td">
                    <Badge tone={TONE[b.status]}>{b.status}</Badge>
                  </td>
                  <td className="td">
                    <div className="flex gap-2">
                      {NEXT[b.status].map((n) => (
                        <form key={n.to} action={setStatus}>
                          <input type="hidden" name="id" value={b.id} />
                          <input type="hidden" name="status" value={n.to} />
                          <button className="btn-ghost">{n.label}</button>
                        </form>
                      ))}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}
