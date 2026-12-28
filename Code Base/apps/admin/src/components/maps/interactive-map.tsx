"use client";

import dynamic from "next/dynamic";
import type { InteractiveMapProps } from "@/components/maps/leaflet-map-inner";

const LeafletMapInner = dynamic(
  () => import("@/components/maps/leaflet-map-inner"),
  {
    ssr: false,
    loading: () => (
      <div className="flex h-[380px] w-full items-center justify-center rounded-xl border border-border bg-muted/40 text-xs text-muted-foreground">
        Loading interactive Pakistan topographic map…
      </div>
    ),
  }
);

export function InteractiveMap(props: InteractiveMapProps) {
  return <LeafletMapInner {...props} />;
}

export type { MapMarkerItem, MapMarkerKind, MapRouteLine } from "@/components/maps/leaflet-map-inner";
