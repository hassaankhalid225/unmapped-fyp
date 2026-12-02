// slide-21.js - Models M3, M4 & M5: Credibility, Mountain ETA & Duration
const { addHeader, addPageBadge, addCard, addBadge, COLOR_INK, COLOR_MUTED } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "grid",
  index: 21,
  title: "Models M3, M4 & M5: Credibility, Mountain ETA & Duration"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Models M3, M4 & M5: Credibility, Mountain ETA & Duration", "TABULAR & PHYSICS MODELS",
            "Monotone ranking, terrain travel-time physics, and empirical visit dwell durations.", false, theme);

  const models = [
    {
      code: "MODEL M3 / M3b",
      title: "Spot Credibility & Safety",
      sub: "Monotone LightGBM + SHAP",
      accent: theme.accent,
      points: [
        "Monotone Constraints: Additional independent authors can NEVER lower the credibility score.",
        "Isotonic Calibration: Outputs true calibrated probability [0.0–1.0] to rank moderator queue.",
        "Model M3b Safety Tier: Multiclass LightGBM predicting Tier A/B/C with near-zero false-safe error."
      ]
    },
    {
      code: "MODEL M4",
      title: "Mountain Travel-Time Correction",
      sub: "LightGBM on Real GPS Traces",
      accent: theme.primary,
      points: [
        "Problem: OSRM assumes flat highway speeds, underestimating hill drives by 30% to 60%.",
        "Technique: Predicts log ratio (actual / OSRM) clipped between 0.8x and 4.0x based on road slope.",
        "Target Metric: Reduces Mean Absolute Percentage Error (MAPE) by >= 30% vs raw OSRM."
      ]
    },
    {
      code: "MODEL M5",
      title: "Realistic Visit-Duration Model",
      sub: "LightGBM Dwell Prediction",
      accent: theme.light,
      points: [
        "Task: Eliminates static 60-min visits. Predicts real dwell times (10–360 mins) per spot.",
        "Features: Category, access difficulty, popularity, group size, pace, and season.",
        "Target Metric: Mean Absolute Error (MAE) <= 15 minutes, beating category-median baselines."
      ]
    }
  ];

  models.forEach((m, idx) => {
    const x = 0.5 + (idx * 3.05);
    const y = 1.45;
    const w = 2.9;
    const h = 3.5;

    addCard(slide, pres, x, y, w, h);

    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: x, y: y, w: w, h: 0.06,
      fill: { color: m.accent },
      rectRadius: 0.03
    });

    addBadge(slide, pres, x + 0.15, y + 0.18, 1.6, 0.22, m.code, "EAF2ED", theme.primary, 0.06);

    slide.addText(m.title, {
      x: x + 0.15, y: y + 0.48, w: w - 0.3, h: 0.42,
      fontSize: 11.5, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    slide.addText(m.sub, {
      x: x + 0.15, y: y + 0.9, w: w - 0.3, h: 0.24,
      fontSize: 8.2, fontFace: "Arial",
      color: m.accent, bold: true, margin: 0
    });

    m.points.forEach((pt, i) => {
      slide.addText(`• ${pt}`, {
        x: x + 0.15, y: y + 1.25 + (i * 0.68), w: w - 0.3, h: 0.62,
        fontSize: 8.5, fontFace: "Arial",
        color: COLOR_INK, margin: 0
      });
    });
  });

  addPageBadge(slide, pres, 21, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

