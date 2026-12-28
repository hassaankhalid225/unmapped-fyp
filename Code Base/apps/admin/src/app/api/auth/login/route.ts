import { NextResponse, type NextRequest } from "next/server";
import { callBackend, setSession, type TokenPair } from "@/lib/server/backend";
import { loginSchema } from "@/schemas";

const STAFF_ROLES = ["admin", "moderator"];

function roleOf(token: string): string | undefined {
  // Only to give travellers a clear message; the backend verifies the token on every request.
  try {
    return JSON.parse(Buffer.from(token.split(".")[1], "base64url").toString()).role;
  } catch {
    return undefined;
  }
}

export async function POST(req: NextRequest) {
  const parsed = loginSchema.safeParse(await req.json().catch(() => null));
  if (!parsed.success) {
    return NextResponse.json({ error: "Please check your email and password." }, { status: 400 });
  }
  const { email, password, rememberMe } = parsed.data;
  let r: Response;
  try {
    r = await callBackend("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) });
  } catch {
    return NextResponse.json({ error: "The backend cannot be reached. Please try again." }, { status: 503 });
  }
  if (r.status === 429) {
    return NextResponse.json({ error: "Too many attempts. Please wait a minute." }, { status: 429 });
  }
  if (r.status >= 500) {
    return NextResponse.json({ error: "The server has a problem. Please try again later." }, { status: 503 });
  }
  if (!r.ok) return NextResponse.json({ error: "Invalid email or password." }, { status: 401 });

  const tokens = (await r.json()) as TokenPair;
  if (!STAFF_ROLES.includes(roleOf(tokens.access_token) ?? "")) {
    await callBackend("/auth/logout", {
      method: "POST",
      body: JSON.stringify({ refresh_token: tokens.refresh_token }),
    }).catch(() => undefined);
    return NextResponse.json({ error: "This account does not have admin access." }, { status: 403 });
  }
  const res = NextResponse.json({ ok: true });
  setSession(res, tokens, Boolean(rememberMe));
  return res;
}
