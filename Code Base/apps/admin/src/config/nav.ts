export const nav = [
  { href: "/dashboard", label: "Dashboard", icon: "▦" },
  { href: "/candidates", label: "Verification queue", icon: "✓" },
  { href: "/places", label: "Places", icon: "◉" },
  { href: "/hazards", label: "Hazard alerts", icon: "⚠" },
  { href: "/users", label: "Users", icon: "☺", adminOnly: true },
  { href: "/audit", label: "Audit log", icon: "≡", adminOnly: true },
] as const;
