// Makes assets/chatretiree-for-organizations.pdf from tools/handout-source.html (one Letter page).
// Run from the repo root: node tools/make-handout.cjs   (needs Playwright with Chromium)
const { chromium } = require("playwright");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const root = path.resolve(__dirname, "..");
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 816, height: 1056 } });
  await page.goto(pathToFileURL(path.join(root, "tools/handout-source.html")).href, { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: path.join(root, "assets/chatretiree-for-organizations.pdf"), format: "Letter", printBackground: true,
    margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  if (process.argv[2]) await page.screenshot({ path: process.argv[2] });
  await browser.close();
  console.log("made");
})();
