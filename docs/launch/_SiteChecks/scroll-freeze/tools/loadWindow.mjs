// A second test Chrome on the right half of the screen, kept on top, showing either the map
// (mock mode, sea animated) or a still page, for as long as the given seconds.
// Usage: node loadWindow.mjs map|still <seconds>
import { pathToFileURL } from 'node:url';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const [what, seconds] = process.argv.slice(2);
const OUT = 'C:/Users/User/AppData/Local/Temp/claude/s/193080717140/scratchpad';
const pw = await import(pathToFileURL('C:/Users/User/Documents/WorkTop/Projects/ProjectWorld/client/node_modules/playwright/index.mjs').href);
const profileDir = path.join(OUT, 'pw-load-profile');
const ctx = await pw.chromium.launchPersistentContext(profileDir, { headless: false, channel: 'chrome', viewport: null, args: ['--use-angle=d3d11', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--window-position=960,0', '--window-size=960,1032'] });
await ctx.addInitScript(() => {
  try {
    localStorage.setItem('CookiePolicy', JSON.stringify({ analytics: 'denied', version: '1.1.0', timestamp: new Date().toISOString() }));
    for (const k of ['mpv:mapTipsShown', 'mpv:quickFillShown', 'mpv:lookBackShown']) sessionStorage.setItem(k, '1');
    localStorage.setItem('mpv:memberSamples', 'off');
    const saved = JSON.parse(localStorage.getItem('myPlanetViewMapSettings') || '{}') || {};
    localStorage.setItem('myPlanetViewMapSettings', JSON.stringify({ ...saved, style: 'animated', showCelebrations: false, christmasAsked: new Date().getFullYear() }));
  } catch {}
});
const page = ctx.pages()[0] || (await ctx.newPage());
if (what === 'map') await page.goto('http://localhost:5174/map', { timeout: 240_000 });
else await page.goto('data:text/html,' + encodeURIComponent('<body style="margin:0;background:#1d9dda;height:100vh"></body>'));
const r = spawnSync('powershell.exe', ['-NoProfile', '-Command', `Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -like '*pw-load-profile*' } | Select-Object -ExpandProperty ProcessId`], { encoding: 'utf8' });
const pids = r.stdout.trim().split(/\s+/).join(',');
const place = () => spawnSync('powershell.exe', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', path.join(OUT, 'winplace.ps1'), '-Pids', pids, '-Mode', 'size', '-W', '960', '-H', '1032', '-X', '960'], { encoding: 'utf8' }).stdout.trim();
console.log('load window', what, place(), 'pids', pids);
const end = Date.now() + Number(seconds) * 1000;
while (Date.now() < end) {
  await page.waitForTimeout(20000);
  place();
}
await ctx.close();
console.log('load window closed');
