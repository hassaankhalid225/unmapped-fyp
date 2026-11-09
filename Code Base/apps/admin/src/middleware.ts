import { NextResponse, type NextRequest } from "next/server";

import { site } from "@/config/site";

export function middleware(req: NextRequest) {
  const authed = Boolean(req.cookies.get(site.tokenCookie)?.value);
  const isLogin = req.nextUrl.pathname.startsWith("/login");
  if (!authed && !isLogin) return NextResponse.redirect(new URL("/login", req.url));
  if (authed && isLogin) return NextResponse.redirect(new URL("/dashboard", req.url));
  return NextResponse.next();
}

export const config = { matcher: ["/((?!_next|favicon.ico|api).*)"] };
