// slide-06.js - The Unmapped Solution: 4 Core Pillars
const { addHeader, addPageBadge, addCard, addBadge, COLOR_INK, COLOR_MUTED } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "grid",
  index: 6,
  title: "The Unmapped Solution: 4 Core Pillars"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "The Unmapped Solution: 4 Core Pillars", "SOLUTION ARCHITECTURE",
            "A closed-loop ecosystem connecting automated discovery, constraint optimization, and safety.", false, theme);

  const pillars = [
    {
      num: "P1",
      name: "DISCOVER",
      sub: "Code-Mixed Social Mining",
      accent: theme.accent,
      points: [
        "M1 NER parses noisy Urdu/Roman-Urdu text.",
        "Resolver geolocates unnamed spots via hints.",
        "HDBSCAN clusters multi-platform mentions.",
        "M3 Credibility model ranks moderator queue."
      ]
    },
    {
      num: "P2",
      name: "PLAN",
      sub: "Mountain-Aware Optimizer",
      accent: theme.primary,
      points: [
        "Pure Python TOPTW solver executes in 0.05s.",
        "Learned M4 model corrects OSRM speed bias.",
        "M5 model predicts realistic dwell durations.",
        "Strictly respects sunset daylight and vehicle type."
      ]
    },
    {
      num: "P3",
      name: "RE-ROUTE",
      sub: "Stability-Preserving Replanning",
      accent: theme.light,
      points: [
        "Single-tap schedule swap in 50 milliseconds.",
        "Preserves locked spots; replaces unwanted stops.",
        "Eliminates circuitous detours & backtracking.",
        "Instant version rollback restores earlier drafts."
      ]
    },
    {
      num: "P4",
      name: "STAY SAFE",
      sub: "Defense-in-Depth Architecture",
      accent: "DC2626",
      points: [
        "Verified-only display: unverified spots hidden.",
        "Safety tiers (A/B/C) mandate 4x4 or guides.",
        "300m spatial auto-eviction on road hazards.",
        "Offline vault operates in airplane mode."
      ]
    }
  ];

  pillars.forEach((p, idx) => {
    const x = 0.5 + (idx * 2.3);
    const y = 1.45;
    const w = 2.15;
    const h = 3.5;

    addCard(slide, pres, x, y, w, h);

    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: x, y: y, w: w, h: 0.06,
      fill: { color: p.accent },
      rectRadius: 0.03
    });

    addBadge(slide, pres, x + 0.15, y + 0.18, 0.5, 0.24, p.num, "EAF2ED", theme.primary, 0.06);

    slide.addText(p.name, {
      x: x + 0.15, y: y + 0.5, w: w - 0.3, h: 0.3,
      fontSize: 13, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    slide.addText(p.sub, {
      x: x + 0.15, y: y + 0.8, w: w - 0.3, h: 0.28,
      fontSize: 8.5, fontFace: "Arial",
      color: p.accent, bold: true, margin: 0
    });

    p.points.forEach((pt, i) => {
      slide.addText(`• ${pt}`, {
        x: x + 0.15, y: y + 1.2 + (i * 0.52), w: w - 0.3, h: 0.48,
        fontSize: 8.5, fontFace: "Arial",
        color: COLOR_INK, margin: 0
      });
    });
  });

  addPageBadge(slide, pres, 6, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

