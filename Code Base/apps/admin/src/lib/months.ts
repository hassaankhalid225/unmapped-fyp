/** Shown when nobody has filled in a detail yet. */
export const NOT_SPECIFIED = "Not specified";

const NAMES = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];
const WORD = /[a-z]+/gi;

function monthNo(word: string): number {
  const w = word.toLowerCase();
  return w.length < 3 ? 0 : NAMES.findIndex((n) => n.toLowerCase().startsWith(w) || w === "sept" && n === "September") + 1;
}

/** "May – October, December" -> [5,6,7,8,9,10,12]. [] means all year; null means it could not be read. */
export function parseMonths(text: string): number[] | null {
  if (/\b(all|any|whole)\b.*\b(year|time|months?)\b|year[- ]round/i.test(text)) return [];
  const out = new Set<number>();
  for (const part of text.split(/,|;|&|\/|\band\b/i)) {
    if (!part.trim()) continue;
    const range = part.split(/–|—|-|\bto\b/i);
    const ends = range.map((p) => (p.match(WORD) ?? []).map(monthNo).find((m) => m > 0) ?? 0);
    if (ends.some((m) => m === 0) || ends.length > 2) return null;
    const [from, to = from] = ends;
    for (let m = from; ; m = (m % 12) + 1) {
      out.add(m);
      if (m === to) break;
    }
  }
  return out.size > 0 ? [...out].sort((a, b) => a - b) : null;
}

/** [5,6,7] -> "May – July"; a range across the new year stays together. */
export function formatMonths(months: number[]): string {
  if (months.length === 0 || months.length === 12) return "All year";
  const has = new Set(months);
  const parts: string[] = [];
  for (let m = 1; m <= 12; m++) {
    const before = m === 1 ? 12 : m - 1;
    if (!has.has(m) || has.has(before)) continue;
    let end = m;
    while (has.has((end % 12) + 1)) end = (end % 12) + 1;
    parts.push(end === m ? NAMES[m - 1] : `${NAMES[m - 1]} – ${NAMES[end - 1]}`);
  }
  return parts.join(", ");
}
