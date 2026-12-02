"use client";

import Link from "next/link";
import Image from "next/image";
import { usePathname } from "next/navigation";
import { navSections } from "@/config/nav";
import type { Me } from "@/lib/api/types";

// Clean, crisp SVG icons for real functional pages
function NavIcon({ name }: { name: string }) {
  switch (name) {
    case "Dashboard":
      return (
        <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="2" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 6A2.25 2.25 0 0 1 6 3.75h2.25A2.25 2.25 0 0 1 10.5 6v2.25a2.25 2.25 0 0 1-2.25 2.25H6a2.25 2.25 0 0 1-2.25-2.25V6ZM3.75 15.75A2.25 2.25 0 0 1 6 13.5h2.25a2.25 2.25 0 0 1 2.25 2.25V18a2.25 2.25 0 0 1-2.25 2.25H6A2.25 2.25 0 0 1 3.75 18v-2.25ZM13.5 6a2.25 2.25 0 0 1 2.25-2.25H18A2.25 2.25 0 0 1 20.25 6v2.25A2.25 2.25 0 0 1 18 10.5h-2.25a2.25 2.25 0 0 1-2.25-2.25V6ZM13.5 15.75a2.25 2.25 0 0 1 2.25-2.25H18a2.25 2.25 0 0 1 2.25 2.25V18A2.25 2.25 0 0 1 18 20.25h-2.25A2.25 2.25 0 0 1 13.5 18v-2.25Z" />
        </svg>
      );
    case "Verification Queue":
      return (
        <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="1.9" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75 11.25 15 15 9.75M21 12c0 1.268-.63 2.39-1.593 3.068a3.745 3.745 0 0 1-1.043 3.296 3.745 3.745 0 0 1-3.296 1.043A3.745 3.745 0 0 1 12 21c-1.268 0-2.39-.63-3.068-1.593a3.746 3.746 0 0 1-3.296-1.043 3.745 3.745 0 0 1-1.043-3.296A3.745 3.745 0 0 1 3 12c0-1.268.63-2.39 1.593-3.068a3.745 3.745 0 0 1 1.043-3.296 3.746 3.746 0 0 1 3.296-1.043A3.746 3.746 0 0 1 12 3c1.268 0 2.39.63 3.068 1.593a3.746 3.746 0 0 1 3.296 1.043 3.746 3.746 0 0 1 1.043 3.296A3.745 3.745 0 0 1 21 12Z" />
        </svg>
      );
    case "Places & Spots":
      return (
        <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="1.9" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" d="M15 10.5a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" />
          <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 10.5a7.5 7.5 0 1 1 15 0Z" />
        </svg>
      );
    case "Hazard Alerts":
      return (
        <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="1.9" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126ZM12 15.75h.007v.008H12v-.008Z" />
        </svg>
      );
    case "Bookings":
      return (
        <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="1.9" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" d="M16.5 6v.75m0 3v.75m0 3v.75m0 3V18m-9-5.25h5.25M7.5 15h3M3.375 5.25c-.621 0-1.125.504-1.125 1.125v3.026a2.999 2.999 0 0 1 0 5.198v3.026c0 .621.504 1.125 1.125 1.125h17.25c.621 0 1.125-.504 1.125-1.125v-3.026a2.999 2.999 0 0 1 0-5.198V6.375c0-.621-.504-1.125-1.125-1.125H3.375Z" />
        </svg>
      );
    case "Users & Roles":
      return (
        <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="1.9" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" d="M15 19.128a9.38 9.38 0 0 0 2.625.372 9.337 9.337 0 0 0 4.121-.952 4.125 4.125 0 0 0-7.533-2.493M15 19.128v-.003c0-1.113-.285-2.16-.786-3.07M15 19.128v.106A12.318 12.318 0 0 1 8.624 21c-2.331 0-4.512-.645-6.374-1.766l-.001-.109a6.375 6.375 0 0 1 11.964-3.07M12 6.375a3.375 3.375 0 1 1-6.75 0 3.375 3.375 0 0 1 6.75 0Zm8.25 2.25a2.625 2.625 0 1 1-5.25 0 2.625 2.625 0 0 1 5.25 0Z" />
        </svg>
      );
    case "Audit Logs":
      return (
        <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="1.9" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h3.75M9 15h3.75M9 18h3.75m3 .75H18a2.25 2.25 0 0 0 2.25-2.25V6.108c0-1.135-.845-2.098-1.976-2.192a48.424 48.424 0 0 0-1.123-.08m-5.801 0c-.065.21-.1.433-.1.664 0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75 2.25 2.25 0 0 0-.1-.664m-5.8 0A2.251 2.251 0 0 1 13.5 2.25H15c1.012 0 1.867.668 2.15 1.586m-5.8 0c-.376.023-.75.05-1.124.08C9.095 4.01 8.25 4.973 8.25 6.108V8.25m0 0H4.875c-.621 0-1.125.504-1.125 1.125v11.25c0 .621.504 1.125 1.125 1.125h9.75c.621 0 1.125-.504 1.125-1.125V9.375c0-.621-.504-1.125-1.125-1.125H8.25ZM6.75 12h.008v.008H6.75V12Zm0 3h.008v.008H6.75V15Zm0 3h.008v.008H6.75V18Z" />
        </svg>
      );
    default:
      return <span className="text-xs">●</span>;
  }
}

export function Sidebar({
  role,
  logout,
  badges = {},
  me = null,
}: {
  role: string;
  logout: () => Promise<void>;
  badges?: Record<string, number>;
  me?: Me | null;
}) {
  const path = usePathname();
  const displayName = me?.full_name || me?.email || "Admin";
  const initials =
    displayName
      .split(/[\s@.]+/)
      .filter(Boolean)
      .slice(0, 2)
      .map((w) => w[0]!.toUpperCase())
      .join("") || "A";

  return (
    <aside className="sticky top-0 flex h-screen w-64 shrink-0 flex-col border-r border-slate-100 bg-white p-5 font-sans overflow-y-auto">
      {/* Brand logo (Official Unmapped Logo Mark + Unmapped.pk) */}
      <Link href="/dashboard" className="mb-6 flex items-center gap-3 px-1 transition hover:opacity-90">
        <Image
          src="/unmapped-mark.svg"
          alt="Unmapped Logo"
          width={38}
          height={38}
          className="h-9 w-9 shrink-0 drop-shadow-xs"
          priority
        />
        <div>
          <span className="text-xl font-extrabold tracking-tight text-slate-900">Unmapped</span>
          <span className="ml-1 text-[10px] font-bold text-emerald-600 uppercase tracking-wider">.pk</span>
        </div>
      </Link>

      {/* User profile card (Avatar + Name + Super Admin + Settings gear shortcut) */}
      <div className="mb-6 flex items-center justify-between rounded-2xl border border-slate-100 bg-slate-50/80 p-2.5 shadow-2xs">
        <div className="flex items-center gap-3">
          <div className="relative flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-linear-to-tr from-emerald-600 to-teal-400 font-bold text-white shadow-2xs">
            {initials}
          </div>
          <div className="min-w-0 leading-tight">
            <p className="truncate text-xs font-bold text-slate-900" title={me?.email}>{displayName}</p>
            <p className="text-[11px] font-medium text-slate-400 capitalize">{role === "admin" ? "Super Admin" : role}</p>
          </div>
        </div>
        <Link
          href="/users"
          title="Account settings & users"
          className="flex h-7 w-7 items-center justify-center rounded-lg text-slate-400 transition hover:bg-white hover:text-slate-700 hover:shadow-xs"
        >
          <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="1.8" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" d="M9.594 3.94c.09-.542.56-.94 1.11-.94h2.593c.55 0 1.02.398 1.11.94l.213 1.281c.063.374.313.686.646.87.333.184.732.203 1.082.053l1.205-.516a1.125 1.125 0 0 1 1.378.369l1.296 2.244c.32.553.185 1.258-.322 1.656l-1.037.813c-.302.237-.441.62-.366.998.076.377.33.682.68.814l1.218.46c.582.22.955.787.915 1.411l-.096 2.591a1.125 1.125 0 0 1-.828 1.038l-1.258.337c-.368.098-.652.378-.748.748-.096.37.03.766.332 1.003l1.038.813c.507.398.642 1.103.322 1.656l-1.296 2.244a1.125 1.125 0 0 1-1.378.369l-1.205-.516c-.35-.15-.75-.13-1.082.053-.333.184-.583.496-.646.87l-.213 1.281c-.09.542-.56.94-1.11.94h-2.593c-.55 0-1.02-.398-1.11-.94l-.213-1.281c-.063-.374-.313-.686-.646-.87-.333-.184-.732-.203-1.082-.053l-1.205.516a1.125 1.125 0 0 1-1.378-.369l-1.296-2.244c-.32-.553-.185-1.258.322-1.656l1.037-.813c.302-.237.441-.62.366-.998-.076-.377-.33-.682-.68-.814l-1.218-.46a1.125 1.125 0 0 1-.915-1.411l.096-2.591a1.125 1.125 0 0 1 .828-1.038l1.258-.337c.368-.098.652-.378.748-.748.096-.37-.03-.766-.332-1.003l-1.038-.813a1.125 1.125 0 0 1-.322-1.656l1.296-2.244a1.125 1.125 0 0 1 1.378-.369l1.205.516c.35.15.75.13 1.082-.053.333-.184.583-.496.646-.87l.213-1.281Z" />
            <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" />
          </svg>
        </Link>
      </div>

      {/* Nav Menu items (Only real functional routes) */}
      <nav className="flex-1 space-y-6">
        {navSections.map((section, sIdx) => {
          const visibleItems = section.items.filter(
            (item) => !item.adminOnly || role === "admin"
          );
          if (visibleItems.length === 0) return null;

          return (
            <div key={sIdx} className="space-y-1">
              {section.section && (
                <p className="px-3 pb-1 text-[11px] font-semibold tracking-wider text-slate-400">
                  {section.section}
                </p>
              )}
              {visibleItems.map((item) => {
                const isActive =
                  item.href === "/dashboard"
                    ? path === "/dashboard"
                    : path.startsWith(item.href);

                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`group flex items-center justify-between rounded-xl px-3.5 py-2.5 text-xs font-semibold transition ${
                      isActive
                        ? "bg-[#18181b] text-white shadow-xs"
                        : "text-slate-500 hover:bg-slate-100/70 hover:text-slate-900"
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <span className={isActive ? "text-white" : "text-slate-400 group-hover:text-slate-700"}>
                        <NavIcon name={item.label} />
                      </span>
                      <span>{item.label}</span>
                    </div>

                    {/* Live count from the backend; hidden when zero */}
                    {(badges[item.href] ?? 0) > 0 && (
                      <span
                        className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                          isActive
                            ? "bg-white/20 text-white"
                            : "bg-emerald-50 text-emerald-700"
                        }`}
                      >
                        {badges[item.href]}
                      </span>
                    )}
                  </Link>
                );
              })}
            </div>
          );
        })}
      </nav>

      {/* Logout button at bottom */}
      <div className="pt-4 border-t border-slate-100">
        <form action={logout}>
          <button
            type="submit"
            className="flex w-full items-center gap-3 rounded-xl px-3.5 py-2.5 text-xs font-semibold text-slate-500 transition hover:bg-rose-50 hover:text-rose-600"
          >
            <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="1.9" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 9V5.25A2.25 2.25 0 0 0 13.5 3h-6a2.25 2.25 0 0 0-2.25 2.25v13.5A2.25 2.25 0 0 0 7.5 21h6a2.25 2.25 0 0 0 2.25-2.25V15M12 9l-3 3m0 0 3 3m-3-3h12.75" />
            </svg>
            <span>Log out</span>
          </button>
        </form>
      </div>
    </aside>
  );
}
