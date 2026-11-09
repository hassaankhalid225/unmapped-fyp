import { revalidatePath } from "next/cache";

import { Badge, PageHeader } from "@/components/ui";
import { api } from "@/lib/api/server";
import type { AdminUser } from "@/lib/api/types";
import { dateTime } from "@/lib/format";

async function patchUser(form: FormData) {
  "use server";
  const body: Record<string, unknown> = {};
  if (form.get("role")) body.role = form.get("role");
  if (form.get("is_active")) body.is_active = form.get("is_active") === "true";
  await api(`/admin/users/${form.get("id")}`, { method: "PATCH", body: JSON.stringify(body) });
  revalidatePath("/users");
}

export default async function UsersPage({ searchParams }: { searchParams: Promise<{ q?: string }> }) {
  const { q } = await searchParams;
  const users = await api<AdminUser[]>(`/admin/users${q ? `?q=${encodeURIComponent(q)}` : ""}`);
  return (
    <>
      <PageHeader
        title="Users"
        action={<form><input className="input w-64" name="q" defaultValue={q} placeholder="Search email or name" /></form>}
      />
      <div className="card overflow-hidden p-0">
        <table className="w-full">
          <thead className="bg-mist"><tr><th className="th">User</th><th className="th">Role</th><th className="th">Status</th><th className="th">Joined</th><th className="th" /></tr></thead>
          <tbody className="divide-y divide-line">
            {users.map((u) => (
              <tr key={u.id}>
                <td className="td"><b>{u.full_name}</b><br /><span className="text-xs text-slate2">{u.email}</span></td>
                <td className="td">
                  <form action={patchUser} className="flex gap-2">
                    <input type="hidden" name="id" value={u.id} />
                    <select className="input w-36" name="role" defaultValue={u.role}>
                      <option>traveller</option><option>moderator</option><option>admin</option>
                    </select>
                    <button className="btn-ghost">Save</button>
                  </form>
                </td>
                <td className="td">{u.is_active ? <Badge tone="ok">active</Badge> : <Badge tone="danger">suspended</Badge>}</td>
                <td className="td text-xs">{dateTime(u.created_at)}</td>
                <td className="td">
                  <form action={patchUser}>
                    <input type="hidden" name="id" value={u.id} />
                    <input type="hidden" name="is_active" value={String(!u.is_active)} />
                    <button className="btn-ghost">{u.is_active ? "Suspend" : "Reactivate"}</button>
                  </form>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
