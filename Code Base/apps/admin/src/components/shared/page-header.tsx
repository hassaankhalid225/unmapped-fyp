import * as React from "react";
import { Badge } from "@/components/ui/badge";
import { Database } from "lucide-react";

interface PageHeaderProps {
  title: string;
  description: string;
  isDemoData?: boolean;
  actions?: React.ReactNode;
}

export function PageHeader({
  title,
  description,
  isDemoData = true,
  actions,
}: PageHeaderProps) {
  return (
    <div className="flex flex-col gap-3 border-b border-border/70 pb-5 sm:flex-row sm:items-center sm:justify-between">
      <div className="space-y-1">
        <div className="flex flex-wrap items-center gap-2.5">
          <h1 className="text-xl font-bold tracking-tight text-foreground sm:text-2xl">
            {title}
          </h1>
          {isDemoData && (
            <Badge variant="demo" className="gap-1 font-mono text-[10px]">
              <Database className="h-3 w-3" />
              DEMO DATA · LOCAL STORE
            </Badge>
          )}
        </div>
        <p className="text-sm text-muted-foreground">{description}</p>
      </div>
      {actions && (
        <div className="flex flex-wrap items-center gap-2">{actions}</div>
      )}
    </div>
  );
}
