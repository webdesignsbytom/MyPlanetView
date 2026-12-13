// Repeated scroll and graphics tests of the map page, in one browser on one site.
// It only opens panels and tickets, scrolls them (wheel, scroll bar), presses Escape, pauses
// the sea's animation inside the page and, for the "dose" plan, adds see-through animated
// layers inside the page. Nothing is saved to the server. On mock mode it sets the viewer's
// own map style in this test browser's storage.
// Usage: node campaign.mjs --browser chrome|msedge|chromium|firefox --site live|mock
//                          --plan main|dose|controls|shared|small --reps 3 [--tag x]
import { pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
import { spawnSync } from 'node:child_process';

const argv = process.argv.slice(2);
const opt = {};
for (let i = 0; i < argv.length; i++) if (argv[i].startsWith('--')) opt[argv[i].slice(2)] = argv[i + 1];
const BROWSER = opt.browser;
const SITE = opt.site;
const PLAN = opt.plan;
const REPS = Number(opt.reps || 3);
const VARIATIONS = opt.variations === '1';
const DEVTOOLS = opt.devtools === '1';
const OLD_SEA = opt.oldSea === '1';
const TAG = opt.tag || `${BROWSER}-${SITE}-${PLAN}${VARIATIONS ? '-trials' : ''}${DEVTOOLS ? '-devtools' : ''}${OLD_SEA ? '-oldsea' : ''}`;
const OUT = 'C:/Users/User/AppData/Local/Temp/claude/s/193080717140/scratchpad';
const CLIENT = 'C:/Users/User/Documents/WorkTop/Projects/ProjectWorld/client';
const GPU_LOG = path.join(OUT, 'gpu-samples.jsonl');
const RESULTS = path.join(OUT, opt.results || 'campaign-results.jsonl');
const USER_CHROME_GPU = 21252;
const BASE = SITE === 'live' ? 'https://myplanetview.netlify.app' : 'http://localhost:5174';
const SETTINGS_KEY = 'myPlanetViewMapSettings';
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), `[${TAG}]`, ...a);

const pw = await import(pathToFileURL(path.join(CLIENT, 'node_modules/playwright/index.mjs')).href);

// ── The browser ──
const profileDir = SITE === 'live' && BROWSER === 'chrome' && !VARIATIONS ? path.join(OUT, 'pw-chrome-profile') : path.join(OUT, `pw-${BROWSER}-${SITE}${VARIATIONS ? '-trials' : ''}-profile`);
const chromeArgs = ['--use-angle=d3d11', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--window-position=0,0', '--window-size=1920,1040'];
let context;
if (BROWSER === 'firefox') {
  context = await pw.firefox.launchPersistentContext(profileDir, { channel: 'moz-firefox', headless: false, viewport: null });
} else {
  const channel = BROWSER === 'chrome' ? 'chrome' : BROWSER === 'msedge' ? 'msedge' : undefined;
  const launchOpts = { headless: false, channel, viewport: null, args: DEVTOOLS ? [...chromeArgs, '--auto-open-devtools-for-tabs'] : chromeArgs };
  // Chrome's own experiments: let it fetch Google's field-trial seed, which the test tool blocks
  if (VARIATIONS) launchOpts.ignoreDefaultArgs = ['--disable-field-trial-config', '--disable-background-networking', '--disable-component-update'];
  const hasSeed = () => { try { return /variations_compressed_seed|variations_seed/.test(fs.readFileSync(path.join(profileDir, 'Local State'), 'utf8')); } catch { return false; } };
  if (VARIATIONS && !hasSeed()) {
    log('fetching the field-trial seed (first launch, 75 s)');
    const warm = await pw.chromium.launchPersistentContext(profileDir, launchOpts);
    const wp = warm.pages()[0] || (await warm.newPage());
    await wp.goto('chrome://version');
    await wp.waitForTimeout(75000);
    await warm.close();
    log('seed saved:', hasSeed());
  }
  context = await pw.chromium.launchPersistentContext(profileDir, launchOpts);
}
const page = context.pages()[0] || (await context.newPage());

// The processes of this test browser, found by its profile folder in their command lines
function myProcesses() {
  const r = spawnSync('powershell.exe', ['-NoProfile', '-Command', "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe' or Name='msedge.exe' or Name='firefox.exe'\" | Select-Object ProcessId,ParentProcessId,Name,CommandLine | ConvertTo-Json -Compress"], { encoding: 'utf8', maxBuffer: 1e8 });
  const all = JSON.parse(r.stdout || '[]');
  const want = profileDir.replace(/\\/g, '/').toLowerCase();
  const roots = all.filter((p) => (p.CommandLine || '').replace(/\\/g, '/').toLowerCase().includes(want));
  const ids = new Set(roots.map((p) => p.ProcessId));
  let grew = true;
  while (grew) {
    grew = false;
    for (const p of all) if (!ids.has(p.ProcessId) && ids.has(p.ParentProcessId)) { ids.add(p.ProcessId); grew = true; }
  }
  return [...ids];
}
let pids = myProcesses();
log('test browser processes:', pids.length);

function placeWindow(mode = 'max', w = 960, h = 1032) {
  const r = spawnSync('powershell.exe', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', path.join(OUT, 'winplace.ps1'), '-Pids', pids.join(','), '-Mode', mode, '-W', String(w), '-H', String(h)], { encoding: 'utf8' });
  return (r.stdout || '').trim();
}
const WINDOW = PLAN === 'shared' || PLAN === 'afterPair' ? ['size', 960, 1032] : PLAN === 'small' ? ['size', 1280, 800] : ['max'];

function gpuBetween(t1, t2) {
  const set = new Set(pids.map(String));
  const rows = fs
    .readFileSync(GPU_LOG, 'utf8')
    .trim()
    .split('\n')
    .map((l) => {
      try {
        return JSON.parse(l);
      } catch {
        return null;
      }
    })
    .filter((r) => r && r.t > t1 + 1000 && r.t <= t2 + 300);
  if (!rows.length) return null;
  const mine = rows.map((r) => Object.entries(r.p).filter(([k]) => set.has(k)).reduce((a, [, v]) => a + v, 0));
  const user = rows.map((r) => r.p[USER_CHROME_GPU] || 0);
  const total = rows.map((r) => Object.values(r.p).reduce((a, v) => a + v, 0));
  const avg = (xs) => Math.round((10 * xs.reduce((a, x) => a + x, 0)) / xs.length) / 10;
  return { mine: avg(mine), mineMax: Math.round(Math.max(...mine)), userChrome: avg(user), total: avg(total), totalMax: Math.round(Math.max(...total)), samples: rows.length };
}

// ── In the page: frames, long tasks, scrolls ──
await context.addInitScript(
  ({ settingsKey, mock, oldSea }) => {
    if (oldSea) {
      const css = '@keyframes ocean-mid-old{0%{opacity:0}40%{opacity:1}75%{opacity:1;animation-timing-function:step-start}100%{opacity:0}}@keyframes ocean-deep-old{0%,40%{opacity:0}75%{opacity:1}100%{opacity:0}}.animate-ocean::before{animation-name:ocean-mid-old!important;animation-play-state:running!important}.animate-ocean::after{animation-name:ocean-deep-old!important;animation-play-state:running!important}';
      const add = () => { const st = document.createElement('style'); st.setAttribute('data-old-sea', ''); st.textContent = css; (document.head || document.documentElement).append(st); };
      if (document.documentElement) add(); else document.addEventListener('DOMContentLoaded', add);
    }
    try {
      if (!localStorage.getItem('CookiePolicy')) localStorage.setItem('CookiePolicy', JSON.stringify({ analytics: 'denied', version: '1.1.0', timestamp: new Date().toISOString() }));
      for (const k of ['mpv:mapTipsShown', 'mpv:quickFillShown', 'mpv:lookBackShown']) sessionStorage.setItem(k, '1');
      if (mock) {
        localStorage.setItem('mpv:memberSamples', 'off');
        const saved = JSON.parse(localStorage.getItem(settingsKey) || '{}') || {};
        localStorage.setItem(settingsKey, JSON.stringify({ ...saved, showCelebrations: false, christmasAsked: new Date().getFullYear() }));
      }
    } catch {}
    const types = (typeof PerformanceObserver !== 'undefined' && PerformanceObserver.supportedEntryTypes) || [];
    window.__mStart = () => {
      const s = { t0: performance.now(), frames: [], lt: [], loaf: 0, loafRenderMs: 0, scrolls: [], stop: false, pressAt: null };
      window.__m = s;
      if (types.includes('longtask')) {
        s.po = new PerformanceObserver((l) => {
          for (const e of l.getEntries()) if (e.startTime >= s.t0) s.lt.push(Math.round(e.duration));
        });
        s.po.observe({ type: 'longtask' });
      }
      if (types.includes('long-animation-frame')) {
        s.lo = new PerformanceObserver((l) => {
          for (const e of l.getEntries()) if (e.startTime >= s.t0) s.loaf++;
        });
        s.lo.observe({ type: 'long-animation-frame' });
      }
      s.onScroll = (e) => {
        if (e.target instanceof Element) s.scrolls.push(performance.now() - s.t0);
      };
      document.addEventListener('scroll', s.onScroll, { capture: true, passive: true });
      const tick = (now) => {
        s.frames.push(now - s.t0);
        if (!s.stop) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    };
    window.__mPress = () => (window.__m.pressAt = performance.now() - window.__m.t0);
    window.__mStop = () => {
      const s = window.__m;
      s.stop = true;
      s.po?.disconnect();
      s.lo?.disconnect();
      document.removeEventListener('scroll', s.onScroll, { capture: true });
      const gaps = [];
      for (let i = 1; i < s.frames.length; i++) gaps.push(s.frames[i] - s.frames[i - 1]);
      const span = (s.frames[s.frames.length - 1] || 1) - (s.frames[0] || 0);
      const first = s.pressAt == null ? null : s.scrolls.find((x) => x >= s.pressAt);
      return {
        fps: Math.round((1000 * Math.max(0, s.frames.length - 1)) / (span || 1)),
        stalledMs: Math.round(gaps.filter((g) => g > 60).reduce((a, g) => a + g, 0)),
        worstMs: Math.round(Math.max(0, ...gaps)),
        framesOver100: gaps.filter((g) => g > 100).length,
        longTasks: s.lt.sort((a, b) => b - a).slice(0, 6),
        longTaskMs: s.lt.reduce((a, x) => a + x, 0),
        loaf: s.loaf,
        scrollEvents: s.scrolls.length,
        firstScrollMs: first == null ? null : Math.round(first - s.pressAt),
        lastScrollAt: s.scrolls.length ? Math.round(s.scrolls[s.scrolls.length - 1]) : null,
      };
    };
    window.__idleFps = async (ms) => {
      const fr = [];
      const t0 = performance.now();
      await new Promise((done) => {
        const tick = (now) => {
          fr.push(now);
          if (now - t0 < ms) requestAnimationFrame(tick);
          else done();
        };
        requestAnimationFrame(tick);
      });
      return Math.round(fr.length / (ms / 1000));
    };
    window.__scroller = () => {
      const root = document.querySelector('[data-map-panels]') || document.querySelector('[role="dialog"]');
      if (!root) return null;
      let best = null;
      for (const el of root.querySelectorAll('*')) {
        const cs = getComputedStyle(el);
        const rr = el.getBoundingClientRect();
        const onScreen = rr.width > 60 && rr.height > 100 && rr.left >= 0 && rr.right <= innerWidth && rr.top >= 0 && rr.bottom <= innerHeight;
        if (onScreen && /(auto|scroll)/.test(cs.overflowY) && el.scrollHeight > el.clientHeight + 2 && (!best || el.clientHeight > best.clientHeight)) best = el;
      }
      return best;
    };
    window.__barPoints = () => {
      const el = window.__scroller();
      if (!el) return { why: 'no scroller' };
      el.scrollTop = 0;
      const bar = el.offsetWidth - el.clientWidth;
      const r = el.getBoundingClientRect();
      const x = Math.min(innerWidth - 2, bar >= 4 ? r.right - bar / 2 : r.right - 5);
      const thumb = Math.max(20, (el.clientHeight * el.clientHeight) / el.scrollHeight);
      const thumbY = r.top + thumb / 2 + 2;
      const trackY = Math.min(r.bottom - 30, r.top + thumb + 60);
      const hit = document.elementFromPoint(x, thumbY);
      return { x, thumbY, trackY, maxY: Math.min(innerHeight - 2, r.bottom - 2), room: Math.max(40, r.height - 80), bar, hitIsScroller: hit === el, wheelX: r.left + r.width / 2, wheelY: r.top + Math.min(r.height / 2, 300) };
    };
    window.__sea = (paused) => {
      let n = 0;
      for (const a of document.getAnimations()) if (/ocean/.test(a.animationName || '')) { paused ? a.pause() : a.play(); n++; }
      return n;
    };
    window.__load = (n) => {
      document.querySelectorAll('[data-test-load]').forEach((e) => e.remove());
      if (!document.getElementById('test-load-style')) {
        const st = document.createElement('style');
        st.id = 'test-load-style';
        st.textContent = '@keyframes test-load{from{opacity:.3}to{opacity:1}}';
        document.head.append(st);
      }
      for (let i = 0; i < n; i++) {
        const d = document.createElement('div');
        d.setAttribute('data-test-load', '');
        d.style.cssText = `position:fixed;inset:0;pointer-events:none;z-index:1;background:rgba(0,0,0,0.015);animation:test-load ${1.7 + i * 0.13}s infinite alternate`;
        document.body.append(d);
      }
      return n;
    };
  },
  { settingsKey: SETTINGS_KEY, mock: SITE === 'mock', oldSea: OLD_SEA },
);

// ── Helpers ──
async function mapReady() {
  await page.waitForFunction(() => !document.querySelector('[data-map-loading]') && document.querySelector('nav[aria-label="Map tools"]'), null, { timeout: SITE === 'mock' ? 240_000 : 90_000 });
}
async function openMap() {
  await page.goto(`${BASE}/map`, { timeout: 240_000 });
  await page.waitForTimeout(3000);
  if (/\/(login|sign-in)/i.test(new URL(page.url()).pathname)) throw new Error('not signed in');
  await mapReady();
}
async function closeAll() {
  for (let i = 0; i < 4; i++) {
    const open = await page.evaluate(() => !!(document.querySelector('[data-map-panels]')?.children.length || document.querySelector('[role="dialog"]')));
    if (!open) break;
    await page.keyboard.press('Escape');
    await page.waitForTimeout(400);
  }
  await page.waitForTimeout(700);
}
async function ensureDrawing() {
  for (let i = 0; i < 20; i++) {
    const fps = await page.evaluate(() => window.__idleFps(500));
    if (fps >= 30) return true;
    log(`window not drawing (${fps} fps); placing it on top again`);
    pids = myProcesses();
    placeWindow(...WINDOW);
    await page.waitForTimeout(1500);
  }
  return false;
}
const toolButton = (label) => page.locator(`nav[aria-label="Map tools"] button[aria-label="${label}"]:visible`).first();
const rowsLocator = '[data-map-panels] li > button:first-child';
async function openCountryList() {
  const t = Date.now();
  await toolButton('Country list').click();
  await page.locator(rowsLocator).first().waitFor({ timeout: 30_000 });
  return Date.now() - t;
}
async function openTicket(country) {
  await openCountryList();
  await page.waitForTimeout(500);
  const row = page.locator(rowsLocator, { hasText: new RegExp(`^${country}$`) }).first();
  await row.scrollIntoViewIfNeeded();
  await page.waitForTimeout(300);
  const t = Date.now();
  await row.click();
  await page.waitForFunction(() => document.querySelectorAll('[data-map-panels] li > button:first-child').length < 50 && document.querySelector('[data-map-panels]')?.children.length, null, { timeout: 30_000 });
  return Date.now() - t;
}
const sleepUntil = async (t) => {
  const w = t - Date.now();
  if (w > 0) await new Promise((r) => setTimeout(r, w));
};
async function thumbDrag(p) {
  await page.mouse.move(p.x, p.thumbY);
  await page.evaluate(() => window.__mPress());
  await page.mouse.down();
  const moves = [];
  const t0 = Date.now();
  for (let i = 1; i <= 250; i++) {
    const s = Date.now();
    await page.mouse.move(p.x + (i % 3) - 1, Math.min(p.maxY, p.thumbY + p.room * Math.sin((Math.PI * i) / 250)));
    moves.push(Date.now() - s);
    await sleepUntil(t0 + i * 16);
  }
  await page.mouse.up();
  return { slowestMoveMs: Math.max(...moves), movesOver100: moves.filter((m) => m > 100).length, dragMs: Date.now() - t0 };
}
async function trackHold(p) {
  await page.mouse.move(p.x, p.trackY);
  await page.evaluate(() => window.__mPress());
  await page.mouse.down();
  await page.waitForTimeout(2500);
  await page.mouse.up();
  return {};
}
async function wheel(p) {
  await page.mouse.move(p.wheelX, p.wheelY);
  await page.evaluate(() => window.__mPress());
  const t0 = Date.now();
  let slowest = 0;
  for (let i = 0; i < 60; i++) {
    const s = Date.now();
    await page.mouse.wheel(0, i < 30 ? 100 : -100);
    slowest = Math.max(slowest, Date.now() - s);
    await sleepUntil(t0 + (i + 1) * 50);
  }
  return { slowestMoveMs: slowest };
}

// One measured run: prepare (open things), then measure the action
async function run(scenario, mode, extra = {}) {
  await closeAll();
  if (!(await ensureDrawing())) return { error: 'window not drawing' };
  const seaLayers = mode === 'site' ? await page.evaluate(() => document.getAnimations().filter((a) => /ocean/.test(a.animationName || '')).length) : await page.evaluate((m) => window.__sea(m === 'paused'), mode);
  await page.mouse.move(3, 3);
  let openMs = null;
  if (scenario.startsWith('cl')) openMs = await openCountryList();
  if (scenario.startsWith('ru')) openMs = await openTicket('Russia');
  await page.waitForTimeout(scenario === 'rest' ? 1500 : 1000);
  let p = null;
  if (scenario !== 'rest' && scenario !== 'clRest') {
    p = await page.evaluate(() => window.__barPoints());
    if (p.why) return { error: p.why, openMs };
  }
  const t1 = Date.now();
  await page.evaluate(() => window.__mStart());
  const seaState = await page.evaluate(() => document.getAnimations().filter((a) => /ocean/.test(a.animationName || '')).map((a) => `${a.animationName}:${a.playState}`).join(','));
  let action = {};
  if (scenario === 'rest' || scenario === 'clRest') await page.waitForTimeout(6000);
  else if (scenario.endsWith('Drag')) action = await thumbDrag(p);
  else if (scenario.endsWith('Track')) action = await trackHold(p);
  else if (scenario.endsWith('Wheel')) action = await wheel(p);
  await page.waitForTimeout(1500);
  const m = await page.evaluate(() => window.__mStop());
  const t2 = Date.now();
  await page.waitForTimeout(1300);
  const gpu = gpuBetween(t1, t2);
  return { ...m, ...action, openMs, seaLayers, seaState, bar: p?.bar, hitIsScroller: p?.hitIsScroller, gpu, ...extra };
}

function record(row) {
  fs.appendFileSync(RESULTS, JSON.stringify({ at: new Date().toISOString(), tag: TAG, browser: BROWSER, site: SITE, plan: PLAN, trials: VARIATIONS, devtools: DEVTOOLS, ...row }) + '\n');
  const g = row.gpu ? `gpu mine ${row.gpu.mine}% (max ${row.gpu.mineMax}) user ${row.gpu.userChrome}% total ${row.gpu.total}%` : 'gpu ?';
  log(`${row.scenario}/${row.mode}${row.layers != null ? `/+${row.layers}` : ''} rep ${row.rep} | fps ${row.fps} | stalled ${row.stalledMs} | worst ${row.worstMs} | LT ${row.longTaskMs ?? '-'} | scrolls ${row.scrollEvents} first ${row.firstScrollMs} | slowest input ${row.slowestMoveMs ?? '-'} | ${g}${row.error ? ' | ERROR ' + row.error : ''}`);
}

async function setStyle(style) {
  await page.evaluate(
    ({ key, style }) => {
      const saved = JSON.parse(localStorage.getItem(key) || '{}') || {};
      localStorage.setItem(key, JSON.stringify({ ...saved, style }));
    },
    { key: SETTINGS_KEY, style },
  );
  await openMap();
  await page.waitForTimeout(SITE === 'mock' ? 15000 : 6000);
  return page.evaluate(() => document.querySelector('[data-map-style]')?.getAttribute('data-map-style'));
}

// ── The plans ──
try {
  if (PLAN === 'seaSteps') {
    // Plain pages, no site code: the sea as it is now against stepped versions of it
    const { staircase, jumpTimes, STEPS } = await import(pathToFileURL(path.join(OUT, 'seaSteps.mjs')).href);
    await page.goto('about:blank');
    placeWindow(...WINDOW);
    const colours = { sea: '#1d9dda', mid: '#0056b3', deep: '#042d58' };
    const base = `body{margin:0}.sea{position:fixed;inset:0;background:${colours.sea};contain:layout}.sea::before,.sea::after{content:'';position:absolute;inset:0;z-index:-1;pointer-events:none;opacity:0}.sea::before{background:${colours.mid}}.sea::after{background:${colours.deep}}`;
    const frames = (rise, deepen, clear) => `@keyframes m{0%{opacity:0;${rise}}40%{opacity:1}75%{opacity:1;animation-timing-function:step-start}100%{opacity:0}}@keyframes d{0%{opacity:0}40%{opacity:0;${deepen}}75%{opacity:1;${clear}}100%{opacity:0}}`;
    const anim = '.sea::before{animation:m 30s infinite}.sea::after{animation:d 30s infinite}';
    const fn = (f) => `animation-timing-function:${f}`;
    // The timer's events: [ms into the cycle, mid opacity, deep opacity]
    const ev = [[0, 0, 0]];
    jumpTimes(STEPS.rise).forEach((t, i) => ev.push([12000 * t, (i + 1) / STEPS.rise, 0]));
    jumpTimes(STEPS.deepen).forEach((t, i) => ev.push([12000 + 10500 * t, 1, (i + 1) / STEPS.deepen]));
    ev.push([22500, 0, 1]);
    jumpTimes(STEPS.clear).forEach((t, i) => ev.push([22500 + 7500 * t, 0, 1 - (i + 1) / STEPS.clear]));
    const jsPage = `<style>${base}.sea::before{opacity:var(--m,0)}.sea::after{opacity:var(--d,0)}</style><div class="sea" id="s"></div><script>const ev=${JSON.stringify(ev.map((e) => [Math.round(e[0]), +e[1].toFixed(4), +e[2].toFixed(4)]))};const el=document.getElementById('s');const t0=performance.now();let i=0;function go(){const now=(performance.now()-t0)%30000;let k=0;while(k+1<ev.length&&ev[k+1][0]<=now)k++;el.style.setProperty('--m',ev[k][1]);el.style.setProperty('--d',ev[k][2]);const next=k+1<ev.length?ev[k+1][0]:30000;setTimeout(go,Math.max(4,next-now+1));}go();</script>`;
    const pages = {
      still: `<style>${base}</style><div class="sea"></div>`,
      smooth: `<style>${base}${anim}${frames('', '', '')}</style><div class="sea"></div>`,
      paused: `<style>${base}${anim}.sea::before,.sea::after{animation-play-state:paused}${frames('', '', '')}</style><div class="sea"></div>`,
      stair: `<style>${base}${anim}${frames(fn(staircase(STEPS.rise)), fn(staircase(STEPS.deepen)), fn(staircase(STEPS.clear)))}</style><div class="sea"></div>`,
      stepsLinear: `<style>${base}${anim}${frames(fn(`steps(${STEPS.rise}, jump-end)`), fn(`steps(${STEPS.deepen}, jump-end)`), fn(`steps(${STEPS.clear}, jump-end)`))}</style><div class="sea"></div>`,
      timer: jsPage,
    };
    const length = { still: 10000, smooth: 10000, paused: 10000, stair: 30000, stepsLinear: 30000, timer: 30000 };
    for (let rep = 1; rep <= REPS; rep++) {
      for (const [name, html] of Object.entries(pages)) {
        await page.goto('data:text/html,' + encodeURIComponent(html));
        await page.waitForTimeout(800);
        await ensureDrawing();
        const t1 = Date.now();
        await page.evaluate(() => window.__mStart?.());
        await page.waitForTimeout(length[name]);
        const m = (await page.evaluate(() => window.__mStop?.())) || {};
        const t2 = Date.now();
        await page.waitForTimeout(1300);
        const { fps, stalledMs, worstMs } = m;
        record({ scenario: `sea:${name}`, mode: '-', rep, fps, stalledMs, worstMs, gpu: gpuBetween(t1, t2) });
      }
    }
  } else if (PLAN === 'after' || PLAN === 'afterPair') {
    await openMap();
    log(placeWindow(...WINDOW));
    if (SITE === 'mock') log('style now', await setStyle('animated'));
    placeWindow(...WINDOW);
    await page.waitForTimeout(SITE === 'mock' ? 20000 : 8000);
    const env = await page.evaluate(() => ({ ua: navigator.userAgent, viewport: [innerWidth, innerHeight], style: document.querySelector('[data-map-style]')?.getAttribute('data-map-style'), sea: document.querySelector('[data-sea]')?.getAttribute('data-sea'), oldSea: !!document.querySelector('style[data-old-sea]'), easing: document.getAnimations().filter((a) => /ocean/.test(a.animationName || '')).map((a) => a.animationName + ' ' + a.effect.getKeyframes().map((k) => k.easing.slice(0, 12)).join('|')) }));
    log('env', JSON.stringify(env));
    record({ scenario: 'env', mode: '-', rep: 0, env });
    const scenarios = PLAN === 'after' ? ['rest', 'clRest', 'clDrag', 'ruDrag'] : ['rest', 'clDrag', 'ruDrag'];
    for (let rep = 1; rep <= REPS; rep++) {
      for (const scenario of scenarios) {
        let r;
        try {
          r = await run(scenario, 'site');
        } catch (e) {
          r = { error: e.message.slice(0, 200) };
        }
        record({ scenario, mode: OLD_SEA ? 'oldSea' : 'site', rep, ...r });
      }
    }
  } else if (PLAN === 'controls') {
    // Plain pages, no site code: what the browser itself spends on a full-screen animated sea
    await page.goto('about:blank');
    placeWindow(...WINDOW);
    const pages = {
      still: '<body style="margin:0;background:#1d9dda;height:100vh"></body>',
      seaLayers: `<style>body{margin:0}.sea{position:fixed;inset:0;background:#1d9dda;contain:layout;isolation:isolate}.sea::before,.sea::after{content:'';position:absolute;inset:0;z-index:-1;pointer-events:none;opacity:0}.sea::before{background:#1a8cc4;animation:m 30s infinite}.sea::after{background:#167aac;animation:d 30s infinite}@keyframes m{0%{opacity:0}40%{opacity:1}75%{opacity:1;animation-timing-function:step-start}100%{opacity:0}}@keyframes d{0%,40%{opacity:0}75%{opacity:1}100%{opacity:0}}</style><div class="sea"></div>`,
      oneLayer: `<style>body{margin:0;background:#1d9dda}.l{position:fixed;inset:0;background:#167aac;animation:a 3s infinite alternate}@keyframes a{from{opacity:0}to{opacity:1}}</style><div class="l"></div>`,
    };
    for (let rep = 1; rep <= REPS; rep++) {
      for (const [name, html] of Object.entries(pages)) {
        await page.goto('data:text/html,' + encodeURIComponent(html));
        await page.waitForTimeout(1500);
        await ensureDrawing();
        const t1 = Date.now();
        await page.evaluate(() => window.__mStart?.());
        await page.waitForTimeout(6000);
        const m = (await page.evaluate(() => window.__mStop?.())) || {};
        const t2 = Date.now();
        await page.waitForTimeout(1300);
        record({ scenario: `control:${name}`, mode: '-', rep, ...m, gpu: gpuBetween(t1, t2) });
      }
    }
  } else {
    await openMap();
    log(placeWindow(...WINDOW));
    await page.waitForTimeout(SITE === 'mock' ? 25000 : 8000);
    const env = await page.evaluate(() => ({ ua: navigator.userAgent, viewport: [innerWidth, innerHeight], style: document.querySelector('[data-map-style]')?.getAttribute('data-map-style'), nodes: document.getElementsByTagName('*').length }));
    if (BROWSER !== 'firefox') {
      try {
        const info = await context.newPage();
        await info.goto('chrome://version');
        env.variations = await info.evaluate(() => (document.querySelector('#variations-list, #variations-section')?.textContent || '').trim().split(/\s+/).length);
        env.commandLine = await info.evaluate(() => (document.querySelector('#command_line')?.textContent || '').match(/--(enable|disable)-features=[^ ]+/g));
        await info.goto('chrome://gpu');
        await info.waitForTimeout(2500);
        env.gpu = await info.evaluate(() => { const v = document.querySelector('info-view'); const t = (v?.shadowRoot || document.body).textContent.replace(/\s+/g, ' '); const i = t.indexOf('Graphics Feature Status'); return t.slice(i, i + 900); });
        await info.close();
        await page.bringToFront();
        placeWindow(...WINDOW);
      } catch (e) { env.infoError = e.message.slice(0, 200); }
    }
    log('env', JSON.stringify(env));
    record({ scenario: 'env', mode: '-', rep: 0, env });

    if (PLAN === 'main' || PLAN === 'shared' || PLAN === 'small' || PLAN === 'ab' || PLAN === 'ff') {
      const scenarios = PLAN === 'main' ? ['rest', 'clRest', 'clDrag', 'ruDrag', 'clTrack', 'clWheel'] : PLAN === 'ab' ? ['rest', 'clRest', 'clDrag'] : PLAN === 'ff' ? ['ruDrag', 'clTrack'] : ['rest', 'clDrag', 'ruDrag'];
      const modes = PLAN === 'ab' ? ['animated'] : SITE === 'mock' && (PLAN === 'main' || PLAN === 'ff') ? ['animated', 'paused', 'starry'] : ['animated', 'paused'];
      for (const mode of modes) {
        if (SITE === 'mock') {
          const style = await setStyle(mode === 'starry' ? 'starry' : 'animated');
          log('style now', style);
        }
        for (let rep = 1; rep <= REPS; rep++) {
          for (const scenario of scenarios) {
            let r;
            try {
              r = await run(scenario, mode === 'starry' ? 'animated' : mode);
            } catch (e) {
              r = { error: e.message.slice(0, 200) };
            }
            record({ scenario, mode, rep, ...r });
          }
        }
      }
    } else if (PLAN === 'dose') {
      for (let rep = 1; rep <= REPS; rep++) {
        for (const layers of [0, 3, 6, 12]) {
          for (const scenario of ['rest', 'clDrag']) {
            await page.evaluate((n) => window.__load(n), layers);
            await page.waitForTimeout(800);
            let r;
            try {
              r = await run(scenario, 'animated', { layers });
            } catch (e) {
              r = { error: e.message.slice(0, 200), layers };
            }
            record({ scenario, mode: 'animated', rep, ...r });
          }
        }
        await page.evaluate(() => window.__load(0));
      }
    }
  }
} catch (e) {
  log('STOPPED:', e.message.slice(0, 300));
  record({ scenario: 'fatal', mode: '-', rep: 0, error: e.message.slice(0, 300) });
}
await context.close();
log('done');
