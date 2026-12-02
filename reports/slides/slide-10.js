// slide-10.js - End-to-End System Architecture
const { addHeader, addPageBadge, addCard, addBadge, COLOR_INK, COLOR_MUTED, COLOR_WHITE } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "timeline",
  index: 10,
  title: "End-to-End System Architecture"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "End-to-End System Architecture", "SYSTEM DESIGN",
            "Decoupled, modular architecture connecting mobile clients, administrative moderation, and ML.", false, theme);

  // 1. Client Tier (Left)
  addCard(slide, pres, 0.5, 1.45, 2.3, 3.0, COLOR_WHITE);
  addBadge(slide, pres, 0.65, 1.6, 2.0, 0.24, "CLIENT TIER", "EAF2ED", theme.primary);

  slide.addText("Flutter Mobile App\n(iOS & Android)", {
    x: 0.65, y: 1.95, w: 2.0, h: 0.45,
    fontSize: 10.5, fontFace: "Arial",
    color: theme.primary, bold: true, margin: 0
  });
  slide.addText("Riverpod 2 · Hive NoSQL Cache\nCached Vector Map Tiles", {
    x: 0.65, y: 2.45, w: 2.0, h: 0.4,
    fontSize: 8, fontFace: "Arial",
    color: COLOR_MUTED, margin: 0
  });

  slide.addShape(pres.shapes.LINE, { x: 0.65, y: 2.95, w: 2.0, h: 0, line: { color: "E5E7EB", width: 1 } });

  slide.addText("Next.js 15 Admin Portal\n(Moderation Queue)", {
    x: 0.65, y: 3.05, w: 2.0, h: 0.45,
    fontSize: 10.5, fontFace: "Arial",
    color: theme.primary, bold: true, margin: 0
  });
  slide.addText("React Server Components\nSatellite Overlay · Audit Log", {
    x: 0.65, y: 3.55, w: 2.0, h: 0.4,
    fontSize: 8, fontFace: "Arial",
    color: COLOR_MUTED, margin: 0
  });

  // Connecting arrow Left -> Center
  slide.addShape(pres.shapes.RIGHT_ARROW, {
    x: 2.85, y: 2.8, w: 0.35, h: 0.22,
    fill: { color: theme.light }, line: { width: 0 }
  });

  // 2. Application Core Tier (Center)
  addCard(slide, pres, 3.25, 1.45, 3.5, 3.0, "133527", theme.secondary);
  addBadge(slide, pres, 3.45, 1.6, 3.1, 0.24, "FASTAPI MODULAR MONOLITH", "1A3F30", theme.accent);

  const modules = [
    { name: "TOPTW Trip Optimizer Engine: ", text: "Multi-day mountain solver (0.05s runtime)." },
    { name: "ONNX Runtime ML Adapters: ", text: "Sub-50ms CPU inference for models M1–M5." },
    { name: "PostGIS Spatial Engine: ", text: "Radius bounding box & radar queries." },
    { name: "Hazard Broadcast & Eviction: ", text: "300m spatial incident auto-eviction." },
    { name: "Offline Sync Bundler: ", text: "Packages itineraries into offline bundles." }
  ];

  modules.forEach((mod, idx) => {
    slide.addText([
      { text: `• ${mod.name}`, options: { bold: true, color: theme.accent, fontSize: 8.5 } },
      { text: mod.text, options: { color: "EAF2ED", fontSize: 8.2 } }
    ], {
      x: 3.45, y: 1.95 + (idx * 0.48), w: 3.1, h: 0.44,
      fontFace: "Arial", margin: 0
    });
  });

  // Connecting arrow Center -> Right
  slide.addShape(pres.shapes.RIGHT_ARROW, {
    x: 6.8, y: 2.8, w: 0.35, h: 0.22,
    fill: { color: theme.light }, line: { width: 0 }
  });

  // 3. Storage & ML Pipeline (Right)
  addCard(slide, pres, 7.2, 1.45, 2.3, 3.0, COLOR_WHITE);
  addBadge(slide, pres, 7.35, 1.6, 2.0, 0.24, "SPATIAL & ML DATA", "EAF2ED", theme.primary);

  slide.addText("PostgreSQL 16 + PostGIS\nRedis 7 & OSRM Engine", {
    x: 7.35, y: 1.95, w: 2.0, h: 0.45,
    fontSize: 10, fontFace: "Arial",
    color: theme.primary, bold: true, margin: 0
  });
  slide.addText("Spatial tables, rate-limits, and mountain road network graph.", {
    x: 7.35, y: 2.45, w: 2.0, h: 0.4,
    fontSize: 8, fontFace: "Arial",
    color: COLOR_MUTED, margin: 0
  });

  slide.addShape(pres.shapes.LINE, { x: 7.35, y: 2.95, w: 2.0, h: 0, line: { color: "E5E7EB", width: 1 } });

  slide.addText("Asynchronous ML Pipeline", {
    x: 7.35, y: 3.05, w: 2.0, h: 0.3,
    fontSize: 10, fontFace: "Arial",
    color: theme.primary, bold: true, margin: 0
  });
  slide.addText("Social Ingestion → Normalizer → M1 NER → M2 Classifier → HDBSCAN → M3 Credibility Queue.", {
    x: 7.35, y: 3.4, w: 2.0, h: 0.55,
    fontSize: 7.8, fontFace: "Arial",
    color: COLOR_MUTED, margin: 0
  });

  // Bottom Deployment Banner
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: 0.5, y: 4.6, w: 9.0, h: 0.45,
    fill: { color: "EAF2ED" },
    rectRadius: 0.08
  });
  slide.addText("PRODUCTION INFRASTRUCTURE: Live VPS (92.5.11.155) · Docker Compose · Caddy HTTPS · Automated GitHub Actions CI/CD on every push", {
    x: 0.7, y: 4.68, w: 8.6, h: 0.3,
    fontSize: 8.2, fontFace: "Arial",
    color: theme.primary, bold: true, margin: 0
  });

  addPageBadge(slide, pres, 10, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

