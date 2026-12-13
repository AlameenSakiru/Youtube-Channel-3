// Render branding HTML files to PNG at exact sizes: node render.js <srcdir> <outdir>
const { chromium } = require('playwright');
const path = require('path');
const [src, out] = process.argv.slice(2);
const jobs = [
  ['profile.html', 'profile_800x800.png', 800, 800, true],
  ['watermark.html', 'watermark_150x150.png', 150, 150, true],
  ['banner.html', 'banner_2560x1440.png', 2560, 1440, false],
  ['banner_guide.html', 'banner_safe_area_preview.png', 2560, 1440, false],
  ['thumb_overlay.html', 'thumbnail_overlay_1280x720.png', 1280, 720, true],
  ['thumb_example.html', 'thumbnail_example_1280x720.png', 1280, 720, false],
];
(async () => {
  const browser = await chromium.launch();
  for (const [f, o, w, h, transparent] of jobs) {
    const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await page.goto('file://' + path.resolve(src, f));
    await page.waitForTimeout(200);
    await page.screenshot({ path: path.resolve(out, o), omitBackground: transparent, clip: { x: 0, y: 0, width: w, height: h } });
    await page.close();
    console.log('wrote', o);
  }
  await browser.close();
})();
