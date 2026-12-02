// slide-01.js - Cover Page
const { COLOR_WHITE, COLOR_MUTED, COLOR_CARD_DARK, addBadge } = require("./helpers");

const slideConfig = {
  type: "cover",
  index: 1,
  title: "Unmapped",
  subtitle: "Discover the Pakistan maps don't show."
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.primary };

  // Inner decorative container
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: 0.5, y: 0.5, w: 9.0, h: 4.625,
    fill: { color: COLOR_CARD_DARK },
    line: { color: theme.secondary, width: 1.5 },
    rectRadius: 0.18
  });

  // Top university badge
  addBadge(slide, pres, 0.8, 0.8, 4.8, 0.28,
           "UNIVERSITY OF SARGODHA · BS SOFTWARE ENGINEERING 2026–27",
           theme.secondary, COLOR_WHITE, 0.14);

  // Main Title
  slide.addText("Unmapped", {
    x: 0.8, y: 1.25, w: 8.4, h: 0.85,
    fontSize: 48, fontFace: "Arial",
    color: COLOR_WHITE, bold: true, margin: 0
  });

  // Tagline
  slide.addText('"Discover the Pakistan maps don\'t show."', {
    x: 0.8, y: 2.15, w: 8.4, h: 0.35,
    fontSize: 16, fontFace: "Arial",
    color: theme.accent, bold: true, margin: 0
  });

  // Subtitle
  slide.addText("Final Year Project Defense & Approval Presentation", {
    x: 0.8, y: 2.55, w: 8.4, h: 0.28,
    fontSize: 11, fontFace: "Arial",
    color: theme.light, margin: 0
  });

  // Team Cards (3 Columns)
  const team = [
    { name: "Hassaan Khalid", role: "Mobile & Backend Lead", sub: "Flutter App · FastAPI · Optimizer" },
    { name: "Ehtisham Haider", role: "Admin Panel Lead", sub: "Next.js 15 · Verification Queue" },
    { name: "Ali Akbar", role: "AI / ML Research Lead", sub: "M1–M5 Models · Kaggle MLOps" }
  ];

  team.forEach((m, idx) => {
    const x = 0.8 + (idx * 2.85);
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: x, y: 3.1, w: 2.65, h: 1.15,
      fill: { color: theme.primary },
      line: { color: theme.secondary, width: 1 },
      rectRadius: 0.12
    });

    slide.addText(m.name, {
      x: x + 0.15, y: 3.22, w: 2.35, h: 0.28,
      fontSize: 12, fontFace: "Arial",
      color: COLOR_WHITE, bold: true, margin: 0
    });

    slide.addText(m.role, {
      x: x + 0.15, y: 3.52, w: 2.35, h: 0.22,
      fontSize: 9, fontFace: "Arial",
      color: theme.accent, bold: true, margin: 0
    });

    slide.addText(m.sub, {
      x: x + 0.15, y: 3.76, w: 2.35, h: 0.35,
      fontSize: 7.8, fontFace: "Arial",
      color: theme.light, margin: 0
    });
  });

  // Supervisor Footnote
  slide.addText("Project Supervisor: Sir Summair raza | Department of Computer Science & Software Engineering", {
    x: 0.8, y: 4.5, w: 8.4, h: 0.25,
    fontSize: 8.5, fontFace: "Arial",
    color: COLOR_MUTED, margin: 0
  });

  return slide;
}

module.exports = { createSlide, slideConfig };

