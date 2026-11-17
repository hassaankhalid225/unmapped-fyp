export interface NavItem {
  href: string;
  label: string;
  badge?: string | number;
  adminOnly?: boolean;
}

export interface NavSection {
  section?: string;
  items: NavItem[];
}

export const navSections: NavSection[] = [
  {
    items: [
      { href: "/dashboard", label: "Dashboard" },
      { href: "/candidates", label: "Verification Queue", badge: "7" },
      { href: "/places", label: "Places & Spots" },
      { href: "/hazards", label: "Hazard Alerts", badge: "2" },
    ],
  },
  {
    section: "System",
    items: [
      { href: "/users", label: "Users & Roles", adminOnly: true },
      { href: "/audit", label: "Audit Logs", adminOnly: true },
    ],
  },
];

// Flat export for backwards compatibility
export const nav = navSections.flatMap((s) => s.items);
