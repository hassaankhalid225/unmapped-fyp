import { PageHeader, StatCard } from "@/components/ui";
import { api } from "@/lib/api/server";
import type { Stats } from "@/lib/api/types";

export default async function DashboardPage() {
  const s = await api<Stats>("/admin/stats");
  const pendingCandidates = (s.candidates_by_status.new ?? 0) + (s.candidates_by_status.in_review ?? 0);
  return (
    <>
      <PageHeader title="Dashboard" subtitle="Platform health at a glance" />
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard label="Users" value={s.users} />
        <StatCard label="Trips (7 days)" value={s.trips_last_7d} />
        <StatCard label="Awaiting verification" value={pendingCandidates} tone="ember" />
        <StatCard label="Active alerts" value={s.active_alerts} tone="danger" />
      </div>
      <div className="mt-6 grid gap-4 lg:grid-cols-2">
        <div className="card">
          <h2 className="mb-3 font-bold">Places by status</h2>
          <ul className="space-y-2 text-sm">
            {Object.entries(s.places_by_status).map(([k, v]) => (
              <li key={k} className="flex justify-between"><span className="capitalize">{k}</span><b className="tabular-nums">{v}</b></li>
            ))}
          </ul>
        </div>
        <div className="card">
          <h2 className="mb-3 font-bold">Totals</h2>
          <ul className="space-y-2 text-sm">
            <li className="flex justify-between"><span>All trips</span><b>{s.trips}</b></li>
            <li className="flex justify-between"><span>Check-ins</span><b>{s.checkins}</b></li>
          </ul>
        </div>
      </div>
    </>
  );
}
