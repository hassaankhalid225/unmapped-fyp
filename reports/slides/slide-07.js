// slide-07.js - Research Gaps G1–G5 & Academic Novelty
const { addHeader, addPageBadge, addCard, addBadge, COLOR_INK, COLOR_MUTED, COLOR_WHITE } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "grid",
  index: 7,
  title: "Academic Novelty & Research Gaps (G1–G5)"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Academic Novelty & Research Gaps (G1–G5)", "RESEARCH POSITIONING",
            "Targeting publication in low-resource NLP workshops (ACL/WNUT) and IEEE Access.", false, theme);

  const gaps = [
    { id: "G1", title: "Mountain Itinerary Benchmark", lit: "TravelPlanner (ICML'24) is 100% urban/flat.", ours: "First Swat & Galiyat benchmark with real mountain transit times." },
    { id: "G2", "title": "Code-Mixed Urdu POI Discovery", lit: "POI discovery is English/Chinese geotag-based.", ours: "First annotated Roman-Urdu tourism corpus + M1 NER + M2 Classifier." },
    { id: "G3", "title": "Unnamed Spot Geolocation", lit: "Gazetteers fail on informal verbal references.", ours: "Spatial resolver combining anchor town + route hints with error radius." },
    { id: "G4", "title": "Mountain Travel-Time Bias", lit: "OSRM/Google ETAs assume flatland speeds.", ours: "Learned M4 model trained on GPS traces reducing MAPE by >=30%." },
    { id: "G5", "title": "Social Media Credibility & Safety", lit: "Social POIs ignore promotional spam & hazards.", ours: "Calibrated monotonic M3 credibility + M3b safety tiering + human gate." }
  ];

  gaps.forEach((g, idx) => {
    const y = 1.45 + (idx * 0.58);
    addCard(slide, pres, 0.5, y, 9.0, 0.52, COLOR_WHITE, "E5E7EB", 0.08, false);

    addBadge(slide, pres, 0.65, y + 0.12, 0.55, 0.28, g.id, "EAF2ED", theme.primary, 0.06);

    slide.addText(g.title, {
      x: 1.3, y: y + 0.12, w: 2.2, h: 0.28,
      fontSize: 9.5, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    slide.addText([
      { text: "Gap: ", options: { bold: true, color: COLOR_MUTED, fontSize: 8.5 } },
      { text: `${g.lit}  `, options: { color: COLOR_MUTED, fontSize: 8.5 } },
      { text: "Our Contribution: ", options: { bold: true, color: theme.light, fontSize: 8.5 } },
      { text: g.ours, options: { color: COLOR_INK, fontSize: 8.5 } }
    ], {
      x: 3.55, y: y + 0.1, w: 5.75, h: 0.32,
      fontFace: "Arial", margin: 0
    });
  });

  // Literature citation bar
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: 0.5, y: 4.5, w: 9.0, h: 0.5,
    fill: { color: "1A3F30" },
    rectRadius: 0.08
  });

  slide.addText("KEY LITERATURE: TravelPlanner (Xie et al., ICML 2024); Formal Solvers (Hao et al., NAACL 2025: 93.9% pass); ITINERA (EMNLP 2024); TripCraft (ACL 2025); Vansteenwegen et al. (2009 TOPTW); XLM-RoBERTa (Conneau et al., 2020).", {
    x: 0.7, y: 4.55, w: 8.6, h: 0.4,
    fontSize: 7.8, fontFace: "Arial",
    color: theme.light, margin: 0
  });

  addPageBadge(slide, pres, 7, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

