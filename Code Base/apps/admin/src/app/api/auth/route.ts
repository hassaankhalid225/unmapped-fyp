import { NextResponse, type NextRequest } from "next/server";
import { site } from "@/config/site";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => ({}));
  const email = body.email || "admin@unmapped.pk";
  const password = body.password || "1234";

  if (password !== "1234" && password !== "ChangeMe123") {
    return NextResponse.json({ error: "Invalid password" }, { status: 401 });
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

  const res = NextResponse.json({ ok: true, redirect: "/dashboard" });
  res.cookies.set(site.tokenCookie, dummyToken, {
    httpOnly: true,
    sameSite: "lax",
    secure: false,
    maxAge: site.tokenMaxAgeSec,
    path: "/",
  });
  return res;
}

