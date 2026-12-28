"use client";

import { useState } from "react";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { site } from "@/config/site";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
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
        setError(data.error || "Invalid email or password.");
        setLoading(false);
        return;
      }

      router.push("/dashboard");
      router.refresh();
    } catch {
      setError("Network error. Please try again.");
      setLoading(false);
    }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-[#f8fafc] p-6 font-sans">
      <div className="w-full max-w-sm rounded-2xl border border-slate-100 bg-white p-7 shadow-xs">
        {/* Brand Header */}
        <div className="mb-5 flex items-center gap-3">
          <Image
            src="/unmapped-mark.svg"
            alt="Unmapped Logo"
            width={44}
            height={44}
            className="h-11 w-11 shrink-0 drop-shadow-xs"
            priority
          />
          <div>
            <h1 className="text-xl font-extrabold tracking-tight text-slate-900">{site.name}</h1>
            <p className="text-xs text-slate-400">{site.tagline}</p>
          </div>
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
              autoComplete="username"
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
              autoComplete="current-password"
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
            {loading ? "Signing in…" : "Sign in"}
          </button>
        </form>
      </div>
    </main>
  );
}
