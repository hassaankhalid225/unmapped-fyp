import * as React from "react";
import { AdminShell } from "@/components/layout/admin-shell";
import { AdminStoreProvider } from "@/components/providers/admin-store-provider";
import { ToastProvider } from "@/components/ui/toast";
import { DEMO_SESSION } from "@/lib/session";

export default function ProtectedAdminLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <ToastProvider>
      <AdminStoreProvider session={DEMO_SESSION}>
        <AdminShell>{children}</AdminShell>
      </AdminStoreProvider>
    </ToastProvider>
  );
}
