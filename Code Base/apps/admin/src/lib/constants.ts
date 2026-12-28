import type {
  AccessibilityType,
  AdminRole,
  DiscoverySource,
  HazardSeverity,
  HazardType,
  ServiceCategory,
  SpotCategory,
} from "@/types";

export const PAKISTAN_REGIONS = [
  "Gilgit-Baltistan",
  "Khyber Pakhtunkhwa",
  "Azad Jammu & Kashmir",
  "Islamabad Capital Territory",
  "Punjab",
  "Balochistan",
  "Sindh",
] as const;

export const SPOT_CATEGORIES: SpotCategory[] = [
  "Mountains",
  "Lakes",
  "Waterfalls",
  "Hiking Trails",
  "Viewpoints",
  "Valleys",
  "Historical Places",
  "Adventure Activities",
  "Restaurants",
  "Other",
];

export const ACCESSIBILITY_TYPES: AccessibilityType[] = [
  "Car",
  "Jeep",
  "Motorcycle",
  "Hiking / On Foot",
  "Restricted Access",
];

export const DISCOVERY_SOURCES: DiscoverySource[] = [
  "AI Discovery",
  "OpenStreetMap",
  "Manual Admin",
  "TikTok Mining",
  "Instagram Mining",
  "YouTube Travel",
  "Local Guide",
  "Community Submission",
];

export const SERVICE_CATEGORIES: ServiceCategory[] = [
  "Restaurant",
  "Hotel & Accommodation",
  "Fuel Station",
  "Rest Area",
  "Hospital",
  "Emergency Service",
  "Vehicle Repair",
];

export const HAZARD_TYPES: HazardType[] = [
  "Landslide",
  "Heavy Snowfall",
  "Flash Flood",
  "Road Closure",
  "Damaged Road",
  "Dangerous Weather",
  "Other",
];

export const HAZARD_SEVERITIES: HazardSeverity[] = [
  "Low",
  "Medium",
  "High",
  "Critical",
];

export const ROLE_LABELS: Record<AdminRole, string> = {
  SUPER_ADMIN: "Super Admin",
  ADMIN: "Admin",
  MODERATOR: "Moderator",
};

export const ROLE_PERMISSIONS: Record<AdminRole, string[]> = {
  SUPER_ADMIN: [
    "dashboard:view",
    "spots:manage",
    "verification:decide",
    "destinations:manage",
    "routes:manage",
    "services:manage",
    "hazards:publish",
    "users:suspend",
    "journeys:location_audit",
    "ml:monitor",
    "quality:manage",
    "reports:moderate",
    "payments:refund",
    "audit:view",
    "admins:manage",
    "settings:manage",
  ],
  ADMIN: [
    "dashboard:view",
    "spots:manage",
    "verification:decide",
    "destinations:manage",
    "routes:manage",
    "services:manage",
    "hazards:publish",
    "users:suspend",
    "journeys:location_audit",
    "ml:monitor",
    "quality:manage",
    "reports:moderate",
    "payments:view",
    "audit:view",
  ],
  MODERATOR: [
    "dashboard:view",
    "spots:view",
    "verification:decide",
    "destinations:view",
    "services:view",
    "hazards:view",
    "quality:manage",
    "reports:moderate",
  ],
};

export function hasPermission(role: AdminRole, permission: string): boolean {
  return ROLE_PERMISSIONS[role]?.includes(permission) ?? false;
}

export interface NavGroup {
  label: string;
  items: {
    title: string;
    href: string;
    icon: string;
    badgeKey?: "pendingVerification" | "activeHazards" | "openReports";
    requiredPermission?: string;
  }[];
}

export const SIDEBAR_NAV_GROUPS: NavGroup[] = [
  {
    label: "Command Center",
    items: [
      { title: "Dashboard", href: "/dashboard", icon: "LayoutDashboard" },
    ],
  },
  {
    label: "Discovery & Catalog",
    items: [
      { title: "Tourist Spots", href: "/spots", icon: "MapPin" },
      {
        title: "Verification Queue",
        href: "/verification",
        icon: "ShieldCheck",
        badgeKey: "pendingVerification",
      },
      {
        title: "Destination Management",
        href: "/destinations",
        icon: "Compass",
      },
      { title: "Routes & Itineraries", href: "/routes", icon: "Route" },
      {
        title: "Restaurants & Services",
        href: "/services",
        icon: "UtensilsCrossed",
      },
    ],
  },
  {
    label: "Safety & Operations",
    items: [
      {
        title: "Safety & Hazards",
        href: "/hazards",
        icon: "AlertTriangle",
        badgeKey: "activeHazards",
      },
      { title: "Users & Groups", href: "/users", icon: "Users" },
    ],
  },
  {
    label: "Intelligence & Quality",
    items: [
      { title: "AI / ML Monitoring", href: "/ai-ml", icon: "Cpu" },
      { title: "Data Quality", href: "/data-quality", icon: "DatabaseZap" },
      {
        title: "Ratings & Reports",
        href: "/reports",
        icon: "MessageSquareWarning",
        badgeKey: "openReports",
      },
    ],
  },
  {
    label: "Finance & Governance",
    items: [
      {
        title: "Payments & Transactions",
        href: "/payments",
        icon: "CreditCard",
      },
      { title: "Audit Logs", href: "/audit-logs", icon: "ScrollText" },
      { title: "Admin Settings", href: "/settings", icon: "Settings" },
    ],
  },
];
