export function PageHeader({ title, subtitle, action }: { title: string; subtitle?: string; action?: React.ReactNode }) {
  return (
    <div className="mb-6 flex items-end justify-between gap-4">
      <div>
        <h1 className="text-2xl font-extrabold">{title}</h1>
        {subtitle && <p className="text-sm text-slate2">{subtitle}</p>}
      </div>
      {action}
    </div>
  );
}

export function StatCard({ label, value, tone = "pine" }: { label: string; value: number | string; tone?: "pine" | "ember" | "danger" }) {
  const color = { pine: "text-pine", ember: "text-ember", danger: "text-danger" }[tone];
  return (
    <div className="card">
      <p className="text-xs font-semibold uppercase tracking-wide text-slate2">{label}</p>
      <p className={`mt-2 text-3xl font-extrabold tabular-nums ${color}`}>{value}</p>
    </div>
  );
}

const TONES: Record<string, string> = {
  hidden: "bg-ember text-white",
  danger: "bg-danger/10 text-danger",
  warning: "bg-warning/15 text-warning",
  info: "bg-glacier/10 text-glacier",
  ok: "bg-success/10 text-success",
  muted: "bg-mist text-slate2",
};

export function Badge({ children, tone = "muted" }: { children: React.ReactNode; tone?: keyof typeof TONES | string }) {
  return <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-semibold ${TONES[tone] ?? TONES.muted}`}>{children}</span>;
}

export function Empty({ message }: { message: string }) {
  return <div className="card text-center text-sm text-slate2">{message}</div>;
}
