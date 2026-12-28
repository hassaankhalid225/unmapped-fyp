import { NextResponse, type NextRequest } from "next/server";
import { KEEP_COOKIE } from "@/lib/cookies";
import { callAsUser, clearSession, setSession } from "@/lib/server/backend";

/** Forwards /api/backend/<path> to the backend's /admin/<path>, so the token stays on the server. */
async function forward(req: NextRequest, ctx: { params: Promise<{ path: string[] }> }) {
  const { path } = await ctx.params;
  if (!path.every((p) => /^[\w-]+$/.test(p))) {
    return NextResponse.json({ detail: "Unknown address." }, { status: 404 });
  }
  const body = req.method === "GET" ? undefined : (await req.text()) || undefined;
  try {
    const { response, renewed, expired } = await callAsUser(req, `/admin/${path.join("/")}`, {
      method: req.method,
      body,
    });
    const res =
      response.status === 204
        ? new NextResponse(null, { status: 204 })
        : new NextResponse(await response.text(), {
            status: response.status,
            headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
          });
    if (renewed) setSession(res, renewed, req.cookies.has(KEEP_COOKIE));
    if (expired) clearSession(res);
    return res;
  } catch {
    return NextResponse.json({ detail: "The backend cannot be reached." }, { status: 503 });
  }
}

export { forward as GET, forward as POST, forward as PUT, forward as PATCH, forward as DELETE };
