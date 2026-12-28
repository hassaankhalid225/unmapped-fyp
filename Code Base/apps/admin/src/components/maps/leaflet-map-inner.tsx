"use client";

import * as React from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { Layers, Maximize2 } from "lucide-react";

export type MapMarkerKind = "spot" | "candidate" | "hazard" | "service" | "journey";

export interface MapMarkerItem {
  id: string;
  lat: number;
  lng: number;
  title: string;
  subtitle?: string;
  kind: MapMarkerKind;
  badgeText?: string;
  radiusMeters?: number;
}

export interface MapRouteLine {
  id: string;
  name: string;
  waypoints: [number, number][];
  status: "Open" | "Restricted" | "Hazard Impacted";
}

export interface InteractiveMapProps {
  markers: MapMarkerItem[];
  routes?: MapRouteLine[];
  center?: [number, number];
  zoom?: number;
  heightClassName?: string;
  showLegend?: boolean;
  defaultTileMode?: "street" | "satellite";
  onMarkerClick?: (marker: MapMarkerItem) => void;
}

const MARKER_STYLES: Record<
  MapMarkerKind,
  { color: string; border: string; label: string }
> = {
  spot: { color: "#059669", border: "#ecfdf5", label: "Verified Tourist Spot" },
  candidate: { color: "#d97706", border: "#fffbeb", label: "Pending AI Candidate" },
  hazard: { color: "#dc2626", border: "#fef2f2", label: "Active Safety Hazard" },
  service: { color: "#2563eb", border: "#eff6ff", label: "Restaurant / Service" },
  journey: { color: "#7c3aed", border: "#f5f3ff", label: "Authorized Journey Ping" },
};

function createPinIcon(kind: MapMarkerKind): L.DivIcon {
  const style = MARKER_STYLES[kind];
  const pulse =
    kind === "hazard"
      ? `<span style="position:absolute;inset:-4px;border-radius:9999px;background:${style.color};opacity:0.3;"></span>`
      : "";
  return L.divIcon({
    className: "unmapped-custom-pin",
    html: `<div style="position:relative;width:16px;height:16px;display:flex;align-items:center;justify-content:center;">
      ${pulse}
      <span style="position:relative;width:14px;height:14px;border-radius:9999px;background:${style.color};border:2.5px solid ${style.border};box-shadow:0 2px 6px rgba(15,23,42,0.45);"></span>
    </div>`,
    iconSize: [16, 16],
    iconAnchor: [8, 8],
    popupAnchor: [0, -8],
  });
}

export default function LeafletMapInner({
  markers,
  routes = [],
  center = [35.15, 73.65],
  zoom = 7,
  heightClassName = "h-[380px]",
  showLegend = true,
  defaultTileMode = "street",
  onMarkerClick,
}: InteractiveMapProps) {
  const containerRef = React.useRef<HTMLDivElement | null>(null);
  const mapRef = React.useRef<L.Map | null>(null);
  const layerGroupRef = React.useRef<L.LayerGroup | null>(null);
  const tileLayerRef = React.useRef<L.TileLayer | null>(null);
  const [tileMode, setTileMode] = React.useState<"street" | "satellite">(defaultTileMode);

  // Initialize map once
  React.useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = L.map(containerRef.current, {
      center,
      zoom,
      zoomControl: true,
      scrollWheelZoom: true,
    });

    const layerGroup = L.layerGroup().addTo(map);
    mapRef.current = map;
    layerGroupRef.current = layerGroup;

    return () => {
      map.remove();
      mapRef.current = null;
      layerGroupRef.current = null;
      tileLayerRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Switch tile layers cleanly
  React.useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    if (tileLayerRef.current) {
      map.removeLayer(tileLayerRef.current);
    }

    const tileUrl =
      tileMode === "satellite"
        ? "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
        : "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png";

    const attribution =
      tileMode === "satellite"
        ? "Tiles &copy; Esri &mdash; Satellite Imagery"
        : "&copy; OpenStreetMap contributors";

    tileLayerRef.current = L.tileLayer(tileUrl, {
      attribution,
      maxZoom: 18,
    }).addTo(map);
  }, [tileMode]);

  // Update markers & routes
  React.useEffect(() => {
    const map = mapRef.current;
    const group = layerGroupRef.current;
    if (!map || !group) return;

    group.clearLayers();

    const validMarkers = markers.filter(
      (m) => Number.isFinite(m.lat) && Number.isFinite(m.lng) && (m.lat !== 0 || m.lng !== 0)
    );

    routes.forEach((route) => {
      if (route.waypoints.length < 2) return;
      const color =
        route.status === "Hazard Impacted"
          ? "#dc2626"
          : route.status === "Restricted"
            ? "#d97706"
            : "#2563eb";
      const line = L.polyline(route.waypoints, {
        color,
        weight: 4,
        opacity: 0.8,
        dashArray: route.status === "Open" ? undefined : "6 6",
      });
      line.bindPopup(
        `<div style="font-size:12px;"><strong>${route.name}</strong><br/>Status: ${route.status}</div>`
      );
      line.addTo(group);
    });

    validMarkers.forEach((item) => {
      const marker = L.marker([item.lat, item.lng], {
        icon: createPinIcon(item.kind),
      });

      const popupHtml = `
        <div style="min-width:170px;font-family:inherit;">
          <div style="font-weight:600;font-size:12px;color:#0f172a;margin-bottom:2px;">${item.title}</div>
          ${item.subtitle ? `<div style="font-size:11px;color:#475569;margin-bottom:4px;">${item.subtitle}</div>` : ""}
          <div style="font-family:monospace;font-size:10px;color:#64748b;">
            ${item.lat.toFixed(4)}° N, ${item.lng.toFixed(4)}° E
          </div>
          ${item.badgeText ? `<div style="margin-top:4px;display:inline-block;padding:1px 6px;border-radius:4px;background:#f1f5f9;font-size:10px;font-weight:600;color:#0f172a;">${item.badgeText}</div>` : ""}
        </div>
      `;
      marker.bindPopup(popupHtml);
      if (onMarkerClick) {
        marker.on("click", () => onMarkerClick(item));
      }
      marker.addTo(group);

      if (item.radiusMeters && item.radiusMeters > 0) {
        L.circle([item.lat, item.lng], {
          radius: item.radiusMeters,
          color: item.kind === "hazard" ? "#dc2626" : "#2563eb",
          fillColor: item.kind === "hazard" ? "#ef4444" : "#3b82f6",
          fillOpacity: 0.14,
          weight: 1.5,
        }).addTo(group);
      }
    });
  }, [markers, routes, onMarkerClick]);

  const handleFitBounds = () => {
    const map = mapRef.current;
    if (!map) return;
    const pts: [number, number][] = markers
      .filter((m) => m.lat !== 0 || m.lng !== 0)
      .map((m) => [m.lat, m.lng]);
    routes.forEach((r) => r.waypoints.forEach((w) => pts.push(w)));
    if (pts.length > 1) {
      map.fitBounds(L.latLngBounds(pts), { padding: [32, 32], maxZoom: 13 });
    } else if (pts.length === 1) {
      map.setView(pts[0], 13);
    }
  };

  return (
    <div className="relative overflow-hidden rounded-xl border border-border bg-card shadow-card">
      <div className={`w-full ${heightClassName}`} ref={containerRef} />

      {/* Top-right map controls */}
      <div className="absolute right-3 top-3 z-10 flex items-center gap-1.5">
        <button
          type="button"
          onClick={() =>
            setTileMode((m) => (m === "street" ? "satellite" : "street"))
          }
          className="inline-flex items-center gap-1.5 rounded-md border border-border bg-card/95 px-2.5 py-1.5 text-[11px] font-medium text-foreground shadow-sm backdrop-blur hover:bg-secondary"
        >
          <Layers className="h-3.5 w-3.5 text-accent" />
          {tileMode === "street" ? "Satellite View" : "Street / Topo"}
        </button>
        <button
          type="button"
          onClick={handleFitBounds}
          title="Fit all markers"
          className="inline-flex items-center justify-center rounded-md border border-border bg-card/95 p-1.5 text-foreground shadow-sm backdrop-blur hover:bg-secondary"
        >
          <Maximize2 className="h-3.5 w-3.5" />
        </button>
      </div>

      {showLegend && (
        <div className="flex flex-wrap items-center gap-x-4 gap-y-1.5 border-t border-border bg-card px-3.5 py-2 text-[11px] text-muted-foreground">
          {(Object.keys(MARKER_STYLES) as MapMarkerKind[]).map((kind) => {
            const hasKind = markers.some((m) => m.kind === kind);
            if (!hasKind && markers.length > 0) return null;
            return (
              <span key={kind} className="inline-flex items-center gap-1.5">
                <span
                  className="h-2.5 w-2.5 rounded-full border border-white shadow-sm"
                  style={{ backgroundColor: MARKER_STYLES[kind].color }}
                />
                {MARKER_STYLES[kind].label}
              </span>
            );
          })}
        </div>
      )}
    </div>
  );
}
