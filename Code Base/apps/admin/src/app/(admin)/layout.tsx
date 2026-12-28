import * as React from "react";
import { AdminShell } from "@/components/layout/admin-shell";
import { AdminStoreProvider } from "@/components/providers/admin-store-provider";
import { ToastProvider } from "@/components/ui/toast";

export default function ProtectedAdminLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <ToastProvider>
      <AdminStoreProvider>
        <AdminShell>{children}</AdminShell>
      </AdminStoreProvider>
    </ToastProvider>
  );
}
