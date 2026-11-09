import { Badge, Empty, PageHeader } from "@/components/ui";
import { PLACE_CATEGORIES, SAFETY_TIERS } from "@/config/site";
import { api } from "@/lib/api/server";
import type { Candidate } from "@/lib/api/types";
import { dateTime, pct } from "@/lib/format";
import { approveCandidate, rejectCandidate } from "./actions";

export default async function CandidatesPage() {
  const items = await api<Candidate[]>("/admin/candidates?status=new&limit=100");
  return (
    <>
      <PageHeader title="Verification queue" subtitle="Hidden-spot candidates from ML and traveller submissions, highest credibility first" />
      {items.length === 0 ? (
        <Empty message="Queue is empty 🎉" />
      ) : (
        <div className="space-y-4">
          {items.map((c) => (
            <article key={c.id} className="card grid gap-4 lg:grid-cols-[1fr_380px]">
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <h2 className="text-lg font-bold">{c.name}</h2>
                  <Badge tone={(c.credibility ?? 0) >= 0.8 ? "ok" : (c.credibility ?? 0) >= 0.6 ? "warning" : "danger"}>
                    credibility {pct(c.credibility)}
                  </Badge>
                  <Badge>{c.mention_count} mentions · {c.distinct_authors} authors</Badge>
                </div>
                {c.description && <p className="mt-2 text-sm">{c.description}</p>}
                <p className="mt-2 text-xs text-slate2">
                  {c.lat != null ? (
                    <a className="underline" target="_blank" href={`https://www.openstreetmap.org/?mlat=${c.lat}&mlon=${c.lng}#map=15/${c.lat}/${c.lng}`}>
                      {c.lat.toFixed(5)}, {c.lng?.toFixed(5)}
                    </a>
                  ) : "no coordinates"}
                  {c.uncertainty_m != null && ` · ±${c.uncertainty_m} m`} · {dateTime(c.created_at)}
                </p>
                {c.evidence.length > 0 && (
                  <details className="mt-2 text-xs">
                    <summary className="cursor-pointer text-slate2">Evidence ({c.evidence.length})</summary>
                    <pre className="mt-1 max-h-48 overflow-auto rounded-xl bg-mist p-2">{JSON.stringify(c.evidence, null, 2)}</pre>
                  </details>
                )}
              </div>
              <div className="space-y-3">
                <form action={approveCandidate} className="grid grid-cols-2 gap-2">
                  <input type="hidden" name="id" value={c.id} />
                  <input className="input col-span-2" name="name" defaultValue={c.name} aria-label="Name" />
                  <select className="input" name="category" defaultValue="viewpoint" aria-label="Category">
                    {PLACE_CATEGORIES.map((x) => <option key={x}>{x}</option>)}
                  </select>
                  <select className="input" name="safety_tier" defaultValue="B" aria-label="Safety tier">
                    {SAFETY_TIERS.map((x) => <option key={x}>{x}</option>)}
                  </select>
                  <input className="input" name="access_difficulty" type="number" min={1} max={5} defaultValue={2} aria-label="Access 1-5" />
                  <input className="input" name="best_months" placeholder="Months e.g. 5,6,7" aria-label="Best months" />
                  <button className="btn-primary col-span-2">Approve & publish</button>
                </form>
                <form action={rejectCandidate} className="flex gap-2">
                  <input type="hidden" name="id" value={c.id} />
                  <input className="input" name="reason" placeholder="Reject reason" />
                  <button className="btn-danger">Reject</button>
                </form>
              </div>
            </article>
          ))}
        </div>
      )}
    </>
  );
}
