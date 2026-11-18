import Link from "next/link";

import { Badge, Empty, PageHeader, StatCard } from "@/components/ui";
import { api } from "@/lib/api/server";
import type { Analytics, Booking, Stats } from "@/lib/api/types";
import { dateTime } from "@/lib/format";

const pkr = (n: number) => `Rs ${n.toLocaleString("en-PK")}`;

const BOOKING_TONE: Record<Booking["status"], string> = {
  pending: "warning",
  confirmed: "info",
  completed: "ok",
  cancelled: "danger",
};

/** Live overview: every number here comes from the backend, nothing is sample data. */
export default async function DashboardPage() {
  const [stats, analytics, bookings] = await Promise.all([
    api<Stats>("/admin/stats"),
    api<Analytics>("/admin/analytics"),
    api<Booking[]>("/admin/bookings"),
  ]);

  const pendingCandidates = (stats.candidates_by_status.new ?? 0) + (stats.candidates_by_status.in_review ?? 0);
  const series = analytics.daily_series;
  const maxTrips = Math.max(1, ...series.map((d) => d.trips));
  const tripsInSeries = series.reduce((sum, d) => sum + d.trips, 0);
  const recent = bookings.slice(0, 10);

  return (
    <>
      <PageHeader title="Dashboard" subtitle="Live numbers from the Unmapped backend" />

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard label="Users" value={stats.users} sublabel={`${analytics.new_users_30d} new in last 30 days`} />
        <StatCard label="Trips planned" value={stats.trips} sublabel={`${stats.trips_last_7d} in last 7 days`} />
        <StatCard label="Check-ins" value={stats.checkins} />
        <StatCard
          label="Verified places"
          value={analytics.verified_places}
          sublabel={`${analytics.verified_pct}% of ${analytics.total_places} places`}
        />
        <StatCard label="Bookings" value={stats.bookings} />
        <StatCard label="Revenue" value={pkr(stats.total_revenue_pkr)} sublabel={`Commission ${pkr(stats.total_commission_pkr)}`} />
        <StatCard
          label="Places awaiting review"
          value={pendingCandidates}
          tone={pendingCandidates > 0 ? "ember" : "pine"}
          sublabel="New and in-review submissions"
        />
        <StatCard
          label="Active hazard alerts"
          value={stats.active_alerts}
          tone={stats.active_alerts > 0 ? "danger" : "pine"}
        />
      </div>

      <div className="card mt-6">
        <div className="mb-4 flex items-baseline justify-between">
          <h2 className="text-base font-bold text-slate-900">Trips per day</h2>
          <span className="text-xs text-slate-500">Last {series.length} days · {tripsInSeries} trips</span>
        </div>
        {tripsInSeries === 0 ? (
          <p className="py-8 text-center text-sm text-slate-500">No trips planned yet. This chart fills in as travellers create trips.</p>
        ) : (
          <div className="flex h-40 items-end gap-1" role="img" aria-label="Trips per day bar chart">
            {series.map((d) => (
              <div key={d.date} className="flex h-full flex-1 flex-col justify-end" title={`${d.date}: ${d.trips} trips`}>
                <div className="rounded-t bg-emerald-600" style={{ height: `${(d.trips / maxTrips) * 100}%`, minHeight: d.trips ? 2 : 0 }} />
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="mt-6">
        <div className="mb-3 flex items-baseline justify-between">
          <h2 className="text-base font-bold text-slate-900">Recent bookings</h2>
          {pendingCandidates > 0 && (
            <Link className="text-xs font-semibold text-emerald-700" href="/candidates">
              Review {pendingCandidates} place submissions →
            </Link>
          )}
        </div>
        {recent.length === 0 ? (
          <Empty message="No bookings yet. Guide and experience bookings from the app will appear here." />
        ) : (
          <div className="card overflow-hidden p-0">
            <table className="w-full">
              <thead className="bg-mist">
                <tr>
                  <th className="th">Code</th><th className="th">Item</th><th className="th">Customer</th>
                  <th className="th">Start</th><th className="th">Total</th><th className="th">Status</th><th className="th">Booked</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {recent.map((b) => (
                  <tr key={b.id}>
                    <td className="td font-mono text-xs">{b.booking_code}</td>
                    <td className="td">{b.item_title ?? b.booking_type}</td>
                    <td className="td">{b.customer_name ?? "—"}</td>
                    <td className="td tabular-nums">{b.start_date} · {b.days}d · {b.guests} guests</td>
                    <td className="td tabular-nums">{pkr(b.total_pkr)}</td>
                    <td className="td"><Badge tone={BOOKING_TONE[b.status]}>{b.status}</Badge></td>
                    <td className="td text-xs text-slate2">{dateTime(b.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </>
  );
}
