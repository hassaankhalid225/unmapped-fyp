"use client";

import { usePathname } from "next/navigation";
import { useState } from "react";

export function TopHeader() {
  const pathname = usePathname();
  const [search, setSearch] = useState("");

  const pageTitles: Record<string, string> = {
    "/dashboard": "Dashboard",
    "/candidates": "Verification Queue",
    "/places": "Places & Spots",
    "/hazards": "Hazard Alerts",
    "/bookings": "Bookings",
    "/users": "Users & Permissions",
    "/audit": "Audit Logs",
  };

  const title = Object.entries(pageTitles).find(([p]) => pathname.startsWith(p))?.[1] ?? "Dashboard";

  return (
    <header className="sticky top-0 z-20 flex h-20 items-center justify-between border-b border-slate-100 bg-white/90 px-8 backdrop-blur-md">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">{title}</h1>
      </div>

      <div className="flex items-center gap-4">
        {/* Search bar matching screenshot: rounded-full, Search in here... */}
        <div className="relative">
          <div className="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3.5 text-slate-400">
            <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="2" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z" />
            </svg>
          </div>
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search in here..."
            className="w-64 rounded-full border border-slate-200 bg-white py-2 pl-10 pr-4 text-xs font-medium text-slate-700 placeholder:text-slate-400 shadow-xs transition hover:border-slate-300 focus:border-slate-500 focus:outline-none focus:ring-1 focus:ring-slate-500"
          />
        </div>
      </div>
    </header>
  );
}

