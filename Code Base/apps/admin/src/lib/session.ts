import type { AdminSession } from "@/types";

/**
 * The panel has no login. It works only on demo data kept in the visitor's own
 * browser, so there is nothing to protect. Do NOT connect it to the live backend
 * before a real login is added again.
 */
export const DEMO_SESSION: AdminSession = {
  id: "adm-env-01",
  name: "Ahsan Tariq",
  email: "superadmin@unmapped.pk",
  role: "SUPER_ADMIN",
  issuedAt: 0,
  expiresAt: 0,
};
