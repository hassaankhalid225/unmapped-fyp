// slide-15.js - Section Divider: Admin Portal & Spatial Verification
const { COLOR_WHITE, COLOR_CARD_DARK, addBadge, addPageBadge } = require("./helpers");

const slideConfig = {
  type: "section",
  index: 15,
  title: "Admin Portal & Spatial Moderation"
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

  addBadge(slide, pres, 0.8, 0.8, 1.8, 0.28, "SECTION 03 · GOVERNANCE", theme.secondary, theme.accent, 0.14);

  slide.addText("Admin Portal & Spatial Moderation", {
    x: 0.8, y: 1.25, w: 8.4, h: 0.7,
    fontSize: 34, fontFace: "Arial",
    color: COLOR_WHITE, bold: true, margin: 0
  });

  slide.addText("Next.js 15 administrative console for candidate verification, hazard dispatch, and safety governance.", {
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

  slide.addText("Ehtisham Haider", {
    x: 1.0, y: 3.0, w: 3.4, h: 0.35,
    fontSize: 16, fontFace: "Arial",
    color: COLOR_WHITE, bold: true, margin: 0
  });

  slide.addText("Admin Panel & Spatial Verification Lead\nOwns: Next.js 15 Web Console, Verification Queue, Satellite Cross-Validation, and Audit Trail.", {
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

  slide.addText("MODERATION DELIVERABLES IN THIS SECTION", {
    x: 5.0, y: 2.75, w: 4.0, h: 0.22,
    fontSize: 8.5, fontFace: "Arial",
    color: theme.accent, bold: true, margin: 0
  });

  const deliverables = [
    "Next.js 15 App Router console live at unmapped-admin.92-5-11-155.sslip.io.",
    "Human-in-the-loop Verification Queue sorted by M3 credibility score.",
    "Spatial satellite overlay: enforces 200m verification before approval.",
    "Mandatory 5-point checklist assigning safety tiers (A/B/C) & season months.",
    "Live hazard publisher with 300m spatial auto-eviction on road closures."
  ];

  deliverables.forEach((d, i) => {
    slide.addText(`• ${d}`, {
      x: 5.0, y: 3.05 + (i * 0.3), w: 4.0, h: 0.28,
      fontSize: 8.8, fontFace: "Arial",
      color: "EAF2ED", margin: 0
    });
  });

  addPageBadge(slide, pres, 15, theme, true);
  return slide;
}

module.exports = { createSlide, slideConfig };

