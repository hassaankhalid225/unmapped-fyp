// slide-03.js - The Origin Story: Malam Jabba → "Zero Point"
const { addHeader, addPageBadge, addCard, addBadge, COLOR_WHITE, COLOR_INK, COLOR_MUTED } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "comparison",
  index: 3,
  title: 'The Origin Story: Malam Jabba → "Zero Point"'
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, 'The Origin Story: Malam Jabba → "Zero Point"', "PROBLEM ORIGIN",
            "How a real travel failure in Swat revealed the massive unmapped tourism gap in Pakistan.", false, theme);

  // Left Card: The Experience
  addCard(slide, pres, 0.5, 1.45, 4.35, 3.5, COLOR_WHITE);
  addBadge(slide, pres, 0.7, 1.65, 1.8, 0.28, "FIELD DISCOVERY", "EAF2ED", theme.primary);

  slide.addText("The Search for 'Zero Point'", {
    x: 0.7, y: 2.05, w: 3.95, h: 0.35,
    fontSize: 14, fontFace: "Arial",
    color: theme.primary, bold: true, margin: 0
  });

  const bulletsLeft = [
    { bold: "The Ordinary Resort: ", text: "Malam Jabba's main commercial spots felt crowded and artificial." },
    { bold: "The Local Guidance: ", text: "A local villager led the team up an unmarked track to 'Zero Point' — an astonishing, unspoiled ridge vista." },
    { bold: "The Google Blackout: ", text: "Opening Google Maps: Zero Point did not exist. No pin, no road, zero search results." }
  ];

  bulletsLeft.forEach((b, i) => {
    slide.addText([
      { text: `• ${b.bold}`, options: { bold: true, color: theme.primary } },
      { text: b.text, options: { color: COLOR_INK } }
    ], {
      x: 0.7, y: 2.5 + (i * 0.72), w: 3.95, h: 0.65,
      fontSize: 9.5, fontFace: "Arial", margin: 0
    });
  });

  // Right Card: The Research Epiphany
  addCard(slide, pres, 5.15, 1.45, 4.35, 3.5, theme.primary, theme.secondary);
  addBadge(slide, pres, 5.35, 1.65, 2.0, 0.28, "THE RESEARCH GAP", "1A3F30", theme.accent);

  slide.addText("The Unmapped Phenomenon", {
    x: 5.35, y: 2.05, w: 3.95, h: 0.35,
    fontSize: 14, fontFace: "Arial",
    color: COLOR_WHITE, bold: true, margin: 0
  });

  const bulletsRight = [
    { bold: "Locked in Social Posts: ", text: "Hundreds of travelers discussed 'Zero Point' on TikTok & Instagram using Roman-Urdu verbal hints." },
    { bold: "Global Mapping Deficit: ", text: "Google & Apple maps require formal municipal IDs that northern Pakistan valleys lack." },
    { bold: "The Scientific Mandate: ", text: "Train custom NLP models to extract informal place mentions and geolocate unmapped spots safely." }
  ];

  bulletsRight.forEach((b, i) => {
    slide.addText([
      { text: `• ${b.bold}`, options: { bold: true, color: theme.accent } },
      { text: b.text, options: { color: "EAF2ED" } }
    ], {
      x: 5.35, y: 2.5 + (i * 0.72), w: 3.95, h: 0.65,
      fontSize: 9.5, fontFace: "Arial", margin: 0
    });
  });

  addPageBadge(slide, pres, 3, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

