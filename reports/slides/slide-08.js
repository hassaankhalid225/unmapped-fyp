// slide-08.js - "Not an API Wrapper, Not ChatGPT"
const { addHeader, addPageBadge, addCard, addBadge, COLOR_WHITE, COLOR_INK, COLOR_MUTED, COLOR_DANGER } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "comparison",
  index: 8,
  title: '"Not an API Wrapper, Not ChatGPT"'
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, '"Not an API Wrapper, Not ChatGPT"', "SYSTEM INTEGRITY",
            "Why generic LLMs fail on travel planning, and how Unmapped's engineering differs.", false, theme);

  // Left Card: LLMs Fail
  addCard(slide, pres, 0.5, 1.45, 4.35, 3.5, COLOR_WHITE);
  addBadge(slide, pres, 0.7, 1.65, 2.2, 0.26, "PROVEN LLM FAILURES", "FEE2E2", COLOR_DANGER);

  slide.addText("ICML 2024 Benchmark Proof", {
    x: 0.7, y: 2.05, w: 3.95, h: 0.35,
    fontSize: 13, fontFace: "Arial",
    color: theme.primary, bold: true, margin: 0
  });

  const fails = [
    { bold: "0.6% Hard Pass Rate: ", text: "TravelPlanner (ICML'24) showed GPT-4 agents fail 99.4% of real travel constraints." },
    { bold: "Geometric Hallucinations: ", text: "LLMs invent fictional roads and underestimate mountain driving by 300%." },
    { bold: "Spatial Black Hole: ", text: "LLMs cannot output valid GPS coordinates for unmapped informal spots." },
    { bold: "High Cloud Cost & Latency: ", text: "Commercial LLM APIs take 5-10s per prompt and cannot operate offline." }
  ];

  fails.forEach((f, i) => {
    slide.addText([
      { text: `✗ ${f.bold}`, options: { bold: true, color: COLOR_DANGER } },
      { text: f.text, options: { color: COLOR_INK } }
    ], {
      x: 0.7, y: 2.45 + (i * 0.58), w: 3.95, h: 0.52,
      fontSize: 8.8, fontFace: "Arial", margin: 0
    });
  });

  // Right Card: Unmapped Core
  addCard(slide, pres, 5.15, 1.45, 4.35, 3.5, theme.primary, theme.secondary);
  addBadge(slide, pres, 5.35, 1.65, 2.4, 0.26, "UNMAPPED ARCHITECTURE", "1A3F30", theme.accent);

  slide.addText("Mathematical Solver + Custom AI", {
    x: 5.35, y: 2.05, w: 3.95, h: 0.35,
    fontSize: 13, fontFace: "Arial",
    color: COLOR_WHITE, bold: true, margin: 0
  });

  const proof = [
    { bold: "0.05s TOPTW Optimizer: ", text: "Multi-day solver (Insertion -> 2-opt -> Swap) guarantees 100% constraint satisfaction." },
    { bold: "5 Self-Trained ML Models: ", text: "M1–M5 trained on Kaggle GPUs, exported to ONNX int8, served on backend CPU." },
    { bold: "LLMs Never Route or Pin: ", text: "LLMs are strictly restricted to offline weak pre-labeling; never decide itineraries." },
    { bold: "Independent Open GIS: ", text: "Self-hosted OSRM router + OpenStreetMap. Zero third-party API dependencies." }
  ];

  proof.forEach((p, i) => {
    slide.addText([
      { text: `✓ ${p.bold}`, options: { bold: true, color: theme.accent } },
      { text: p.text, options: { color: "EAF2ED" } }
    ], {
      x: 5.35, y: 2.45 + (i * 0.58), w: 3.95, h: 0.52,
      fontSize: 8.8, fontFace: "Arial", margin: 0
    });
  });

  addPageBadge(slide, pres, 8, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

