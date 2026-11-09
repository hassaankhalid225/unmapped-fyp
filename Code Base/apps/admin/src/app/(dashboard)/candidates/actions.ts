"use server";

import { revalidatePath } from "next/cache";

import { api } from "@/lib/api/server";

export async function approveCandidate(form: FormData) {
  const id = form.get("id") as string;
  const months = String(form.get("best_months") ?? "")
    .split(",")
    .map((m) => parseInt(m.trim(), 10))
    .filter((m) => m >= 1 && m <= 12);
  await api(`/admin/candidates/${id}/approve`, {
    method: "POST",
    body: JSON.stringify({
      name: form.get("name") || undefined,
      category: form.get("category"),
      safety_tier: form.get("safety_tier"),
      access_difficulty: Number(form.get("access_difficulty") ?? 2),
      best_months: months,
      is_hidden: true,
    }),
  });
  revalidatePath("/candidates");
}

export async function rejectCandidate(form: FormData) {
  await api(`/admin/candidates/${form.get("id")}/reject`, {
    method: "POST",
    body: JSON.stringify({ reason: form.get("reason") || "Not a real or safe place" }),
  });
  revalidatePath("/candidates");
}
