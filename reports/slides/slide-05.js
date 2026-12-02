// slide-05.js - Honest Market Reality Check
const { addHeader, addPageBadge, addCard, addBadge, COLOR_INK, COLOR_MUTED, COLOR_DANGER, COLOR_SUCCESS } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "comparison",
  index: 5,
  title: "Honest Market Reality Check"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Honest Market Reality Check", "COMPETITIVE REALITY",
            "Claiming to be 'the first AI travel planner' is false. Here is how Unmapped genuinely differentiates.", false, theme);

  const competitors = [
    {
      title: "Commercial & LLM Planners",
      sub: "Travel.pk · Wonderplan · Gemini in Maps",
      badge: "COMMODITY AI",
      badgeBg: "FEE2E2",
      badgeColor: COLOR_DANGER,
      points: [
        "Prompt LLMs directly for travel itineraries.",
        "Zero local-language data or Roman-Urdu support.",
        "Cannot show spots missing from Google Places.",
        "Extreme flatland speed bias on mountain roads."
      ]
    },
    {
      title: "Government Tourism Apps",
      sub: "KP Tourism · Magnificent Punjab · Safe Murree",
      badge: "STATIC DIRECTORY",
      badgeBg: "FEF3C7",
      badgeColor: "B45309",
      points: [
        "Directories with static hotel booking contacts.",
        "3.6★ app rating with frequent crashes & stale data.",
        "No multi-day itinerary optimization or routing.",
        "Murree Police app is Android-only & Murree-only."
      ]
    },
    {
      title: "Unmapped Core Breakthrough",
      sub: "Self-Trained AI + Pure Spatial TOPTW Solver",
      badge: "ACADEMIC NOVELTY",
      badgeBg: "DCFCE7",
      badgeColor: COLOR_SUCCESS,
      points: [
        "M1 NER extracts unmapped spots from Roman-Urdu.",
        "Spatial Resolver geolocates unnamed verbal spots.",
        "Mathematical TOPTW solver plans trips in 0.05s.",
        "Murree safety design: live 300m hazard eviction."
      ]
    }
  ];

  competitors.forEach((c, idx) => {
    const x = 0.5 + (idx * 3.05);
    const y = 1.45;
    const w = 2.9;
    const h = 3.5;

    addCard(slide, pres, x, y, w, h);

    addBadge(slide, pres, x + 0.15, y + 0.2, w - 0.3, 0.26, c.badge, c.badgeBg, c.badgeColor, 0.08);

    slide.addText(c.title, {
      x: x + 0.15, y: y + 0.55, w: w - 0.3, h: 0.35,
      fontSize: 12, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    slide.addText(c.sub, {
      x: x + 0.15, y: y + 0.9, w: w - 0.3, h: 0.25,
      fontSize: 8, fontFace: "Arial",
      color: COLOR_MUTED, margin: 0
    });

    c.points.forEach((pt, i) => {
      const icon = idx === 2 ? "✓ " : "✗ ";
      const iconColor = idx === 2 ? COLOR_SUCCESS : COLOR_DANGER;
      slide.addText([
        { text: icon, options: { bold: true, color: iconColor } },
        { text: pt, options: { color: COLOR_INK } }
      ], {
        x: x + 0.15, y: y + 1.25 + (i * 0.52), w: w - 0.3, h: 0.48,
        fontSize: 8.8, fontFace: "Arial", margin: 0
      });
    });
  });

  addPageBadge(slide, pres, 5, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

