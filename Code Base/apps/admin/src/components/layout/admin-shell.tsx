"use client";

import * as React from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  AlertTriangle,
  Bell,
  ChevronLeft,
  ChevronRight,
  Compass,
  Cpu,
  CreditCard,
  DatabaseZap,
  LayoutDashboard,
  MapPin,
  Menu,
  MessageSquareWarning,
  Moon,
  Mountain,
  Route,
  ScrollText,
  Search,
  LogOut,
  Settings,
  ShieldCheck,
  Sun,
  User as UserIcon,
  Users,
  UtensilsCrossed,
  X,
} from "lucide-react";
import { useAdminStore } from "@/components/providers/admin-store-provider";
import { useTheme } from "@/components/providers/theme-provider";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { ROLE_LABELS, SIDEBAR_NAV_GROUPS } from "@/lib/constants";
import { cn, formatRelativeTime } from "@/lib/utils";

const ICON_MAP: Record<string, React.ComponentType<{ className?: string }>> = {
  LayoutDashboard,
  MapPin,
  ShieldCheck,
  Compass,
  Route,
  UtensilsCrossed,
  AlertTriangle,
  Users,
  Cpu,
  DatabaseZap,
  MessageSquareWarning,
  CreditCard,
  ScrollText,
  Settings,
};

export function AdminShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { theme, toggleTheme } = useTheme();
  const {
    session,
    signOut,
    spots,
    candidates,
    hazards,
    reports,
    notifications,
    markAllNotificationsRead,
    markNotificationRead,
  } = useAdminStore();

  const [collapsed, setCollapsed] = React.useState(false);
  const [mobileOpen, setMobileOpen] = React.useState(false);
  const [searchQuery, setSearchQuery] = React.useState("");
  const [searchOpen, setSearchOpen] = React.useState(false);

  const pendingVerificationCount = candidates.filter(
    (c) =>
      c.status === "New Candidate" ||
      c.status === "Under Review" ||
      c.status === "Needs More Evidence"
  ).length;
  const activeHazardsCount = hazards.filter((h) => h.status === "Active").length;
  const openReportsCount = reports.filter(
    (r) => r.status === "Open" || r.status === "Under Review"
  ).length;

  const badgeCounts = {
    pendingVerification: pendingVerificationCount,
    activeHazards: activeHazardsCount,
    openReports: openReportsCount,
  };

  const unreadNotifs = notifications.filter((n) => !n.read).length;

  const activePageTitle = React.useMemo(() => {
    for (const group of SIDEBAR_NAV_GROUPS) {
      for (const item of group.items) {
        if (pathname === item.href || pathname.startsWith(`${item.href}/`)) {
          return { group: group.label, title: item.title };
        }
      }
    }
    return { group: "Admin", title: "Dashboard" };
  }, [pathname]);

  const searchResults = React.useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return [];
    const results: { label: string; sub: string; href: string }[] = [];

    SIDEBAR_NAV_GROUPS.forEach((g) =>
      g.items.forEach((item) => {
        if (item.title.toLowerCase().includes(q)) {
          results.push({ label: item.title, sub: `Module · ${g.label}`, href: item.href });
        }
      })
    );

    spots
      .filter(
        (s) =>
          s.name.toLowerCase().includes(q) ||
          s.region.toLowerCase().includes(q) ||
          s.city.toLowerCase().includes(q)
      )
      .slice(0, 4)
      .forEach((s) =>
        results.push({
          label: s.name,
          sub: `Spot · ${s.city}, ${s.region}`,
          href: `/spots?q=${encodeURIComponent(s.name)}`,
        })
      );

    candidates
      .filter((c) => c.locationName.toLowerCase().includes(q))
      .slice(0, 3)
      .forEach((c) =>
        results.push({
          label: c.locationName,
          sub: `Candidate · ${c.status}`,
          href: `/verification?id=${encodeURIComponent(c.id)}`,
        })
      );

    hazards
      .filter((h) => h.title.toLowerCase().includes(q) || h.affectedLocation.toLowerCase().includes(q))
      .slice(0, 3)
      .forEach((h) =>
        results.push({
          label: h.title,
          sub: `Hazard · ${h.severity}`,
          href: `/hazards`,
        })
      );

    return results.slice(0, 8);
  }, [searchQuery, spots, candidates, hazards]);

  const renderSidebarContent = (isMobile = false) => (
    <div className="flex h-full flex-col bg-[#0B162C] text-slate-100">
      {/* Brand header */}
      <div className="flex h-16 items-center justify-between border-b border-slate-800/80 px-4">
        <Link
          href="/dashboard"
          className="flex items-center gap-2.5 overflow-hidden"
          onClick={() => isMobile && setMobileOpen(false)}
        >
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-blue-600 text-white shadow-sm">
            <Mountain className="h-5 w-5" />
          </div>
          {(!collapsed || isMobile) && (
            <div className="min-w-0">
              <div className="flex items-center gap-1.5">
                <span className="text-sm font-bold tracking-wider text-white">
                  UNMAPPED
                </span>
                <span className="rounded bg-blue-500/20 px-1.5 py-0.5 font-mono text-[9px] font-semibold text-blue-300">
                  ADMIN
                </span>
              </div>
              <p className="truncate text-[10px] text-slate-400">
                Pakistan Geo-Command
              </p>
            </div>
          )}
        </Link>

        {isMobile ? (
          <button
            type="button"
            onClick={() => setMobileOpen(false)}
            className="rounded-md p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white"
            aria-label="Close navigation menu"
          >
            <X className="h-5 w-5" />
          </button>
        ) : (
          <button
            type="button"
            onClick={() => setCollapsed((c) => !c)}
            className="hidden rounded-md p-1 text-slate-400 hover:bg-slate-800 hover:text-white lg:inline-flex"
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            {collapsed ? (
              <ChevronRight className="h-4 w-4" />
            ) : (
              <ChevronLeft className="h-4 w-4" />
            )}
          </button>
        )}
      </div>

      {/* Navigation groups */}
      <nav className="flex-1 space-y-5 overflow-y-auto px-3 py-4">
        {SIDEBAR_NAV_GROUPS.map((group) => (
          <div key={group.label}>
            {(!collapsed || isMobile) && (
              <div className="mb-1.5 px-2.5 text-[10px] font-semibold uppercase tracking-wider text-slate-400/80">
                {group.label}
              </div>
            )}
            <div className="space-y-0.5">
              {group.items.map((item) => {
                const Icon = ICON_MAP[item.icon] ?? LayoutDashboard;
                const isActive =
                  pathname === item.href ||
                  pathname.startsWith(`${item.href}/`);
                const badgeVal = item.badgeKey
                  ? badgeCounts[item.badgeKey]
                  : 0;

                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => isMobile && setMobileOpen(false)}
                    title={collapsed && !isMobile ? item.title : undefined}
                    className={cn(
                      "group flex items-center justify-between rounded-lg px-2.5 py-2 text-xs font-medium transition-colors",
                      isActive
                        ? "bg-blue-600 text-white shadow-sm"
                        : "text-slate-300 hover:bg-slate-800/80 hover:text-white",
                      collapsed && !isMobile && "justify-center px-2"
                    )}
                  >
                    <span className="flex items-center gap-2.5 truncate">
                      <Icon
                        className={cn(
                          "h-4 w-4 shrink-0",
                          isActive
                            ? "text-white"
                            : "text-slate-400 group-hover:text-slate-200"
                        )}
                      />
                      {(!collapsed || isMobile) && (
                        <span className="truncate">{item.title}</span>
                      )}
                    </span>
                    {(!collapsed || isMobile) && badgeVal > 0 && (
                      <span
                        className={cn(
                          "ml-2 inline-flex min-w-[1.25rem] items-center justify-center rounded-full px-1.5 py-0.5 font-mono text-[10px] font-semibold",
                          isActive
                            ? "bg-white/20 text-white"
                            : item.badgeKey === "activeHazards"
                              ? "bg-red-500/20 text-red-300"
                              : "bg-amber-500/20 text-amber-300"
                        )}
                      >
                        {badgeVal}
                      </span>
                    )}
                  </Link>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      {/* Bottom admin profile summary */}
      <div className="border-t border-slate-800/80 p-3">
        <div
          className={cn(
            "flex items-center gap-2.5 rounded-lg bg-slate-900/80 p-2",
            collapsed && !isMobile && "justify-center"
          )}
        >
          <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-blue-600/25 text-xs font-bold text-blue-300">
            {session.name
              .split(" ")
              .map((w) => w[0])
              .join("")
              .slice(0, 2)
              .toUpperCase()}
          </div>
          {(!collapsed || isMobile) && (
            <div className="min-w-0 flex-1">
              <p className="truncate text-xs font-semibold text-white">
                {session.name}
              </p>
              <p className="truncate text-[10px] text-slate-400">
                {ROLE_LABELS[session.role]}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen bg-background">
      {/* Desktop sidebar */}
      <aside
        className={cn(
          "sticky top-0 hidden h-screen shrink-0 border-r border-slate-800 transition-all duration-200 lg:block",
          collapsed ? "w-[72px]" : "w-64"
        )}
      >
        {renderSidebarContent(false)}
      </aside>

      {/* Mobile slide-over sidebar */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-950/60 backdrop-blur-xs"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-10 h-full w-68 max-w-[82vw] shadow-2xl">
            {renderSidebarContent(true)}
          </aside>
        </div>
      )}

      {/* Main workspace column */}
      <div className="flex min-w-0 flex-1 flex-col">
        {/* Top Navbar */}
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-3 border-b border-border bg-card/95 px-4 backdrop-blur sm:px-6">
          <div className="flex min-w-0 items-center gap-3">
            <Button
              variant="ghost"
              size="icon"
              className="lg:hidden"
              onClick={() => setMobileOpen(true)}
              aria-label="Open menu"
            >
              <Menu className="h-5 w-5" />
            </Button>

            <div className="hidden items-center gap-1.5 text-xs text-muted-foreground sm:flex">
              <Link href="/dashboard" className="hover:text-foreground">
                UNMAPPED
              </Link>
              <span>/</span>
              <span>{activePageTitle.group}</span>
              <span>/</span>
              <span className="font-semibold text-foreground">
                {activePageTitle.title}
              </span>
            </div>
            <span className="truncate text-sm font-semibold sm:hidden">
              {activePageTitle.title}
            </span>
          </div>

          {/* Right actions: Global Search, Notifications, Theme, Profile */}
          <div className="flex items-center gap-2">
            {/* Global search */}
            <div className="relative hidden md:block">
              <Search className="pointer-events-none absolute left-2.5 top-2.5 h-3.5 w-3.5 text-muted-foreground" />
              <input
                type="search"
                value={searchQuery}
                onFocus={() => setSearchOpen(true)}
                onBlur={() => setTimeout(() => setSearchOpen(false), 180)}
                onChange={(e) => {
                  setSearchQuery(e.target.value);
                  setSearchOpen(true);
                }}
                placeholder="Search spots, candidates, hazards…"
                className="h-8 w-56 rounded-md border border-input bg-background pl-8 pr-3 text-xs placeholder:text-muted-foreground focus:w-72 focus:outline-none focus:ring-2 focus:ring-ring transition-all"
              />
              {searchOpen && searchQuery.trim() && (
                <div className="absolute right-0 top-10 z-50 w-80 overflow-hidden rounded-xl border border-border bg-popover p-1.5 shadow-elevated">
                  {searchResults.length === 0 ? (
                    <div className="px-3 py-4 text-center text-xs text-muted-foreground">
                      No matching records for &ldquo;{searchQuery}&rdquo;
                    </div>
                  ) : (
                    searchResults.map((res, idx) => (
                      <button
                        key={`${res.href}-${idx}`}
                        type="button"
                        onMouseDown={() => {
                          setSearchQuery("");
                          setSearchOpen(false);
                          router.push(res.href);
                        }}
                        className="flex w-full flex-col rounded-lg px-3 py-2 text-left hover:bg-secondary"
                      >
                        <span className="text-xs font-medium text-foreground">
                          {res.label}
                        </span>
                        <span className="text-[11px] text-muted-foreground">
                          {res.sub}
                        </span>
                      </button>
                    ))
                  )}
                </div>
              )}
            </div>

            {/* Theme toggle */}
            <Button
              variant="ghost"
              size="icon"
              onClick={toggleTheme}
              aria-label="Toggle color theme"
              title={
                theme === "light"
                  ? "Switch to dark mode"
                  : "Switch to light mode"
              }
            >
              {theme === "light" ? (
                <Moon className="h-4 w-4" />
              ) : (
                <Sun className="h-4 w-4" />
              )}
            </Button>

            {/* Notifications */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button
                  variant="ghost"
                  size="icon"
                  className="relative"
                  aria-label="Notifications"
                >
                  <Bell className="h-4 w-4" />
                  {unreadNotifs > 0 && (
                    <span className="absolute right-1.5 top-1.5 flex h-2 w-2 rounded-full bg-red-600" />
                  )}
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-80">
                <div className="flex items-center justify-between px-2.5 py-1.5">
                  <DropdownMenuLabel className="p-0">
                    Platform Alerts ({unreadNotifs} unread)
                  </DropdownMenuLabel>
                  {unreadNotifs > 0 && (
                    <button
                      type="button"
                      onClick={markAllNotificationsRead}
                      className="text-[11px] font-medium text-accent hover:underline"
                    >
                      Mark all read
                    </button>
                  )}
                </div>
                <DropdownMenuSeparator />
                {notifications.length === 0 && (
                  <p className="px-2.5 py-4 text-center text-xs text-muted-foreground">
                    Nothing needs your attention.
                  </p>
                )}
                {notifications.map((n) => (
                  <DropdownMenuItem
                    key={n.id}
                    onClick={() => {
                      markNotificationRead(n.id);
                      router.push(n.href);
                    }}
                    className={cn(
                      "flex flex-col items-start gap-0.5 py-2",
                      !n.read && "bg-blue-50/60 dark:bg-blue-950/30"
                    )}
                  >
                    <div className="flex w-full items-center justify-between gap-2">
                      <span className="text-xs font-semibold">{n.title}</span>
                      <span className="text-[10px] text-muted-foreground">
                        {formatRelativeTime(n.timestamp)}
                      </span>
                    </div>
                    <span className="text-[11px] text-muted-foreground">
                      {n.description}
                    </span>
                  </DropdownMenuItem>
                ))}
              </DropdownMenuContent>
            </DropdownMenu>

            {/* Admin profile menu */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <button
                  type="button"
                  className="flex items-center gap-2 rounded-lg border border-border bg-card px-2.5 py-1.5 text-left hover:bg-secondary"
                >
                  <div className="flex h-6 w-6 items-center justify-center rounded-full bg-primary text-[10px] font-bold text-primary-foreground">
                    {session.name
                      .split(" ")
                      .map((w) => w[0])
                      .join("")
                      .slice(0, 2)
                      .toUpperCase()}
                  </div>
                  <div className="hidden text-left sm:block">
                    <div className="text-xs font-semibold leading-none">
                      {session.name}
                    </div>
                    <div className="mt-0.5 text-[10px] leading-none text-muted-foreground">
                      {ROLE_LABELS[session.role]}
                    </div>
                  </div>
                </button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-56">
                <DropdownMenuLabel>
                  <div className="text-xs font-semibold">{session.name}</div>
                  <div className="text-[11px] font-normal text-muted-foreground">
                    {session.email}
                  </div>
                </DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem onClick={() => router.push("/settings")}>
                  <UserIcon className="h-3.5 w-3.5" />
                  Profile & Role Permissions
                </DropdownMenuItem>
                <DropdownMenuItem onClick={() => router.push("/audit-logs")}>
                  <ScrollText className="h-3.5 w-3.5" />
                  Security Audit Logs
                </DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem onClick={() => void signOut()}>
                  <LogOut className="h-3.5 w-3.5" />
                  Sign Out
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </header>

        {/* Page body */}
        <main className="flex-1 p-4 sm:p-6 lg:p-8">{children}</main>
      </div>
    </div>
  );
}
