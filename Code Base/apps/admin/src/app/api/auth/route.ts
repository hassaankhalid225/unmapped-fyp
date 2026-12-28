import { NextResponse, type NextRequest } from "next/server";
import { site } from "@/config/site";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => ({}));
  const rawEmail = String(body.email || "admin@unmapped.pk").trim().toLowerCase();
  const email = rawEmail.includes("@") ? rawEmail : `${rawEmail}@unmapped.pk`;
  const password = String(body.password || "").trim();

  const cookieSecure =
    process.env.COOKIE_SECURE === "true" ||
    (process.env.NODE_ENV === "production" && process.env.COOKIE_SECURE !== "false");

  // 1. Always try real FastAPI backend authentication first
  try {
    const apiRes = await fetch(`${site.apiUrl}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
      cache: "no-store",
    });

    if (apiRes.ok) {
      const data = (await apiRes.json()) as { access_token: string };
      const payload = JSON.parse(
        Buffer.from(data.access_token.split(".")[1], "base64url").toString()
      ) as { role?: string };

      if (!["admin", "moderator"].includes(payload.role ?? "")) {
        return NextResponse.json(
          { error: "This account does not have admin/moderator access." },
          { status: 403 }
        );
      }

      const res = NextResponse.json({ ok: true, redirect: "/dashboard", mode: "live" });
      res.cookies.set(site.tokenCookie, data.access_token, {
        httpOnly: true,
        sameSite: "lax",
        secure: cookieSecure,
        maxAge: site.tokenMaxAgeSec,
        path: "/",
      });
      return res;
    }

    // If production mode (USE_DUMMY_DATA=false), return backend's real auth failure
    if (process.env.USE_DUMMY_DATA === "false") {
      if (apiRes.status === 429) {
        return NextResponse.json({ error: "Too many attempts. Please wait a minute." }, { status: 429 });
      }
      if (apiRes.status >= 500) {
        return NextResponse.json({ error: "The server has a problem. Please try again later." }, { status: 503 });
      }
      return NextResponse.json({ error: "Invalid email or password." }, { status: 401 });
    }
  } catch {
    if (process.env.USE_DUMMY_DATA === "false") {
      return NextResponse.json({ error: "Backend API is unreachable." }, { status: 503 });
    }
  }

  // 2. Local / demo fallback when USE_DUMMY_DATA !== "false"
  if (password !== "1234" && password !== "ChangeMe123") {
    return NextResponse.json({ error: "Invalid email or password." }, { status: 401 });
  }

  const dummyJwtPayload = {
    sub: "018d45f0-admin-dummy-id",
    email,
    role: "admin",
    exp: Math.floor(Date.now() / 1000) + 86400 * 30,
  };
  const header = Buffer.from(JSON.stringify({ alg: "HS256", typ: "JWT" })).toString("base64url");
  const payload = Buffer.from(JSON.stringify(dummyJwtPayload)).toString("base64url");
  const dummyToken = `${header}.${payload}.mockSignature1234`;

  const res = NextResponse.json({ ok: true, redirect: "/dashboard", mode: "demo" });
  res.cookies.set(site.tokenCookie, dummyToken, {
    httpOnly: true,
    sameSite: "lax",
    secure: false,
    maxAge: site.tokenMaxAgeSec,
    path: "/",
  });
  return res;
}
