"use server";

import { revalidatePath } from "next/cache";

import { api } from "@/lib/api/server";

export async function createHazard(form: FormData) {
  const lat = Number(form.get("lat"));
  const lng = Number(form.get("lng"));
  const validTo = form.get("valid_to") as string;
  await api("/admin/hazards", {
    method: "POST",
    body: JSON.stringify({
      type: form.get("type"),
      severity: form.get("severity"),
      title: form.get("title"),
      description: form.get("description") || null,
      geometry: { type: "Point", coordinates: [lng, lat] },
      valid_to: validTo ? new Date(validTo).toISOString() : null,
      source: "admin",
    }),
  });
  revalidatePath("/hazards");
}

export async function expireHazard(form: FormData) {
  await api(`/admin/hazards/${form.get("id")}/expire`, { method: "POST" });
  revalidatePath("/hazards");
}
