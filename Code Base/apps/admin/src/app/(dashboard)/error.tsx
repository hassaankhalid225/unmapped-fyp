"use client";

/** Shown when a backend request fails, instead of falling back to sample data. */
export default function DashboardError({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <div className="rounded-2xl border border-rose-200 bg-rose-50 p-8 text-center">
      <h2 className="text-base font-bold text-rose-800">Couldn&apos;t load data from the backend</h2>
      <p className="mt-2 text-sm text-rose-700">
        The API returned an error or is unreachable. Nothing on this page is sample data, so it stays empty until the
        request succeeds.
      </p>
      {error.digest && <p className="mt-2 font-mono text-xs text-rose-500">Ref: {error.digest}</p>}
      <button className="btn-ghost mt-4" onClick={reset}>
        Try again
      </button>
    </div>
  );
}
