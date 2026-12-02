// slide-25.js - Closing Defense: 4 Reasons to Approve Unmapped & Q&A
const { addHeader, addPageBadge, addCard, addBadge, COLOR_WHITE, COLOR_INK, COLOR_MUTED, COLOR_SUCCESS } = require("./helpers");

const slideConfig = {
  type: "summary",
  index: 25,
  title: "Why Approve Unmapped Today & Defense Q&A"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Why Approve Unmapped Today & Defense Q&A", "CONCLUSION & DEFENSE",
            "Summary of our academic contributions, live engineering proof, and answers to panel inquiries.", false, theme);

  // Left Card: 4 Reasons to Approve
  addCard(slide, pres, 0.5, 1.45, 4.6, 3.5, "133527", theme.secondary);
  addBadge(slide, pres, 0.7, 1.65, 2.8, 0.26, "4 REASONS TO APPROVE TODAY", "1A3F30", theme.accent);

  const reasons = [
    { num: "1", title: "Real Problem, Real Impact: ", text: "Uncovers Pakistan's invisible northern tourism while preventing deadly strandings (Murree 2022)." },
    { num: "2", title: "Genuine Research Gap: ", text: "First low-resource Roman-Urdu tourism corpus + informal spatial resolver targeting ACL/IEEE publication." },
    { num: "3", title: "Self-Trained AI, Zero Wrappers: ", text: "5 self-trained ML models + pure Python TOPTW solver executing in 0.05s with 100% constraint feasibility." },
    { num: "4", title: "Proven Execution & Deliverability: ", text: "System is already built and live on VPS with 130+ passing automated tests and 17 design documents." }
  ];

  reasons.forEach((r, i) => {
    slide.addText([
      { text: `${r.num}. ${r.title}`, options: { bold: true, color: theme.accent, fontSize: 9 } },
      { text: r.text, options: { color: "EAF2ED", fontSize: 8.5 } }
    ], {
      x: 0.7, y: 2.05 + (i * 0.68), w: 4.2, h: 0.62,
      fontFace: "Arial", margin: 0
    });
  });

  // Right Card: Anticipated Panel Q&A
  addCard(slide, pres, 5.3, 1.45, 4.2, 3.5, COLOR_WHITE);
  addBadge(slide, pres, 5.5, 1.65, 2.0, 0.26, "DEFENSE Q&A BACKUP", "EAF2ED", theme.primary);

  const qa = [
    { q: "Q: Isn't this just ChatGPT / LLM?", a: "A: No. LLMs fail 99.4% of travel constraints (ICML'24). We use our own pure Python TOPTW solver and 5 trained models." },
    { q: "Q: Where does data come from?", a: "A: Official YouTube Data API, public logged-out posts, travel blogs, and user submissions under hashed SHA-256 IDs." },
    { q: "Q: What if a hidden spot is unsafe?", a: "A: Only verified spots are shown. Enforces A/B/C safety tiers, season gating, and live 300m hazard eviction." },
    { q: "Q: Can the team finish in time?", a: "A: MVP is scoped to Swat & Murree, Phase 2 is frozen, and our production backend & admin are already live." }
  ];

  qa.forEach((item, i) => {
    slide.addText([
      { text: `${item.q}\n`, options: { bold: true, color: theme.primary, fontSize: 8.5 } },
      { text: item.a, options: { color: COLOR_INK, fontSize: 8 } }
    ], {
      x: 5.5, y: 2.05 + (i * 0.68), w: 3.8, h: 0.62,
      fontFace: "Arial", margin: 0
    });
  });

  addPageBadge(slide, pres, 25, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

