// slide-20.js - Models M1 & M2: Urdu Spot NER & Hidden Classifier
const { addHeader, addPageBadge, addCard, addBadge, COLOR_INK, COLOR_MUTED, COLOR_WHITE } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "comparison",
  index: 20,
  title: "Models M1 & M2: Urdu Spot NER & Hidden Classifier"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Models M1 & M2: Urdu Spot NER & Hidden Classifier", "CORE NLP MODELS",
            "Extracting unmapped spot spans and classifying tourist-worthiness from noisy code-mixed text.", false, theme);

  // Model M1 (Left)
  addCard(slide, pres, 0.5, 1.45, 4.35, 3.5, COLOR_WHITE);
  addBadge(slide, pres, 0.7, 1.65, 2.2, 0.26, "MODEL M1: SPOT NER", "EAF2ED", theme.primary);

  slide.addText("XLM-RoBERTa + CRF Layer", {
    x: 0.7, y: 2.0, w: 3.95, h: 0.32,
    fontSize: 13, fontFace: "Arial",
    color: theme.primary, bold: true, margin: 0
  });

  const m1Details = [
    { bold: "Task & Labels: ", text: "Token classification extracting PLACE ('Zero Point'), ANCHOR ('Kalam'), and ROUTE_HINT ('20 min aage')." },
    { bold: "Architecture: ", text: "XLM-RoBERTa multilingual encoder with a BIO-constrained Conditional Random Field (CRF) layer." },
    { bold: "Evaluation: ", text: "Strict span F1 (seqeval) per script (Urdu, Roman-Urdu, English, Mixed). Baseline: mBERT, MuRIL, few-shot Gemini." },
    { bold: "Production Serving: ", text: "Exported to ONNX int8 running on CPU with sub-50ms latency and regex fallback." }
  ];

  m1Details.forEach((d, i) => {
    slide.addText([
      { text: `• ${d.bold}`, options: { bold: true, color: theme.primary } },
      { text: d.text, options: { color: COLOR_INK } }
    ], {
      x: 0.7, y: 2.4 + (i * 0.58), w: 3.95, h: 0.52,
      fontSize: 8.8, fontFace: "Arial", margin: 0
    });
  });

  // Model M2 (Right)
  addCard(slide, pres, 5.15, 1.45, 4.35, 3.5, COLOR_WHITE);
  addBadge(slide, pres, 5.35, 1.65, 2.4, 0.26, "MODEL M2: CLASSIFIER", "EAF2ED", theme.primary);

  slide.addText("Multi-Task Text + Tabular Network", {
    x: 5.35, y: 2.0, w: 3.95, h: 0.32,
    fontSize: 13, fontFace: "Arial",
    color: theme.primary, bold: true, margin: 0
  });

  const m2Details = [
    { bold: "Dual Prediction Task: ", text: "Classifies spot as hidden / known / not-a-place, while simultaneously predicting tourist-worthiness." },
    { bold: "Tabular Features (9x): ", text: "Combines XLM-R text representation with OSM gazetteer distance, author counts, and anchor gap." },
    { bold: "Baseline Benchmark: ", text: "Evaluated with Macro-F1 against TF-IDF + Logistic Regression and text-only XLM-R baselines." },
    { bold: "Production Role: ", text: "Filters noise and commercial ads (mechanics, tire shops) before geographic resolution." }
  ];

  m2Details.forEach((d, i) => {
    slide.addText([
      { text: `• ${d.bold}`, options: { bold: true, color: theme.primary } },
      { text: d.text, options: { color: COLOR_INK } }
    ], {
      x: 5.35, y: 2.4 + (i * 0.58), w: 3.95, h: 0.52,
      fontSize: 8.8, fontFace: "Arial", margin: 0
    });
  });

  addPageBadge(slide, pres, 20, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

