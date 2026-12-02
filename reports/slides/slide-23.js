// slide-23.js - Production Progress & Live Deliverability
const { addHeader, addPageBadge, addCard, addBadge, addStatCard, COLOR_INK, COLOR_MUTED, COLOR_SUCCESS } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "grid",
  index: 23,
  title: "Production Progress & Live Deliverability"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Production Progress & Live Deliverability", "DELIVERABILITY PROOF",
            "Proof the team can deliver: the core software ecosystem is already built, tested, and running in production.", false, theme);

  // 4 Big-Number Stat Cards (Top Row)
  const stats = [
    { num: "75", label: "API Tests Passing", sub: "FastAPI, planner & auth suite", accent: COLOR_SUCCESS },
    { num: "31", label: "Mobile Tests Passing", sub: "Flutter widgets & Hive cache", accent: theme.primary },
    { num: "30", label: "ML Pipeline Tests", sub: "Data tools, registry & ONNX", accent: theme.accent },
    { num: "17", label: "Design Documents", sub: "PRD, SRS, ERD & API specs", accent: theme.light }
  ];

  stats.forEach((st, idx) => {
    const x = 0.5 + (idx * 2.3);
    const y = 1.45;
    const w = 2.15;
    const h = 1.35;
    addStatCard(slide, pres, x, y, w, h, st.num, st.label, st.sub, st.accent, theme);
  });

  // Bottom Live Deployment Card
  addCard(slide, pres, 0.5, 3.0, 9.0, 1.95, "133527", theme.secondary, 0.12, false);
  addBadge(slide, pres, 0.7, 3.15, 2.5, 0.24, "ACTIVE PRODUCTION DEPLOYMENTS", "1A3F30", theme.accent);

  slide.addText("Live Subdomains & Cloud Environments (Dedicated VPS Host: 92.5.11.155):", {
    x: 0.7, y: 3.48, w: 8.6, h: 0.28,
    fontSize: 10, fontFace: "Arial",
    color: "FFFFFF", bold: true, margin: 0
  });

  const links = [
    { bold: "Backend API: ", text: "https://unmapped-api.92-5-11-155.sslip.io (Swagger UI, FastAPI, PostGIS, Redis, Caddy HTTPS)" },
    { bold: "Admin Console: ", text: "https://unmapped-admin.92-5-11-155.sslip.io (Next.js 15, Verification Queue, Leaflet satellite map)" },
    { bold: "Mobile Builds: ", text: "Runs on real Android & iOS physical devices with offline Hive vector tile persistence" },
    { bold: "Automated CI/CD: ", text: "GitHub Actions executes linting, unit tests, and automated SSH VPS deployment on every push" }
  ];

  links.forEach((l, i) => {
    slide.addText([
      { text: `• ${l.bold}`, options: { bold: true, color: theme.accent, fontSize: 8.8 } },
      { text: l.text, options: { color: "EAF2ED", fontSize: 8.5 } }
    ], {
      x: 0.7, y: 3.8 + (i * 0.26), w: 8.6, h: 0.26,
      fontFace: "Arial", margin: 0
    });
  });

  addPageBadge(slide, pres, 23, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

