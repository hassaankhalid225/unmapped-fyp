// slide-04.js - 4 Critical Mountain Tourism Pain Points
const { addHeader, addPageBadge, addCard, addBadge, COLOR_INK, COLOR_MUTED, COLOR_DANGER } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "grid",
  index: 4,
  title: "4 Critical Mountain Tourism Pain Points"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "4 Critical Mountain Tourism Pain Points", "MARKET NEED",
            "Severe informational and physical hazards faced by travelers in Pakistan's northern valleys.", false, theme);

  const pains = [
    {
      num: "01",
      title: "Hidden Local Knowledge",
      accent: theme.accent,
      tag: "DISCOVERY GAP",
      desc: "70%+ of northern natural spots are missing from Google Maps. Authentic knowledge is trapped in code-mixed Urdu social posts that tourists cannot search."
    },
    {
      num: "02",
      title: "Unrealistic Mountain ETAs",
      accent: theme.primary,
      tag: "ROUTING BIAS",
      desc: "Google Maps & OSRM assume flat highway speeds. A 20 km mountain segment estimated at 30 mins often takes 2.5 hours on gravel tracks and hairpins."
    },
    {
      num: "03",
      title: "Fatal Hazard & Safety Gaps",
      accent: COLOR_DANGER,
      tag: "SAFETY CRITICAL",
      desc: "Murree disaster (Jan 2022: 22-23 deaths): weather alerts were not publicly accessible. Hazard advisories remain scattered across NDMA and NHMP."
    },
    {
      num: "04",
      title: "Severe Cellular Blackouts",
      accent: theme.light,
      tag: "OFFLINE BARRIER",
      desc: "Deep mountain valleys in Swat and Galiyat lose 100% of cellular signal. Ordinary online travel apps crash or freeze, stranding tourists in dead zones."
    }
  ];

  pains.forEach((p, idx) => {
    const x = 0.5 + (idx * 2.3);
    const y = 1.45;
    const w = 2.15;
    const h = 3.5;

    addCard(slide, pres, x, y, w, h);

    // Accent line at top
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: x, y: y, w: w, h: 0.06,
      fill: { color: p.accent },
      rectRadius: 0.03
    });

    addBadge(slide, pres, x + 0.15, y + 0.18, 0.5, 0.24, p.num, "EAF2ED", theme.primary, 0.06);
    addBadge(slide, pres, x + 0.72, y + 0.18, w - 0.87, 0.24, p.tag, "F1F5F9", COLOR_MUTED, 0.06);

    slide.addText(p.title, {
      x: x + 0.15, y: y + 0.55, w: w - 0.3, h: 0.45,
      fontSize: 11.5, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    slide.addText(p.desc, {
      x: x + 0.15, y: y + 1.1, w: w - 0.3, h: 2.1,
      fontSize: 9, fontFace: "Arial",
      color: COLOR_INK, margin: 0
    });
  });

  addPageBadge(slide, pres, 4, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

