"use server";

import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { site } from "@/config/site";

export async function logout() {
  (await cookies()).delete(site.tokenCookie);
  redirect("/login");
}
