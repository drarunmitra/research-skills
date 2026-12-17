// Layout check for a rendered Quarto Reveal.js deck.
//
// For every slide it opens all fragments, clicks every tab of every panel-tabset,
// measures the lowest visible element, and saves a PNG per slide and tab.
// A slide is flagged when content reaches the footer zone or leaves the viewport.
//
// Usage (decktape ships puppeteer-core, so no extra install is needed):
//   npm i -g decktape
//   export DECKTAPE_NM="$(npm root -g)/decktape/node_modules"
//   export CHROME="C:/Program Files/Google/Chrome/Application/chrome.exe"   # optional
//   node overflow_check.js <path/to/deck.html> <output-dir>
//
// Output: one JSON line per flagged slide or tab, then a summary. Exit code 1 if any flag.
// Heading-only divider slides can report a few pixels of scroll; they are ignored here.

const path = require('path');
const fs = require('fs');

const nm = process.env.DECKTAPE_NM;
if (!nm) {
  console.error('Set DECKTAPE_NM to the decktape node_modules folder (see usage).');
  process.exit(2);
}
const puppeteer = require(path.join(nm, 'puppeteer-core'));
const chrome = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const FOOTER_ZONE = 30; // px reserved at the bottom of a 720 px slide for footer and slide number

(async () => {
  const file = path.resolve(process.argv[2]);
  const out = process.argv[3];
  if (!file || !out) { console.error('Usage: node overflow_check.js <deck.html> <output-dir>'); process.exit(2); }
  fs.mkdirSync(out, { recursive: true });

  const browser = await puppeteer.launch({
    executablePath: chrome, headless: 'new', args: ['--no-sandbox'],
    defaultViewport: { width: 1280, height: 720 },
  });
  const page = await browser.newPage();
  await page.goto('file:///' + file.split('\\').join('/'), { waitUntil: 'networkidle0' });
  await page.waitForFunction('window.Reveal && Reveal.isReady()');
  const n = await page.evaluate(() => Reveal.getSlides().length);

  const measure = () => page.evaluate((footer) => {
    const s = Reveal.getCurrentSlide();
    let maxB = 0, maxR = 0, worst = '', visible = 0;
    s.querySelectorAll('*').forEach((el) => {
      const st = getComputedStyle(el);
      if (st.visibility === 'hidden' || st.display === 'none' || st.opacity === '0') return;
      const b = el.getBoundingClientRect();
      if (!b.width || !b.height) return;
      visible += 1;
      if (b.bottom > maxB) { maxB = b.bottom; worst = el.tagName + ': ' + (el.textContent || '').trim().slice(0, 40); }
      if (b.right > maxR) maxR = b.right;
    });
    const headingOnly = s.querySelectorAll('p, li, table, img, blockquote, .callout').length === 0;
    return {
      title: ((s.querySelector('h1,h2') || {}).textContent || '').trim(),
      maxB: Math.round(maxB), maxR: Math.round(maxR), worst, headingOnly,
      flag: !headingOnly && (maxB > innerHeight - footer || maxR > innerWidth),
    };
  }, FOOTER_ZONE);

  const flagged = [];
  for (let i = 0; i < n; i++) {
    await page.evaluate((i) => { const s = Reveal.getSlides()[i]; const x = Reveal.getIndices(s); Reveal.slide(x.h, x.v, 99); }, i);
    await new Promise((r) => setTimeout(r, 250));
    const tabSel = '.panel-tabset > ul > li, .panel-tabset .nav-tabs li, .panel-tabset [role=tab]';
    const nTabs = await page.evaluate((sel) => Reveal.getCurrentSlide().querySelectorAll(sel).length, tabSel);
    const states = nTabs ? Array.from({ length: nTabs }, (_, t) => t) : [null];
    for (const t of states) {
      if (t !== null) {
        await page.evaluate((sel, t) => { const el = Reveal.getCurrentSlide().querySelectorAll(sel)[t]; (el.querySelector('a,button') || el).click(); }, tabSel, t);
        await new Promise((r) => setTimeout(r, 250));
      }
      const m = await measure();
      const tag = `s-${String(i + 1).padStart(2, '0')}${t === null ? '' : '-tab' + (t + 1)}`;
      await page.screenshot({ path: path.join(out, tag + '.png') });
      if (m.flag) { flagged.push({ slide: i + 1, tab: t === null ? null : t + 1, ...m }); }
    }
  }
  for (const f of flagged) console.log(JSON.stringify(f));
  console.log(`checked ${n} slides, flagged ${flagged.length}. Screenshots in ${out}`);
  await browser.close();
  process.exit(flagged.length ? 1 : 0);
})();
