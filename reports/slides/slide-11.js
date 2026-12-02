// slide-11.js - Section Divider: Mobile App Experience
const { COLOR_WHITE, COLOR_CARD_DARK, addBadge, addPageBadge } = require("./helpers");

const slideConfig = {
  type: "section",
  index: 11,
  title: "Mobile App Experience"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.primary };

  // Inner card
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: 0.5, y: 0.5, w: 9.0, h: 4.625,
    fill: { color: COLOR_CARD_DARK },
    line: { color: theme.secondary, width: 1.5 },
    rectRadius: 0.18
  });

  addBadge(slide, pres, 0.8, 0.8, 1.8, 0.28, "SECTION 02 · CLIENT UX", theme.secondary, theme.accent, 0.14);

  slide.addText("Mobile App Experience", {
    x: 0.8, y: 1.25, w: 8.4, h: 0.7,
    fontSize: 36, fontFace: "Arial",
    color: COLOR_WHITE, bold: true, margin: 0
  });

  slide.addText("Flutter-powered, offline-first traveler interface engineered for rugged mountain valleys.", {
    x: 0.8, y: 2.0, w: 8.4, h: 0.35,
    fontSize: 12.5, fontFace: "Arial",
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

  slide.addText("Hassaan Khalid", {
    x: 1.0, y: 3.0, w: 3.4, h: 0.35,
    fontSize: 16, fontFace: "Arial",
    color: COLOR_WHITE, bold: true, margin: 0
  });

  slide.addText("Mobile & Backend Engineering Lead\nOwns: Flutter App, Riverpod State, Offline Hive Storage, and TOPTW Solver.", {
    x: 1.0, y: 3.4, w: 3.4, h: 0.9,
    fontSize: 9.5, fontFace: "Arial",
    color: "EAF2ED", margin: 0
  });

  // Key Deliverables Card
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: 4.8, y: 2.6, w: 4.4, h: 2.1,
    fill: { color: theme.primary },
    line: { color: theme.secondary, width: 1 },
    rectRadius: 0.12
  });

  slide.addText("CORE MODULES IN THIS WALKTHROUGH", {
    x: 5.0, y: 2.75, w: 4.0, h: 0.22,
    fontSize: 8.5, fontFace: "Arial",
    color: theme.accent, bold: true, margin: 0
  });

  const deliverables = [
    "11 dedicated functional screen groups built in Flutter 3.x.",
    "Interactive map with marigold pins for verified hidden spots.",
    "500-meter GPS proximity verification for traveler check-ins.",
    "Single-tap stability-preserving itinerary re-routing in 0.05s.",
    "Offline bundle vault: full vector map navigation in airplane mode."
  ];

  deliverables.forEach((d, i) => {
    slide.addText(`• ${d}`, {
      x: 5.0, y: 3.05 + (i * 0.3), w: 4.0, h: 0.28,
      fontSize: 8.8, fontFace: "Arial",
      color: "EAF2ED", margin: 0
    });
  });

  addPageBadge(slide, pres, 11, theme, true);
  return slide;
}

module.exports = { createSlide, slideConfig };

