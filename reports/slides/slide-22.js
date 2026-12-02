// slide-22.js - Ethical Data Sourcing, Label Studio & Leakage Defense
const { addHeader, addPageBadge, addCard, addBadge, COLOR_INK, COLOR_MUTED } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "grid",
  index: 22,
  title: "Ethical Data Sourcing, Label Studio & Leakage Defense"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Ethical Data Sourcing, Label Studio & Leakage Defense", "DATA INTEGRITY",
            "Ethical compliance, structured annotation standards, and strict author-grouped data splitting.", false, theme);

  const protocols = [
    {
      title: "Ethical Multi-Source Ingestion",
      badge: "TOS COMPLIANT",
      points: [
        "Uses official YouTube Data API for travel vlogs and public logged-out captions.",
        "Zero automated login scraping: respects platform Terms of Service.",
        "Privacy by Design: all author usernames cryptographically hashed via SHA-256.",
        "Text snippets capped at 280 chars; no private user photos or media stored."
      ]
    },
    {
      title: "Label Studio & Annotation QA",
      badge: "COHEN'S KAPPA >= 0.70",
      points: [
        "Self-hosted Label Studio with custom multi-label span tagging interface.",
        "Pre-annotation active learning: model suggests spans, human annotators correct.",
        "12-page written guide with explicit boundary rules for Roman-Urdu phrases.",
        "2 independent annotators label 20% overlap; requires Cohen's κ >= 0.70 before training."
      ]
    },
    {
      title: "Data Leakage & Evaluation Splits",
      badge: "ZERO LEAKAGE SPLITS",
      points: [
        "Author-Grouped Splitting (70/10/20): prevents same-author posts leaking into test set.",
        "100% Gold Test Set: strictly human-verified labels; zero synthetic text in test.",
        "Frozen Benchmark: test set is locked to prevent p-hacking or accidental overfitting.",
        "Region-Held-Out Test: trained on Swat, tested zero-shot on Murree to test generalizability."
      ]
    }
  ];

  protocols.forEach((p, idx) => {
    const x = 0.5 + (idx * 3.05);
    const y = 1.45;
    const w = 2.9;
    const h = 3.5;

    addCard(slide, pres, x, y, w, h);

    addBadge(slide, pres, x + 0.15, y + 0.18, 1.8, 0.22, p.badge, "EAF2ED", theme.primary, 0.06);

    slide.addText(p.title, {
      x: x + 0.15, y: y + 0.48, w: w - 0.3, h: 0.38,
      fontSize: 11, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    p.points.forEach((pt, i) => {
      slide.addText(`• ${pt}`, {
        x: x + 0.15, y: y + 0.95 + (i * 0.58), w: w - 0.3, h: 0.52,
        fontSize: 8.5, fontFace: "Arial",
        color: COLOR_INK, margin: 0
      });
    });
  });

  addPageBadge(slide, pres, 22, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

