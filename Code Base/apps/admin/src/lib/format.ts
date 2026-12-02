export const pct = (v: number | null | undefined) => (v == null ? "—" : `${Math.round(v * 100)}%`);
export const dateTime = (iso: string | null) =>
  iso ? new Date(iso).toLocaleString("en-PK", { dateStyle: "medium", timeStyle: "short" }) : "—";
/** Integer PKR (AGENTS.md §7) shown as "Rs 24,999". */
export const pkr = (v: number | null | undefined) =>
  v == null ? "—" : `Rs ${Math.round(v).toLocaleString("en-PK")}`;
