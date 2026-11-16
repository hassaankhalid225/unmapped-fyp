"use client";

import { useState } from "react";
import { HAZARD_SEVERITIES, HAZARD_TYPES } from "@/config/site";
import { createHazard } from "./actions";

interface CorridorPreset {
  name: string;
  lat: number;
  lng: number;
  region: string;
}

const PRESET_CORRIDORS: CorridorPreset[] = [
  { name: "Murree Expressway (Toll Plaza)", lat: 33.7845, lng: 73.2842, region: "Murree" },
  { name: "Kuldana - Barian Road", lat: 33.9214, lng: 73.4125, region: "Murree" },
  { name: "Nathia Gali Pass", lat: 34.0722, lng: 73.3853, region: "Galiyat" },
  { name: "Ayubia Pipeline Track Road", lat: 34.0289, lng: 73.4011, region: "Galiyat" },
  { name: "Bahrain-Kalam River Highway", lat: 35.1834, lng: 72.5841, region: "Swat" },
  { name: "Malam Jabba Mountain Road", lat: 34.8012, lng: 72.5714, region: "Swat" },
  { name: "Karakoram Highway (Kohistan)", lat: 35.2912, lng: 73.2184, region: "KKH" },
];

export function HazardForm() {
  const [lat, setLat] = useState<string>("");
  const [lng, setLng] = useState<string>("");
  const [selectedPreset, setSelectedPreset] = useState<string>("");

  const handlePresetChange = (name: string) => {
    setSelectedPreset(name);
    const found = PRESET_CORRIDORS.find((c) => c.name === name);
    if (found) {
      setLat(found.lat.toFixed(5));
      setLng(found.lng.toFixed(5));
    }
  };

  return (
    <form action={createHazard} className="card h-fit space-y-3">
      <h2 className="font-bold text-lg">New Hazard Alert</h2>
      <p className="text-xs text-slate2">
        Publish road closure, landslide, or snow block warning on travelers routes.
      </p>

      <div>
        <label className="text-xs font-semibold text-slate2">Quick Preset Corridor</label>
        <select
          className="input mt-1"
          value={selectedPreset}
          onChange={(e) => handlePresetChange(e.target.value)}
        >
          <option value="">-- Select Mountain Corridor --</option>
          {PRESET_CORRIDORS.map((c) => (
            <option key={c.name} value={c.name}>
              {c.region}: {c.name}
            </option>
          ))}
        </select>
      </div>

      <input className="input" name="title" placeholder="Title (e.g. Snow closure at Toll Plaza)" required minLength={3} />
      
      <div className="grid grid-cols-2 gap-2">
        <div>
          <label className="text-xs font-semibold text-slate2">Type</label>
          <select className="input mt-1" name="type">
            {HAZARD_TYPES.map((t) => (
              <option key={t} value={t}>{t.replace("_", " ")}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="text-xs font-semibold text-slate2">Severity</label>
          <select className="input mt-1" name="severity" defaultValue="warning">
            {HAZARD_SEVERITIES.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-2">
        <div>
          <label className="text-xs font-semibold text-slate2">Latitude</label>
          <input
            className="input mt-1"
            name="lat"
            type="number"
            step="any"
            value={lat}
            onChange={(e) => setLat(e.target.value)}
            placeholder="33.7845"
            required
          />
        </div>
        <div>
          <label className="text-xs font-semibold text-slate2">Longitude</label>
          <input
            className="input mt-1"
            name="lng"
            type="number"
            step="any"
            value={lng}
            onChange={(e) => setLng(e.target.value)}
            placeholder="73.2842"
            required
          />
        </div>
      </div>

      <div>
        <label className="text-xs font-semibold text-slate2" htmlFor="valid_to">
          Valid Until (optional)
        </label>
        <input className="input mt-1" id="valid_to" name="valid_to" type="datetime-local" />
      </div>

      <div>
        <label className="text-xs font-semibold text-slate2">Description & Police / Met Source</label>
        <textarea
          className="input mt-1"
          name="description"
          placeholder="e.g. NHMP advisory: Heavy snowfall, tire chains mandatory for all vehicles."
          rows={3}
        />
      </div>

      <button className="btn-primary w-full">Publish Alert</button>
    </form>
  );
}

