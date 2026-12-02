/**
 * helpers.js
 * Design system utilities for PptxGenJS (pptx-generator skill).
 * Strict adherence to rules:
 * - NO '#' prefix in hex color codes
 * - Soft & Balanced / Rounded design recipes (rectRadius)
 * - Safe factory functions for shadows and shapes
 * - Layout: 10" x 5.625" (LAYOUT_16x9)
 */

const FONT_HEADING = "Arial";
const FONT_BODY = "Arial";

// Standard neutral tokens (no #)
const COLOR_WHITE = "FFFFFF";
const COLOR_INK = "111827";
const COLOR_MUTED = "6B7280";
const COLOR_BORDER = "E5E7EB";
const COLOR_CARD_DARK = "1A3F30";
const COLOR_SUCCESS = "16A34A";
const COLOR_DANGER = "DC2626";

function makeShadow(opacity = 0.08) {
  return {
    type: "outer",
    color: "000000",
    blur: 6,
    offset: 2,
    angle: 135,
    opacity: opacity
  };
}

function addHeader(slide, title, category, subtitle, isDark, theme) {
  let topY = 0.32;
  
  if (category) {
    slide.addText(category.toUpperCase(), {
      x: 0.5, y: topY, w: 8.5, h: 0.25,
      fontSize: 9, fontFace: FONT_HEADING,
      color: isDark ? theme.accent : theme.light,
      bold: true, margin: 0
    });
    topY += 0.22;
  }
  
  slide.addText(title, {
    x: 0.5, y: topY, w: 8.5, h: 0.42,
    fontSize: 20, fontFace: FONT_HEADING,
    color: isDark ? COLOR_WHITE : theme.primary,
    bold: true, margin: 0
  });
  topY += 0.38;
  
  if (subtitle) {
    slide.addText(subtitle, {
      x: 0.5, y: topY, w: 8.5, h: 0.28,
      fontSize: 10.5, fontFace: FONT_BODY,
      color: isDark ? theme.light : COLOR_MUTED,
      margin: 0
    });
  }
}

function addPageBadge(slide, pres, num, theme, isDark = false) {
  const numStr = String(num).padStart(2, "0");
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: 9.15, y: 5.15, w: 0.55, h: 0.3,
    fill: { color: isDark ? theme.secondary : theme.light },
    line: { color: isDark ? theme.accent : COLOR_BORDER, width: 1 },
    rectRadius: 0.15
  });
  slide.addText(numStr, {
    x: 9.15, y: 5.15, w: 0.55, h: 0.3,
    fontSize: 10, fontFace: FONT_HEADING,
    color: COLOR_WHITE, bold: true,
    align: "center", valign: "middle", margin: 0
  });
}

function addBadge(slide, pres, x, y, w, h, text, bgColor, textColor, radius = 0.12) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: x, y: y, w: w, h: h,
    fill: { color: bgColor },
    line: { color: bgColor, width: 0 },
    rectRadius: radius
  });
  slide.addText(text, {
    x: x, y: y, w: w, h: h,
    fontSize: 8.5, fontFace: FONT_HEADING,
    color: textColor, bold: true,
    align: "center", valign: "middle", margin: 0
  });
}

function addCard(slide, pres, x, y, w, h, bgColor = COLOR_WHITE, borderColor = COLOR_BORDER, radius = 0.12, withShadow = true) {
  const shapeOpts = {
    x: x, y: y, w: w, h: h,
    fill: { color: bgColor },
    rectRadius: radius
  };
  if (borderColor) {
    shapeOpts.line = { color: borderColor, width: 1 };
  } else {
    shapeOpts.line = { width: 0 };
  }
  if (withShadow) {
    shapeOpts.shadow = makeShadow(0.06);
  }
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, shapeOpts);
}

function addStatCard(slide, pres, x, y, w, h, numStr, labelStr, subStr, accentColor, theme) {
  addCard(slide, pres, x, y, w, h, COLOR_WHITE, COLOR_BORDER, 0.12, true);
  
  // Top accent bar
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: x, y: y, w: w, h: 0.06,
    fill: { color: accentColor },
    line: { width: 0 },
    rectRadius: 0.03
  });
  
  slide.addText(numStr, {
    x: x + 0.15, y: y + 0.12, w: w - 0.3, h: 0.45,
    fontSize: 26, fontFace: FONT_HEADING,
    color: accentColor, bold: true, margin: 0
  });
  
  slide.addText(labelStr, {
    x: x + 0.15, y: y + 0.58, w: w - 0.3, h: 0.28,
    fontSize: 10, fontFace: FONT_HEADING,
    color: theme.primary, bold: true, margin: 0
  });
  
  if (subStr) {
    slide.addText(subStr, {
      x: x + 0.15, y: y + 0.85, w: w - 0.3, h: 0.4,
      fontSize: 8, fontFace: FONT_BODY,
      color: COLOR_MUTED, margin: 0
    });
  }
}

function addPhoneMockup(slide, pres, x, y, w, h, screenName, caption, theme) {
  // Outer frame
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: x, y: y, w: w, h: h,
    fill: { color: theme.primary },
    line: { color: theme.secondary, width: 1.5 },
    rectRadius: 0.16,
    shadow: makeShadow(0.12)
  });
  
  // Screen
  const mx = 0.08, my = 0.12;
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: x + mx, y: y + my, w: w - (mx * 2), h: h - (my * 2),
    fill: { color: "F1F5F9" },
    line: { color: COLOR_BORDER, width: 1 },
    rectRadius: 0.1
  });
  
  // Top camera notch pill
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: x + (w - 0.55) / 2, y: y + 0.15, w: 0.55, h: 0.08,
    fill: { color: theme.primary },
    rectRadius: 0.04
  });
  
  // Placeholder text
  slide.addText([
    { text: "SCREENSHOT:\n", options: { bold: true, fontSize: 8.5, color: theme.primary } },
    { text: screenName, options: { bold: true, fontSize: 9, color: theme.accent } },
    { text: "\n\n[Tap to replace image]", options: { fontSize: 7, color: COLOR_MUTED } }
  ], {
    x: x + mx, y: y + 0.5, w: w - (mx * 2), h: h - 1.0,
    align: "center", valign: "middle", margin: 0
  });
  
  if (caption) {
    slide.addText(caption, {
      x: x - 0.2, y: y + h + 0.08, w: w + 0.4, h: 0.25,
      fontSize: 8.5, fontFace: FONT_HEADING,
      color: theme.primary, bold: true, align: "center", margin: 0
    });
  }
}

function addLaptopMockup(slide, pres, x, y, w, h, screenName, caption, theme) {
  // Outer frame
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: x, y: y, w: w, h: h,
    fill: { color: theme.primary },
    line: { color: theme.secondary, width: 1 },
    rectRadius: 0.1,
    shadow: makeShadow(0.1)
  });
  
  // Header browser bar
  slide.addShape(pres.shapes.RECTANGLE, {
    x: x + 0.04, y: y + 0.04, w: w - 0.08, h: 0.22,
    fill: { color: "E2E8F0" }
  });
  
  // Window dots
  slide.addShape(pres.shapes.OVAL, { x: x + 0.1, y: y + 0.09, w: 0.08, h: 0.08, fill: { color: "EF4444" } });
  slide.addShape(pres.shapes.OVAL, { x: x + 0.22, y: y + 0.09, w: 0.08, h: 0.08, fill: { color: "F59E0B" } });
  slide.addShape(pres.shapes.OVAL, { x: x + 0.34, y: y + 0.09, w: 0.08, h: 0.08, fill: { color: "10B981" } });
  
  // URL pill
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: x + 0.5, y: y + 0.07, w: w - 0.7, h: 0.14,
    fill: { color: COLOR_WHITE },
    rectRadius: 0.06
  });
  slide.addText("https://unmapped-admin.92-5-11-155.sslip.io", {
    x: x + 0.55, y: y + 0.07, w: w - 0.8, h: 0.14,
    fontSize: 6.5, fontFace: FONT_BODY,
    color: COLOR_MUTED, valign: "middle", margin: 0
  });
  
  // Display area
  slide.addShape(pres.shapes.RECTANGLE, {
    x: x + 0.04, y: y + 0.26, w: w - 0.08, h: h - 0.3,
    fill: { color: "F8FAFC" }
  });
  
  slide.addText([
    { text: `SCREENSHOT: ${screenName}\n`, options: { bold: true, fontSize: 11, color: theme.primary } },
    { text: "[Next.js 15 Live Dashboard · Click to replace image]", options: { fontSize: 8, color: COLOR_MUTED } }
  ], {
    x: x + 0.04, y: y + 0.26, w: w - 0.08, h: h - 0.3,
    align: "center", valign: "middle", margin: 0
  });
  
  if (caption) {
    slide.addText(caption, {
      x: x, y: y + h + 0.06, w: w, h: 0.22,
      fontSize: 8.5, fontFace: FONT_HEADING,
      color: theme.primary, bold: true, align: "center", margin: 0
    });
  }
}

module.exports = {
  FONT_HEADING,
  FONT_BODY,
  COLOR_WHITE,
  COLOR_INK,
  COLOR_MUTED,
  COLOR_BORDER,
  COLOR_CARD_DARK,
  COLOR_SUCCESS,
  COLOR_DANGER,
  makeShadow,
  addHeader,
  addPageBadge,
  addBadge,
  addCard,
  addStatCard,
  addPhoneMockup,
  addLaptopMockup
};

