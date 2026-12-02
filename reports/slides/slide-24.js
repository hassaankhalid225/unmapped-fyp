// slide-24.js - Project Timeline & Milestone Roadmap
const { addHeader, addPageBadge, addCard, addBadge, COLOR_INK, COLOR_MUTED, COLOR_SUCCESS } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "timeline",
  index: 24,
  title: "Project Timeline & Research Roadmap"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Project Timeline & Research Roadmap", "PROJECT TIMELINE",
            "A realistic milestone execution schedule from current deployment to paper submission and final defense.", false, theme);

  const milestones = [
    {
      date: "NOV 2026",
      status: "COMPLETED ✓",
      accent: COLOR_SUCCESS,
      title: "Core System Live",
      points: [
        "FastAPI & PostGIS live.",
        "Next.js admin deployed.",
        "Flutter app on devices.",
        "TOPTW optimizer tested."
      ]
    },
    {
      date: "JAN 2027",
      status: "UPCOMING",
      accent: theme.accent,
      title: "Dataset v0 & Baselines",
      points: [
        "Pilot 500 posts labeled.",
        "Cohen's κ >= 0.70 verified.",
        "Gold test set frozen.",
        "TF-IDF/mBERT baselines."
      ]
    },
    {
      date: "APR 2027",
      status: "PLANNED",
      accent: theme.primary,
      title: "M1–M5 Training",
      points: [
        "5,000 corpus complete.",
        "XLM-R+CRF (M1) trained.",
        "M3, M4, M5 evaluated.",
        "ONNX int8 models live."
      ]
    },
    {
      date: "MAY 2027",
      status: "PLANNED",
      accent: theme.light,
      title: "Field Ground-Truth",
      points: [
        "Field trip to Swat & Murree.",
        "GPS validation for M4.",
        "Local guide interviews.",
        "SUS usability survey (n=30)."
      ]
    },
    {
      date: "JUN 2027",
      status: "PLANNED",
      accent: "1A3F30",
      title: "Paper & Defense",
      points: [
        "Submit Paper 1 to ACL/IEEE.",
        "Final FYP defense demo.",
        "Open-source release.",
        "Production handoff."
      ]
    }
  ];

  milestones.forEach((m, idx) => {
    const x = 0.5 + (idx * 1.84);
    const y = 1.45;
    const w = 1.72;
    const h = 3.5;

    addCard(slide, pres, x, y, w, h);

    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: x, y: y, w: w, h: 0.06,
      fill: { color: m.accent },
      rectRadius: 0.03
    });

    addBadge(slide, pres, x + 0.1, y + 0.15, w - 0.2, 0.22, m.status, "EAF2ED", m.accent, 0.06);

    slide.addText(m.date, {
      x: x + 0.1, y: y + 0.45, w: w - 0.2, h: 0.28,
      fontSize: 11, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    slide.addText(m.title, {
      x: x + 0.1, y: y + 0.75, w: w - 0.2, h: 0.35,
      fontSize: 8.5, fontFace: "Arial",
      color: m.accent, bold: true, margin: 0
    });

    m.points.forEach((pt, i) => {
      slide.addText(`• ${pt}`, {
        x: x + 0.1, y: y + 1.15 + (i * 0.52), w: w - 0.2, h: 0.48,
        fontSize: 7.8, fontFace: "Arial",
        color: COLOR_INK, margin: 0
      });
    });
  });

  addPageBadge(slide, pres, 24, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

