import { cookies } from "next/headers";
import { unstable_rethrow } from "next/navigation";
import { Sidebar } from "@/components/sidebar";
import { TopHeader } from "@/components/top-header";
import { site } from "@/config/site";
import { api } from "@/lib/api/server";
import type { Me, Stats } from "@/lib/api/types";
import { logout } from "../login/actions";

function roleFromToken(token?: string): string {
  try {
    return JSON.parse(Buffer.from(token!.split(".")[1], "base64url").toString()).role ?? "moderator";
  } catch {
    return "moderator";
  }
}

/** Live sidebar counts and the signed-in admin. Never blocks the layout: on error the
 *  badges are simply hidden (the page itself still shows the backend error). */
async function sidebarData(): Promise<{ badges: Record<string, number>; me: Me | null }> {
  try {
    const [stats, me] = await Promise.all([api<Stats>("/admin/stats"), api<Me>("/users/me")]);
    const queue = (stats.candidates_by_status.new ?? 0) + (stats.candidates_by_status.in_review ?? 0);
    return { badges: { "/candidates": queue, "/hazards": stats.active_alerts }, me };
  } catch (err) {
    unstable_rethrow(err);
    return { badges: {}, me: null };
  }
}

export default async function DashboardLayout({ children }: { children: React.ReactNode }) {
  const role = roleFromToken((await cookies()).get(site.tokenCookie)?.value);
  const { badges, me } = await sidebarData();

  return (
    <div className="flex min-h-screen bg-[#f8fafc] text-slate-800 font-sans antialiased">
      <Sidebar role={role} logout={logout} badges={badges} me={me} />
      <div className="flex flex-1 flex-col min-w-0">
        <TopHeader />
        <main className="flex-1 p-6 lg:p-8 overflow-y-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
