"use client";

import { useActionState } from "react";

import { site } from "@/config/site";
import { login, type LoginState } from "./actions";

export default function LoginPage() {
  const [state, action, pending] = useActionState<LoginState, FormData>(login, {});
  return (
    <main className="grid min-h-screen place-items-center p-6">
      <form action={action} className="card w-full max-w-sm space-y-4">
        <div>
          <h1 className="text-2xl font-extrabold text-pine">{site.name}</h1>
          <p className="text-sm text-slate2">{site.tagline}</p>
        </div>

        <div className="rounded-lg bg-sand/60 p-3 text-xs text-slate-700">
          <p className="font-semibold text-pine">Admin Access (Demo Mode)</p>
          <p className="mt-0.5 text-slate2">Email: <code className="font-bold">admin@unmapped.pk</code> (or <code className="font-bold">admin</code>)</p>
          <p className="mt-0.5 text-slate2">Password: <code className="font-bold text-amber-700">1234</code></p>
        </div>

        <div>
          <label className="label" htmlFor="email">Email / Username</label>
          <input
            className="input"
            id="email"
            name="email"
            type="text"
            defaultValue="admin@unmapped.pk"
            placeholder="admin or admin@unmapped.pk"
            required
            autoComplete="username"
          />
        </div>
        <div>
          <label className="label" htmlFor="password">Password</label>
          <input
            className="input"
            id="password"
            name="password"
            type="password"
            defaultValue="1234"
            placeholder="1234"
            required
            autoComplete="current-password"
          />
        </div>
        {state.error && <p className="text-sm font-semibold text-danger">{state.error}</p>}
        <button className="btn-primary w-full" disabled={pending}>{pending ? "Signing in…" : "Sign in (Pass: 1234)"}</button>
      </form>
    </main>
  );
}
