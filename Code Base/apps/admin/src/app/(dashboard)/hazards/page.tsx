import { Badge, Empty, PageHeader } from "@/components/ui";
import { HAZARD_SEVERITIES, HAZARD_TYPES } from "@/config/site";
import { api } from "@/lib/api/server";
import type { Hazard } from "@/lib/api/types";
import { dateTime } from "@/lib/format";
import { createHazard, expireHazard } from "./actions";

const PAKISTAN_BBOX = "60.8,23.6,77.9,37.1";

export default async function HazardsPage() {
  const alerts = await api<Hazard[]>(`/hazards/active?bbox=${PAKISTAN_BBOX}`);
  return (
    <>
      <PageHeader title="Hazard alerts" subtitle="Road closures, landslides, snow and weather warnings shown on travellers' routes" />
      <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
        <div className="space-y-3">
          {alerts.length === 0 ? <Empty message="No active alerts" /> : alerts.map((a) => (
            <div key={a.id} className="card flex items-start justify-between gap-4">
              <div>
                <div className="flex items-center gap-2">
                  <Badge tone={a.severity}>{a.severity}</Badge>
                  <h3 className="font-bold">{a.title}</h3>
                </div>
                <p className="mt-1 text-sm text-slate2">{a.type.replace("_", " ")} · source {a.source} · until {dateTime(a.valid_to)}</p>
                {a.description && <p className="mt-1 text-sm">{a.description}</p>}
              </div>
              <form action={expireHazard}>
                <input type="hidden" name="id" value={a.id} />
                <button className="btn-ghost">Expire</button>
              </form>
            </div>
          ))}
        </div>
        <form action={createHazard} className="card h-fit space-y-3">
          <h2 className="font-bold">New alert</h2>
          <input className="input" name="title" placeholder="Title" required minLength={3} />
          <div className="grid grid-cols-2 gap-2">
            <select className="input" name="type">{HAZARD_TYPES.map((t) => <option key={t}>{t}</option>)}</select>
            <select className="input" name="severity" defaultValue="warning">{HAZARD_SEVERITIES.map((s) => <option key={s}>{s}</option>)}</select>
            <input className="input" name="lat" type="number" step="any" placeholder="Latitude" required />
            <input className="input" name="lng" type="number" step="any" placeholder="Longitude" required />
          </div>
          <label className="label" htmlFor="valid_to">Valid until (optional)</label>
          <input className="input" id="valid_to" name="valid_to" type="datetime-local" />
          <textarea className="input" name="description" placeholder="Details / source link" rows={3} />
          <button className="btn-primary w-full">Publish alert</button>
        </form>
      </div>
    </>
  );
}
