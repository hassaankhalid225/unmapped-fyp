import { Badge, Empty, PageHeader } from "@/components/ui";
import { api } from "@/lib/api/server";
import type { Hazard } from "@/lib/api/types";
import { dateTime } from "@/lib/format";
import { expireHazard } from "./actions";
import { HazardForm } from "./hazard-form";

const PAKISTAN_BBOX = "60.8,23.6,77.9,37.1";

export default async function HazardsPage() {
  const alerts = await api<Hazard[]>(`/hazards/active?bbox=${PAKISTAN_BBOX}`);
  return (
    <>
      <PageHeader title="Hazard alerts" subtitle="Road closures, landslides, snow and weather warnings shown on travellers' routes" />
      <div className="grid gap-6 lg:grid-cols-[1fr_380px]">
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
        <HazardForm />
      </div>
    </>
  );
}
