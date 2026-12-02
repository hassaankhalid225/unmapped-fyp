// slide-18.js - Section Divider: AI & Machine Learning
const { COLOR_WHITE, COLOR_CARD_DARK, addBadge, addPageBadge } = require("./helpers");

const slideConfig = {
  type: "section",
  index: 18,
  title: "Artificial Intelligence & Machine Learning"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.primary };

  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: 0.5, y: 0.5, w: 9.0, h: 4.625,
    fill: { color: COLOR_CARD_DARK },
    line: { color: theme.secondary, width: 1.5 },
    rectRadius: 0.18
  });

  addBadge(slide, pres, 0.8, 0.8, 1.8, 0.28, "SECTION 04 · AI RESEARCH", theme.secondary, theme.accent, 0.14);

  slide.addText("Artificial Intelligence & Machine Learning", {
    x: 0.8, y: 1.25, w: 8.4, h: 0.7,
    fontSize: 32, fontFace: "Arial",
    color: COLOR_WHITE, bold: true, margin: 0
  });

  slide.addText("5 self-trained ML models, code-mixed Roman-Urdu corpus, Kaggle MLOps, and publication experiments.", {
    x: 0.8, y: 2.0, w: 8.4, h: 0.35,
    fontSize: 12, fontFace: "Arial",
    color: theme.light, margin: 0
  });

  // Presenter Card
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: 0.8, y: 2.6, w: 3.8, h: 2.1,
    fill: { color: theme.primary },
    line: { color: theme.secondary, width: 1 },
    rectRadius: 0.12
  });

  slide.addText("SECTION PRESENTER", {
    x: 1.0, y: 2.75, w: 3.4, h: 0.22,
    fontSize: 8.5, fontFace: "Arial",
    color: theme.accent, bold: true, margin: 0
  });

  slide.addText("Ali Akbar", {
    x: 1.0, y: 3.0, w: 3.4, h: 0.35,
    fontSize: 16, fontFace: "Arial",
    color: COLOR_WHITE, bold: true, margin: 0
  });

  slide.addText("AI & Machine Learning Research Lead\nOwns: Models M1–M5, Roman-Urdu Dataset, Label Studio Environment, and Paper Experiments.", {
    x: 1.0, y: 3.4, w: 3.4, h: 0.9,
    fontSize: 9.5, fontFace: "Arial",
    color: "EAF2ED", margin: 0
  });

  // Deliverables Card
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: 4.8, y: 2.6, w: 4.4, h: 2.1,
    fill: { color: theme.primary },
    line: { color: theme.secondary, width: 1 },
    rectRadius: 0.12
  });

  slide.addText("AI & RESEARCH DELIVERABLES IN THIS SECTION", {
    x: 5.0, y: 2.75, w: 4.0, h: 0.22,
    fontSize: 8.5, fontFace: "Arial",
    color: theme.accent, bold: true, margin: 0
  });

  const deliverables = [
    "Full training stack built for 5 specialized models (M1, M2, M3, M4, M5).",
    "Ethical multi-source dataset target of 5,000 code-mixed posts.",
    "Label Studio annotation environment with Cohen's kappa (κ >= 0.70) gate.",
    "Author-grouped & region-held-out splits ensuring zero data leakage.",
    "Kaggle GPU training → Model Registry → ONNX int8 CPU production serving."
  ];

  deliverables.forEach((d, i) => {
    slide.addText(`• ${d}`, {
      x: 5.0, y: 3.05 + (i * 0.3), w: 4.0, h: 0.28,
      fontSize: 8.8, fontFace: "Arial",
      color: "EAF2ED", margin: 0
    });
  });

  addPageBadge(slide, pres, 18, theme, true);
  return slide;
}

module.exports = { createSlide, slideConfig };

