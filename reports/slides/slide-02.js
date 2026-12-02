// slide-02.js - Table of Contents / Executive Agenda
const { addHeader, addPageBadge, addCard, addBadge, COLOR_INK, COLOR_MUTED } = require("./helpers");

const slideConfig = {
  type: "toc",
  index: 2,
  title: "Executive Presentation Agenda"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Executive Presentation Agenda", "ROADMAP",
            "A structured 4-part defense of problem validity, engineering delivery, self-trained AI, and research rigor.", false, theme);

  const sections = [
    {
      num: "01",
      title: "Problem & Market Reality",
      desc: "Malam Jabba origin, 4 mountain tourism pain points, and why commodity LLM planners fail."
    },
    {
      num: "02",
      title: "Solution & Architecture",
      desc: "4 core pillars (Discover, Plan, Re-route, Stay Safe), live tech stack, and mobile + web admin walkthrough."
    },
    {
      num: "03",
      title: "Self-Trained AI / ML Deep Dive",
      desc: "Models M1–M5, Roman-Urdu corpus, Kaggle GPU MLOps, and publication experiment plan (E1–E9)."
    },
    {
      num: "04",
      title: "Optimizer, Safety & Defense",
      desc: "Pure Python TOPTW solver, Murree 2022 safety design, live production stats (75 tests), and Q&A."
    }
  ];

  sections.forEach((sec, idx) => {
    const col = idx % 2;
    const row = Math.floor(idx / 2);
    const x = 0.5 + (col * 4.6);
    const y = 1.45 + (row * 1.7);
    const w = 4.35;
    const h = 1.5;

    addCard(slide, pres, x, y, w, h);

    // Number Badge
    addBadge(slide, pres, x + 0.2, y + 0.2, 0.6, 0.3, sec.num, "EAF2ED", theme.secondary, 0.08);

    slide.addText(sec.title, {
      x: x + 0.95, y: y + 0.2, w: w - 1.15, h: 0.32,
      fontSize: 13, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    slide.addText(sec.desc, {
      x: x + 0.2, y: y + 0.65, w: w - 0.4, h: 0.65,
      fontSize: 9.5, fontFace: "Arial",
      color: COLOR_MUTED, margin: 0
    });
  });

  addPageBadge(slide, pres, 2, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

