// slide-12.js - Mobile Experience: Discovery, Maps & Geofenced Check-in
const { addHeader, addPageBadge, addCard, addBadge, addPhoneMockup, COLOR_INK, COLOR_MUTED } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "mixed",
  index: 12,
  title: "Mobile: Discovery, Maps & Geofenced Check-In"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Mobile: Discovery, Maps & Geofenced Check-In", "MOBILE WALKTHROUGH 01",
            "High-performance exploration map with spatial proximity radar and physical visit verification.", false, theme);

  // Phone Mockup (Left)
  addPhoneMockup(slide, pres, 0.8, 1.45, 1.85, 3.65, "Explore & Radar Map UI", "Interactive Map View", theme);

  // Right Features (3 Cards)
  const features = [
    {
      title: "Featured Unmapped Spot Radar",
      badge: "SPATIAL DISCOVERY",
      desc: "Marigold pins distinctly highlight verified hidden spots. Uses PostGIS ST_DWithin spatial queries to fetch natural spots within a 10 km radar radius of the traveler."
    },
    {
      title: "Valley Switcher & Seed Regions",
      badge: "MVP REGIONS",
      desc: "Instant dynamic switching between Swat/Malam Jabba and Murree/Galiyat. Pre-seeded with 27 curated locations with terrain difficulty ratings and season badges."
    },
    {
      title: "500-Meter Geofenced Check-In",
      badge: "CROWD VERIFICATION",
      desc: "Travelers can only submit 'I Visited' reviews if GPS coordinates confirm physical proximity within 500 meters of the spot, eliminating fake armchair reviews."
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

  addPageBadge(slide, pres, 12, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

