// slide-17.js - Admin: Spatial Hazard Dispatch & Immutable Audit Trail
const { addHeader, addPageBadge, addCard, addBadge, addLaptopMockup, COLOR_INK, COLOR_MUTED, COLOR_DANGER } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "mixed",
  index: 17,
  title: "Admin: Spatial Hazard Dispatch & Immutable Audit Trail"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Admin: Spatial Hazard Dispatch & Immutable Audit Trail", "ADMINISTRATION 02",
            "Real-time hazard broadcasting, spatial corridor eviction, and non-repudiable audit governance.", false, theme);

  // Laptop Mockup (Left)
  addLaptopMockup(slide, pres, 0.5, 1.45, 4.35, 2.7, "Hazard Dispatcher UI", "Live Hazard & Places Console", theme);

  // Bottom Notice Box under Laptop
  addCard(slide, pres, 0.5, 4.3, 4.35, 0.75, "FEE2E2", "FCA5A5", 0.08, false);
  slide.addText("SAFETY PROTOCOL: Point and corridor hazards feature mandatory TTL expiry times to prevent stale advisories. Broadcast alerts immediately push to mobile clients.", {
    x: 0.65, y: 4.38, w: 4.05, h: 0.6,
    fontSize: 8.2, fontFace: "Arial",
    color: COLOR_DANGER, bold: true, margin: 0
  });

  // Right Side: 3 Operational Systems
  const systems = [
    {
      title: "Point & Road Corridor Broadcasting",
      badge: "HAZARD DISPATCH",
      desc: "Moderators publish landslides, heavy snow, flash floods, or road closures with geographic radii or multi-point road corridor polygons directly over OSM maps."
    },
    {
      title: "PostGIS 300m Automatic Eviction",
      badge: "SPATIAL INTERSECT",
      desc: "When a hazard is active, the backend runs a spatial intersection query: all planned traveler itineraries passing within 300 meters automatically evict the blocked spot and replan."
    },
    {
      title: "Immutable Security Audit Trail",
      badge: "AUDIT LOG",
      desc: "Every single place verification, hazard edit, role upgrade, or rejection is immutably logged with timestamp, admin ID, IP address, and JSON diff for full accountability."
    }
  ];

  systems.forEach((sys, idx) => {
    const y = 1.45 + (idx * 1.18);
    const x = 5.05;
    const w = 4.45;
    const h = 1.05;

    addCard(slide, pres, x, y, w, h);
    addBadge(slide, pres, x + 0.15, y + 0.14, 1.7, 0.22, sys.badge, "EAF2ED", theme.primary);

    slide.addText(sys.title, {
      x: x + 1.95, y: y + 0.14, w: w - 2.1, h: 0.25,
      fontSize: 10.5, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    slide.addText(sys.desc, {
      x: x + 0.15, y: y + 0.42, w: w - 0.3, h: 0.55,
      fontSize: 8.5, fontFace: "Arial",
      color: COLOR_INK, margin: 0
    });
  });

  addPageBadge(slide, pres, 17, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

