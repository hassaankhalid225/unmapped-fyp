"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { site } from "@/config/site";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("admin@unmapped.pk");
  const [password, setPassword] = useState("1234");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const res = await fetch("/api/auth", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        setError(data.error || "Password ghalat hai. Password 1234 enter karein.");
        setLoading(false);
        return;
      }

      router.push("/dashboard");
      router.refresh();
    } catch {
      setError("Login network error. Dobara koshish karein.");
      setLoading(false);
    }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-[#f8fafc] p-6 font-sans">
      <div className="w-full max-w-sm rounded-2xl border border-slate-100 bg-white p-7 shadow-xs">
        {/* Brand Header */}
        <div className="mb-5 flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-600 text-white shadow-sm shadow-emerald-600/20">
            <svg className="h-6 w-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 2L3 19h18L12 2z" />
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v4m0 4h.01" />
            </svg>
          </div>
          <div>
            <h1 className="text-xl font-extrabold tracking-tight text-slate-900">{site.name}</h1>
            <p className="text-xs text-slate-400">{site.tagline}</p>
          </div>
        </div>

        {/* Demo Credentials Info Box */}
        <div className="mb-5 rounded-xl border border-emerald-100 bg-emerald-50/70 p-3.5 text-xs text-emerald-950">
          <p className="font-bold text-emerald-900">Admin Login (Dummy / Demo Mode)</p>
          <p className="mt-1 text-emerald-800">
            User / Email: <code className="rounded bg-white/80 px-1 py-0.5 font-bold">admin@unmapped.pk</code> (ya <code className="rounded bg-white/80 px-1 py-0.5 font-bold">admin</code>)
          </p>
          <p className="mt-1 text-emerald-800">
            Password: <code className="rounded bg-emerald-600 px-1.5 py-0.5 font-bold text-white">1234</code>
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-600" htmlFor="email">
              Email / Username
            </label>
            <input
              id="email"
              name="email"
              type="text"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="admin@unmapped.pk"
              required
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3.5 py-2.5 text-xs font-medium text-slate-800 transition focus:border-slate-400 focus:bg-white focus:outline-none focus:ring-1 focus:ring-slate-400"
            />
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-600" htmlFor="password">
              Password
            </label>
            <input
              id="password"
              name="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="1234"
              required
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3.5 py-2.5 text-xs font-medium text-slate-800 transition focus:border-slate-400 focus:bg-white focus:outline-none focus:ring-1 focus:ring-slate-400"
            />
          </div>

          {error && (
            <p className="rounded-lg bg-rose-50 p-2.5 text-xs font-semibold text-rose-600">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-slate-900 py-2.5 text-xs font-bold text-white shadow-xs transition hover:bg-slate-800 active:scale-[0.99] disabled:opacity-50"
          >
            {loading ? "Signing in…" : "Sign In with Password: 1234"}
          </button>
        </form>
      </div>
    </main>
  );
}
