/**
 * compile.js
 * Compiles all 25 slide modules into the final PPTX deck using PptxGenJS.
 * Strictly adheres to pptx-generator skill theme object contract.
 */

const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10" x 5.625"
pres.title = "Unmapped - Final Year Project Approval Presentation";
pres.author = "Hassaan Khalid, Ehtisham Haider, Ali Akbar";

// Theme Object Contract (MANDATORY exact keys: primary, secondary, accent, light, bg)
const theme = {
  primary: "133527",    // #133527 - Dark Forest Green
  secondary: "1B4332",  // #1B4332 - Forest Green
  accent: "F59E0B",     // #F59E0B - Marigold Accent
  light: "52B788",      // #52B788 - Soft Emerald Green
  bg: "F8F9FA"          // #F8F9FA - Clean Modern Canvas
};

const totalSlides = 25;

console.log(`Compiling ${totalSlides} slides using pptx-generator design system...`);

for (let i = 1; i <= totalSlides; i++) {
  const numStr = String(i).padStart(2, "0");
  const slidePath = `./slide-${numStr}.js`;
  const slideModule = require(slidePath);
  slideModule.createSlide(pres, theme);
  console.log(`  ✓ Added Slide ${numStr}: ${slideModule.slideConfig.title}`);
}

const outputPath = path.join(__dirname, "output", "Unmapped-FYP-Approval.pptx");
const reportsPath = path.join(__dirname, "..", "Unmapped-FYP-Approval.pptx");
const rootPath = path.join(__dirname, "..", "..", "Unmapped-FYP-Approval.pptx");

pres.writeFile({ fileName: outputPath }).then(() => {
  console.log(`\nSuccessfully compiled final presentation to:\n  ${outputPath}`);
  
  // Copy to reports and root workspace
  try {
    fs.copyFileSync(outputPath, reportsPath);
    console.log(`  ✓ Copied to: ${reportsPath}`);
  } catch (e) {
    console.warn(`  ⚠ Could not overwrite ${reportsPath} (file is currently open in PowerPoint).`);
  }

  try {
    fs.copyFileSync(outputPath, rootPath);
    console.log(`  ✓ Copied to: ${rootPath}`);
  } catch (e) {
    console.warn(`  ⚠ Could not overwrite ${rootPath}: ${e.message}`);
  }
}).catch(err => {
  console.error("Compilation error:", err);
  process.exit(1);
});
