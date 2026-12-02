// slide-14.js - Mobile: Airplane-Mode Offline Vault & Safety Hub
const { addHeader, addPageBadge, addCard, addBadge, addPhoneMockup, COLOR_INK, COLOR_MUTED, COLOR_DANGER } = require("./helpers");

const slideConfig = {
  type: "content",
  subtype: "mixed",
  index: 14,
  title: "Mobile: Airplane-Mode Offline Vault & Safety Hub"
};

function createSlide(pres, theme) {
  const slide = pres.addSlide();
  slide.background = { color: theme.bg };

  addHeader(slide, "Mobile: Airplane-Mode Offline Vault & Safety Hub", "MOBILE WALKTHROUGH 03",
            "Guaranteed zero-signal survival: pre-cached vector tiles and instant emergency dispatch.", false, theme);

  // Phone Mockup (Left)
  addPhoneMockup(slide, pres, 0.8, 1.45, 1.85, 3.65, "Offline Vault & SOS UI", "Emergency & Vault View", theme);

  // Right Features (3 Cards)
  const features = [
    {
      title: "1-Tap Offline Bundle Download",
      badge: "HIVE PERSISTENCE",
      badgeBg: "EAF2ED",
      badgeColor: theme.primary,
      desc: "Downloads complete trip itineraries, spot dossiers, safety guidelines, and vector map tile packages into local device Hive storage before departure."
    },
    {
      title: "Tested in Full Airplane Mode",
      badge: "ZERO-SIGNAL RESILIENCY",
      badgeBg: "DCFCE7",
      badgeColor: "16A34A",
      desc: "Verified on physical Android and iOS devices: map rendering, navigation pins, and daily schedules function 100% offline without cellular data or Wi-Fi."
    },
    {
      title: "1-Tap Emergency Dialer & Safety Center",
      badge: "MURREE PROTOCOL",
      badgeBg: "FEE2E2",
      badgeColor: COLOR_DANGER,
      desc: "Instant direct dialers to Rescue 1122, Motorway Police (NHMP 130), and Local Police. Displays exact GPS text coordinates for voice relay in distress."
    }
  ];

  features.forEach((feat, idx) => {
    const y = 1.45 + (idx * 1.18);
    const x = 3.0;
    const w = 6.5;
    const h = 1.05;

    addCard(slide, pres, x, y, w, h);
    addBadge(slide, pres, x + 0.15, y + 0.14, 1.8, 0.22, feat.badge, feat.badgeBg, feat.badgeColor);

    slide.addText(feat.title, {
      x: x + 2.1, y: y + 0.14, w: w - 2.3, h: 0.25,
      fontSize: 11, fontFace: "Arial",
      color: theme.primary, bold: true, margin: 0
    });

    slide.addText(feat.desc, {
      x: x + 0.15, y: y + 0.42, w: w - 0.3, h: 0.55,
      fontSize: 8.8, fontFace: "Arial",
      color: COLOR_INK, margin: 0
    });
  });

  addPageBadge(slide, pres, 14, theme);
  return slide;
}

module.exports = { createSlide, slideConfig };

