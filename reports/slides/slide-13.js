// slide-13.js - Mobile Experience: Mountain Itinerary Optimizer & 1-Tap Re-Route
const { addHeader, addPageBadge, addCard, addBadge, addPhoneMockup, COLOR_INK, COLOR_MUTED } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "mixed",
  index: 13,
  title: "Mobile: Mountain Itinerary Optimizer & 1-Tap Re-Route"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Mobile: Mountain Itinerary Optimizer & 1-Tap Re-Route", "MOBILE WALKTHROUGH 02",
            "Day-by-day scheduling with realistic mountain drive times and stability-preserving replanning.", false, theme);

  // Phone Mockup (Left)
  addPhoneMockup(slide, pres, 0.8, 1.45, 1.85, 3.65, "Hero Itinerary UI", "Timeline Itinerary View", theme);

  // Right Features (3 Cards)
  const features = [
    {
      title: "Hero Day-by-Day Timeline Cards",
      badge: "OPTIMIZED SCHEDULE",
      desc: "Stop cards display precise arrival, visit dwell time, and departure times. Enforces daylight limits: itineraries guarantee tourists return to base town before sunset."
    },
    {
      title: "Learned Mountain Travel Times (M4 & M5)",
      badge: "PHYSICS REALISM",
      desc: "Every road leg duration is dynamically corrected by Model M4 using real GPS slope factors. Model M5 assigns realistic dwell durations based on spot category and pace."
    },
    {
      title: "Single-Tap Re-Routing & Version History",
      badge: "STABILITY REPLAN",
      desc: "Travelers can lock favorite stops and tap 'Re-Route': the solver swaps unwanted spots in 0.05s without circuitous detours. Previous versions can be restored instantly."
    }
  ];

  features.forEach((feat, idx) => {
    const y = 1.45 + (idx * 1.18);
    const x = 3.0;
    const w = 6.5;
    const h = 1.05;

    addCard(slide, pres, x, y, w, h);
    addBadge(slide, pres, x + 0.15, y + 0.14, 1.6, 0.22, feat.badge, "EAF2ED", theme.primary);

    slide.addText(feat.title, {
      x: x + 1.9, y: y + 0.14, w: w - 2.1, h: 0.25,
      fontSize: 11, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    slide.addText(feat.desc, {
      x: x + 0.15, y: y + 0.42, w: w - 0.3, h: 0.55,
      fontSize: 8.8, fontFace: "Arial",
      color: COLOR_INK, margin: 0
    });
  });

  addPageBadge(slide, pres, 13, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

