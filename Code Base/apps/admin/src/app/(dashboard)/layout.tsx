import { cookies } from "next/headers";

import { Sidebar } from "@/components/sidebar";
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
    <div className="flex min-h-screen">
      <Sidebar role={role} logout={logout} />
      <main className="flex-1 overflow-x-auto p-8">{children}</main>
    </div>
  );
}
