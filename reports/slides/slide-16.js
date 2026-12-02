// slide-16.js - Verification Queue & 5-Point Approval Checklist
const { addHeader, addPageBadge, addCard, addBadge, addLaptopMockup, COLOR_INK, COLOR_MUTED, COLOR_SUCCESS } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "mixed",
  index: 16,
  title: "Admin: Verification Queue & 5-Point Approval Checklist"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Admin: Verification Queue & 5-Point Approval Checklist", "ADMINISTRATION 01",
            "Human-in-the-loop governance: no spot discovered by AI is shown until certified against 5 standards.", false, theme);

  // Laptop Mockup (Left)
  addLaptopMockup(slide, pres, 0.5, 1.45, 4.35, 2.7, "Verification Queue UI", "Live Admin Verification Queue", theme);

  // Bottom Status Box under Laptop
  addCard(slide, pres, 0.5, 4.3, 4.35, 0.75, "EAF2ED", theme.secondary, 0.08, false);
  slide.addText("STATE MACHINE: New Candidate → Moderation Review → [Approved / Rejected / Merged]. Only 'Approved' spots ever enter public trip plans.", {
    x: 0.65, y: 4.38, w: 4.05, h: 0.6,
    fontSize: 8.5, fontFace: "Arial",
    color: theme.primary, bold: true, margin: 0
  });

  // Right Side: The Mandatory 5-Point Approval Checklist
  addCard(slide, pres, 5.05, 1.45, 4.45, 3.6, "FFFFFF");
  addBadge(slide, pres, 5.25, 1.6, 2.8, 0.24, "MANDATORY APPROVAL CHECKLIST", "1A3F30", theme.accent);

  const checklist = [
    { title: "1. Dual Source Confirmation", desc: "Requires >= 2 independent online posts OR 1 field confirmation by local guide." },
    { title: "2. 200m Satellite Pinpoint", desc: "Moderator verifies trail/clearing within 200m on high-res satellite imagery." },
    { title: "3. Assigned Safety Tier (A/B/C)", desc: "Enforces Tier A (family car), Tier B (4x4 jeep), or Tier C (guide & trek required)." },
    { title: "4. Season Inaccessibility Gating", desc: "Sets valid operating months (e.g. May–Oct) to prevent winter snow entrapment." },
    { title: "5. Land Rights & Safety Check", desc: "Verifies spot is not on private farmland, military land, or hazardous cliff faces." }
  ];

  checklist.forEach((item, idx) => {
    slide.addText([
      { text: `✓ ${item.title}: `, options: { bold: true, color: COLOR_SUCCESS, fontSize: 8.8 } },
      { text: item.desc, options: { color: COLOR_INK, fontSize: 8.5 } }
    ], {
      x: 5.25, y: 1.95 + (idx * 0.58), w: 4.05, h: 0.52,
      fontFace: "Arial", margin: 0
    });
  });

  addPageBadge(slide, pres, 16, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

