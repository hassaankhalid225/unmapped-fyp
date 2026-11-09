import Link from "next/link";

import { Badge, PageHeader } from "@/components/ui";
import { api } from "@/lib/api/server";
import type { Page, PlaceSummary } from "@/lib/api/types";
import { pct } from "@/lib/format";

export default async function PlacesPage({ searchParams }: { searchParams: Promise<{ q?: string; cursor?: string }> }) {
  const { q, cursor } = await searchParams;
  const qs = new URLSearchParams({ limit: "50", ...(q ? { q } : {}), ...(cursor ? { cursor } : {}) });
  const page = await api<Page<PlaceSummary>>(`/admin/places?${qs}`);
  return (
    <>
      <PageHeader
        title="Places"
        subtitle="All places including unverified"
        action={
          <form className="flex gap-2">
            <input className="input w-64" name="q" defaultValue={q} placeholder="Search name or alias" />
            <button className="btn-ghost">Search</button>
          </form>
        }
      />
      <div className="card overflow-hidden p-0">
        <table className="w-full">
          <thead className="bg-mist">
            <tr><th className="th">Name</th><th className="th">Category</th><th className="th">Credibility</th><th className="th">Safety</th><th className="th">Location</th></tr>
          </thead>
          <tbody className="divide-y divide-line">
            {page.items.map((p) => (
              <tr key={p.id}>
                <td className="td font-semibold">{p.name} {p.is_hidden && <Badge tone="hidden">hidden</Badge>}</td>
                <td className="td capitalize">{p.category}</td>
                <td className="td tabular-nums">{pct(p.credibility)}</td>
                <td className="td">{p.safety_tier}</td>
                <td className="td text-xs text-slate2">{p.lat.toFixed(4)}, {p.lng.toFixed(4)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {page.next_cursor && (
        <Link className="btn-ghost mt-4" href={`/places?${new URLSearchParams({ ...(q ? { q } : {}), cursor: page.next_cursor })}`}>
          Next page →
        </Link>
      )}
    </>
  );
}
