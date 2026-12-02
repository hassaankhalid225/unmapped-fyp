// slide-19.js - End-to-End ML Pipeline Architecture
const { addHeader, addPageBadge, addCard, addBadge, COLOR_INK, COLOR_MUTED, COLOR_WHITE } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "timeline",
  index: 19,
  title: "End-to-End ML Pipeline Architecture"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "End-to-End ML Pipeline Architecture", "AI PIPELINE",
            "Staged asynchronous pipeline transforming raw code-mixed text into verified spatial spots.", false, theme);

  const stages = [
    { num: "01", name: "Social Ingestion", sub: "YouTube · TikTok · IG", desc: "Collects public travel vlogs & captions. Hashes author IDs.", accent: theme.primary },
    { num: "02", name: "Text Normalization", sub: "Spelling & Promo Filter", desc: "Cleans Roman-Urdu variants and removes promotional ads.", accent: theme.secondary },
    { num: "03", name: "Model M1: Spot NER", sub: "XLM-RoBERTa + CRF", desc: "Extracts PLACE, ANCHOR towns, and ROUTE_HINT clues.", accent: theme.accent },
    { num: "04", name: "Model M2: Classifier", sub: "Multi-Task Neural Net", desc: "Predicts hidden vs known spot and tourist-worthiness.", accent: theme.accent },
    { num: "05", name: "Spatial Resolver", sub: "Anchor + Hints + Geotag", desc: "Resolves coordinates with explicit uncertainty radius.", accent: theme.light },
    { num: "06", name: "Model M3 & Verification", sub: "Monotone LightGBM", desc: "Credibility scoring ranks queue for human approval.", accent: "16A34A" }
  ];

  stages.forEach((st, idx) => {
    const x = 0.5 + (idx * 1.52);
    const y = 1.45;
    const w = 1.42;
    const h = 2.8;

    addCard(slide, pres, x, y, w, h);

    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: x, y: y, w: w, h: 0.05,
      fill: { color: st.accent },
      rectRadius: 0.02
    });

    addBadge(slide, pres, x + 0.1, y + 0.12, 0.45, 0.22, st.num, "EAF2ED", theme.primary, 0.06);

    slide.addText(st.name, {
      x: x + 0.1, y: y + 0.38, w: w - 0.2, h: 0.35,
      fontSize: 10, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    slide.addText(st.sub, {
      x: x + 0.1, y: y + 0.72, w: w - 0.2, h: 0.25,
      fontSize: 7.5, fontFace: "Arial",
      color: st.accent, bold: true, margin: 0
    });

    slide.addText(st.desc, {
      x: x + 0.1, y: y + 1.0, w: w - 0.2, h: 1.65,
      fontSize: 7.8, fontFace: "Arial",
      color: COLOR_INK, margin: 0
    });
  });

  // Bottom Downstream Integration Box
  addCard(slide, pres, 0.5, 4.45, 9.0, 0.65, "133527", theme.secondary, 0.1, false);
  slide.addText("DOWNSTREAM EXECUTION: Verified Spots → TOPTW Optimizer (incorporating Model M4 mountain travel time and Model M5 dwell duration) → Feasible Day-by-Day Itineraries.", {
    x: 0.7, y: 4.55, w: 8.6, h: 0.45,
    fontSize: 8.8, fontFace: "Arial",
    color: theme.accent, bold: true, margin: 0
  });

  addPageBadge(slide, pres, 19, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

