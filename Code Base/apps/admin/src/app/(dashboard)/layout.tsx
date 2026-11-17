import { cookies } from "next/headers";
import { Sidebar } from "@/components/sidebar";
import { TopHeader } from "@/components/top-header";
import { site } from "@/config/site";
import { logout } from "../login/actions";

function roleFromToken(token?: string): string {
  try {
    return JSON.parse(Buffer.from(token!.split(".")[1], "base64url").toString()).role ?? "moderator";
  } catch {
    return "moderator";
  }
}

export default async function DashboardLayout({ children }: { children: React.ReactNode }) {
  const role = roleFromToken((await cookies()).get(site.tokenCookie)?.value);

  return (
    <div className="flex min-h-screen bg-[#f8fafc] text-slate-800 font-sans antialiased">
      <Sidebar role={role} logout={logout} />
      <div className="flex flex-1 flex-col min-w-0">
        <TopHeader />
        <main className="flex-1 p-6 lg:p-8 overflow-y-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
