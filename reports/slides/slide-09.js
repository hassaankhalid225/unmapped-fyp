// slide-09.js - Team Ownership & Production Tech Stack
const { addHeader, addPageBadge, addCard, addBadge, COLOR_INK, COLOR_MUTED, COLOR_WHITE, COLOR_SUCCESS } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "grid",
  index: 9,
  title: "Team Ownership & Production Tech Stack"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Team Ownership & Production Tech Stack", "ENGINEERING GOVERNANCE",
            "Clear technical separation of concerns backed by modern, type-safe open-source technologies.", false, theme);

  const members = [
    {
      name: "Hassaan Khalid",
      role: "Mobile & Backend Lead",
      status: "LIVE IN PRODUCTION",
      stack: "Flutter · FastAPI · PostgreSQL · PostGIS · Redis · Docker · CI/CD",
      tasks: [
        "Full Flutter app with offline Hive caching.",
        "FastAPI modular monolith (75 tests passing).",
        "Pure Python multi-day TOPTW trip optimizer.",
        "Production VPS deployment behind Caddy HTTPS."
      ]
    },
    {
      name: "Ehtisham Haider",
      role: "Admin Panel Lead",
      status: "LIVE IN PRODUCTION",
      stack: "Next.js 15 · TypeScript · Tailwind CSS · Leaflet · Server Actions",
      tasks: [
        "Responsive Next.js 15 administrative console.",
        "Verification Queue for ML candidate review.",
        "Spatial satellite cross-validation within 200m.",
        "Live hazard publisher & immutable audit logs."
      ]
    },
    {
      name: "Ali Akbar",
      role: "AI / ML Research Lead",
      status: "PIPELINE TESTED",
      stack: "PyTorch · XLM-RoBERTa · LightGBM · ONNX Runtime · Kaggle T4",
      tasks: [
        "Code-mixed Roman-Urdu ingestion & normalization.",
        "Training pipeline for models M1 (NER) & M2 (Classifier).",
        "Monotone LightGBM models M3, M4, and M5.",
        "Label Studio active learning & paper experiments."
      ]
    }
  ];

  members.forEach((m, idx) => {
    const x = 0.5 + (idx * 3.05);
    const y = 1.45;
    const w = 2.9;
    const h = 3.5;

    addCard(slide, pres, x, y, w, h);

    addBadge(slide, pres, x + 0.15, y + 0.18, 1.8, 0.24, m.status, "DCFCE7", COLOR_SUCCESS, 0.06);

    slide.addText(m.name, {
      x: x + 0.15, y: y + 0.48, w: w - 0.3, h: 0.32,
      fontSize: 12.5, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    slide.addText(m.role, {
      x: x + 0.15, y: y + 0.78, w: w - 0.3, h: 0.22,
      fontSize: 9, fontFace: "Arial",
      color: theme.accent, bold: true, margin: 0
    });

    slide.addText(`Stack: ${m.stack}`, {
      x: x + 0.15, y: y + 1.02, w: w - 0.3, h: 0.32,
      fontSize: 7.8, fontFace: "Arial",
      color: COLOR_MUTED, margin: 0
    });

    m.tasks.forEach((t, i) => {
      slide.addText(`• ${t}`, {
        x: x + 0.15, y: y + 1.4 + (i * 0.48), w: w - 0.3, h: 0.44,
        fontSize: 8.5, fontFace: "Arial",
        color: COLOR_INK, margin: 0
      });
    });
  });

  addPageBadge(slide, pres, 9, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

