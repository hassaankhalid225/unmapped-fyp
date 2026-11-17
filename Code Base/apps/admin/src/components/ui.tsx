import React from "react";

export function PageHeader({
  title,
  subtitle,
  action,
}: {
  title: string;
  subtitle?: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">{title}</h1>
        {subtitle && <p className="mt-1 text-xs font-medium text-slate-500">{subtitle}</p>}
      </div>
      {action && <div className="flex items-center gap-2">{action}</div>}
    </div>
  );
}

export function StatCard({
  label,
  value,
  tone = "pine",
  sublabel,
}: {
  label: string;
  value: number | string;
  tone?: "pine" | "ember" | "danger";
  sublabel?: string;
}) {
  const colorMap = {
    pine: "text-slate-900",
    ember: "text-amber-700",
    danger: "text-rose-600",
  };

  return (
    <div className="rounded-2xl border border-slate-100 bg-white p-5 shadow-2xs">
      <p className="text-xs font-medium text-slate-500">{label}</p>
      <p className={`mt-2 text-3xl font-extrabold tracking-tight tabular-nums ${colorMap[tone]}`}>
        {value}
      </p>
      {sublabel && (
        <p className="mt-1 text-[11px] text-slate-400 font-medium">{sublabel}</p>
      )}
    </div>
  );
}

const TONES: Record<string, string> = {
  hidden: "bg-amber-50 text-amber-800 border border-amber-200/50",
  danger: "bg-rose-50 text-rose-700 border border-rose-200/50",
  warning: "bg-amber-50 text-amber-700 border border-amber-200/50",
  info: "bg-sky-50 text-sky-700 border border-sky-200/50",
  ok: "bg-emerald-50 text-emerald-700 border border-emerald-200/50",
  muted: "bg-slate-50 text-slate-600 border border-slate-200/60",
};

export function Badge({
  children,
  tone = "muted",
}: {
  children: React.ReactNode;
  tone?: keyof typeof TONES | string;
}) {
  const toneClasses = TONES[tone] ?? TONES.muted;
  return (
    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ${toneClasses}`}>
      {children}
    </span>
  );
}

export function Empty({ message }: { message: string }) {
  return (
    <div className="rounded-2xl border border-dashed border-slate-200 bg-white p-12 text-center text-sm font-medium text-slate-500 shadow-2xs">
      <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-slate-50 text-slate-400">
        <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" strokeWidth="1.5" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" d="m20.25 7.5-.625 10.632a2.25 2.25 0 0 1-2.247 2.118H6.622a2.25 2.25 0 0 1-2.247-2.118L3.75 7.5m8.25 3v6.75m0 0-3-3m3 3 3-3M3.375 7.5h17.25c.621 0 1.125-.504 1.125-1.125v-1.5c0-.621-.504-1.125-1.125-1.125H3.375c-.621 0-1.125.504-1.125 1.125v1.5c0 .621.504 1.125 1.125 1.125Z" />
        </svg>
      </div>
      <p>{message}</p>
    </div>
  );
}
