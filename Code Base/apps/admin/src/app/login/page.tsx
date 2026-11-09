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
        <div>
          <label className="label" htmlFor="email">Email</label>
          <input className="input" id="email" name="email" type="email" required autoComplete="email" />
        </div>
        <div>
          <label className="label" htmlFor="password">Password</label>
          <input className="input" id="password" name="password" type="password" required />
        </div>
        {state.error && <p className="text-sm text-danger">{state.error}</p>}
        <button className="btn-primary w-full" disabled={pending}>{pending ? "Signing in…" : "Sign in"}</button>
      </form>
    </main>
  );
}
