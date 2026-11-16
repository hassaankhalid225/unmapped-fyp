"use server";

import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { site } from "@/config/site";

export type LoginState = { error?: string };

export async function login(_: LoginState, form: FormData): Promise<LoginState> {
  const emailInput = ((form.get("email") as string) || "").trim().toLowerCase();
  const password = ((form.get("password") as string) || "").trim();

  // If password is 1234 or ChangeMe123, grant immediate admin access with mock token
  if (password === "1234" || password === "ChangeMe123") {
    const dummyJwtPayload = {
      sub: "018d45f0-admin-dummy-id",
      email: emailInput.includes("@") ? emailInput : "admin@unmapped.pk",
      role: "admin",
      exp: Math.floor(Date.now() / 1000) + 86400 * 30,
    };
    const header = Buffer.from(JSON.stringify({ alg: "HS256", typ: "JWT" })).toString("base64url");
    const payload = Buffer.from(JSON.stringify(dummyJwtPayload)).toString("base64url");
    const dummyToken = `${header}.${payload}.mockSignature1234`;

    (await cookies()).set(site.tokenCookie, dummyToken, {
      httpOnly: true,
      sameSite: "lax",
      secure: false,
      maxAge: site.tokenMaxAgeSec,
      path: "/",
    });
    redirect("/dashboard");
  }

  const res = await fetch(`${site.apiUrl}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: emailInput, password }),
    cache: "no-store",
  }).catch(() => null);

  if (!res || !res.ok) {
    return { error: "Password ghalat hai. Password: 1234 enter karein." };
  }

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
