import { PageHeader } from "@/components/ui";
import { api } from "@/lib/api/server";
import type { AuditLog } from "@/lib/api/types";
import { dateTime } from "@/lib/format";

export default async function AuditPage() {
  const logs = await api<AuditLog[]>("/admin/audit-logs?limit=200");
  return (
    <>
      <PageHeader title="Audit log" subtitle="Every moderation and admin action" />
      <div className="card overflow-hidden p-0">
        <table className="w-full">
          <thead className="bg-mist"><tr><th className="th">When</th><th className="th">Action</th><th className="th">Entity</th><th className="th">Details</th></tr></thead>
          <tbody className="divide-y divide-line">
            {logs.map((l) => (
              <tr key={l.id}>
                <td className="td whitespace-nowrap text-xs">{dateTime(l.created_at)}</td>
                <td className="td font-mono text-xs">{l.action}</td>
                <td className="td text-xs">{l.entity}</td>
                <td className="td"><code className="text-xs text-slate2">{JSON.stringify(l.diff).slice(0, 140)}</code></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
