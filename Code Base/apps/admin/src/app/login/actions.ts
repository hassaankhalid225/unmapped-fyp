"use server";

import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { site } from "@/config/site";

export type LoginState = { error?: string };

export async function login(_: LoginState, form: FormData): Promise<LoginState> {
  const res = await fetch(`${site.apiUrl}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: form.get("email"), password: form.get("password") }),
    cache: "no-store",
  }).catch(() => null);
  if (!res) return { error: "Backend unreachable" };
  if (!res.ok) return { error: (await res.json().catch(() => ({}))).detail ?? "Login failed" };

  const { access_token } = (await res.json()) as { access_token: string };
  // Only moderators/admins may enter.
  const payload = JSON.parse(Buffer.from(access_token.split(".")[1], "base64url").toString());
  if (!["moderator", "admin"].includes(payload.role)) return { error: "This account is not a moderator." };

  (await cookies()).set(site.tokenCookie, access_token, {
    httpOnly: true,
    sameSite: "lax",
    secure: process.env.NODE_ENV === "production",
    maxAge: site.tokenMaxAgeSec,
    path: "/",
  });
  redirect("/dashboard");
}

export async function logout() {
  (await cookies()).delete(site.tokenCookie);
  redirect("/login");
}
