"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { nav } from "@/config/nav";
import { site } from "@/config/site";

export function Sidebar({ role, logout }: { role: string; logout: () => Promise<void> }) {
  const path = usePathname();
  return (
    <aside className="flex w-60 shrink-0 flex-col border-r border-line bg-white p-4">
      <div className="mb-6 px-2">
        <p className="text-lg font-extrabold text-pine">{site.name}</p>
        <p className="text-xs capitalize text-slate2">{role}</p>
      </div>
      <nav className="flex-1 space-y-1">
        {nav
          .filter((n) => !("adminOnly" in n && n.adminOnly) || role === "admin")
          .map((n) => (
            <Link
              key={n.href}
              href={n.href}
              className={`flex items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium ${
                path.startsWith(n.href) ? "bg-pine-light text-pine" : "text-slate2 hover:bg-mist"
              }`}
            >
              <span aria-hidden>{n.icon}</span>
              {n.label}
            </Link>
          ))}
      </nav>
      <form action={logout}>
        <button className="btn-ghost w-full">Log out</button>
      </form>
    </aside>
  );
}
