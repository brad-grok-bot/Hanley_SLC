// Render firm team pages with headless Chromium (JS sites). Usage: node scripts/pw_team.js todo.json outdir
// Policy: stops on any bot wall / 403 / 429 for that site (never retries or evades).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [,, todoFile, outDir] = process.argv;
const todo = JSON.parse(fs.readFileSync(todoFile));
const KEY = /team|leader|people|about|who-we-are|our-firm|staff|management|executive|principals|partners|company/i;
const PATHS = ['team','our-team','leadership','about/team','people','about-us','about','who-we-are','leadership-team','our-people','management-team','company'];
const BLOCK = /just a moment|verifying your connection|attention required|access denied|checking your request/i;
async function grab(page, url) {
  const r = await page.goto(url, { timeout: 30000, waitUntil: 'domcontentloaded' }).catch(e => null);
  if (!r) return { status: 0 };
  await page.waitForTimeout(2500);
  const title = await page.title().catch(() => '');
  if ([403, 429, 503].includes(r.status()) || BLOCK.test(title)) return { status: r.status(), blocked: true };
  // expand "read bio" style toggles is not attempted (keeps it passive)
  const text = await page.innerText('body').catch(() => '');
  const links = await page.$$eval('a[href]', as => as.map(a => [a.href, (a.innerText || '').trim()])).catch(() => []);
  return { status: r.status(), url: page.url(), text, links };
}
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36' });
  let i = 0;
  async function worker() {
    while (i < todo.length) {
      const t = todo[i++]; const dir = path.join(outDir, t.id); fs.mkdirSync(dir, { recursive: true });
      const page = await ctx.newPage(); const seen = new Set(); let saved = 0, note = '';
      try {
        const home = await grab(page, t.url);
        if (home.blocked) { note = 'BLOCKED ' + home.status; }
        else if (home.text) {
          fs.writeFileSync(path.join(dir, 'pw_00.txt'), home.url + '\n' + home.text); saved++; seen.add(home.url.replace(/\/$/, ''));
          const host = new URL(home.url).host.replace(/^www\./, '');
          let cands = home.links.filter(([h, tx]) => { try { return new URL(h).host.replace(/^www\./, '') === host && (KEY.test(h) || KEY.test(tx)) && !/\.(pdf|jpg|png)$/i.test(h); } catch { return false; } }).map(x => x[0].split('#')[0]);
          for (const p of PATHS) cands.push(new URL(p, home.url.replace(/\/?$/, '/')).href);
          cands = [...new Set(cands)].filter(c => !seen.has(c.replace(/\/$/, ''))).slice(0, 10);
          for (const c of cands) {
            const g = await grab(page, c);
            if (g.blocked) { note = 'BLOCKED mid-crawl'; break; }
            if (g.status === 200 && g.text && g.text.length > 300 && !seen.has(g.url.replace(/\/$/, ''))) {
              seen.add(g.url.replace(/\/$/, '')); fs.writeFileSync(path.join(dir, `pw_${String(++saved).padStart(2, '0')}.txt`), g.url + '\n' + g.text);
            }
          }
        } else note = 'no text ' + home.status;
      } catch (e) { note = 'ERR ' + e.message.slice(0, 60); }
      await page.close(); console.log(t.id, saved, note);
    }
  }
  await Promise.all([worker(), worker(), worker(), worker()]);
  await browser.close();
})();
