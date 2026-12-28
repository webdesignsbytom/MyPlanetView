// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 3 Dec 2026, the user's decision: the atlas look's serif is Gelasio, shipped with the site, so it
// looks the same on every device (Georgia, which the look was designed in, isn't on Android).
// Gelasio has Georgia's exact widths, so Georgia comes next: it shows while Gelasio loads.
const STYLES = path.resolve(process.cwd(), 'src/styles');
const read = (name) => fs.readFileSync(path.join(STYLES, name), 'utf8');
const fontsCss = read('fonts.css');
const indexCss = read('index.css');

function faces(family) {
  return [...fontsCss.matchAll(/@font-face\s*\{([^}]*)\}/g)]
    .map((match) => match[1])
    .filter((body) => body.includes(`font-family: '${family}'`));
}
const prop = (body, name) => body.match(new RegExp(`${name}:\\s*([^;]+);`))?.[1].trim();

describe('the atlas serif', () => {
  it('is Gelasio, then Georgia, then the other serifs', () => {
    const stack = indexCss.match(/--font-atlas:\s*([^;]+);/)?.[1];
    expect(stack).toBe(`'Gelasio', Georgia, 'Times New Roman', serif`);
  });

  it('ships an upright and an italic file, every weight from 400 to 700, as woff2', () => {
    const gelasio = faces('Gelasio');
    expect(gelasio.map((body) => prop(body, 'font-style')).sort()).toEqual(['italic', 'normal']);
    for (const body of gelasio) {
      expect(prop(body, 'font-weight')).toBe('400 700');
      expect(prop(body, 'font-display')).toBe('swap');
      const url = body.match(/url\('([^']+)'\) format\('woff2'\)/)?.[1];
      expect(url).toBeTruthy();
      const file = path.resolve(STYLES, url);
      expect(fs.existsSync(file), url).toBe(true);
      const bytes = fs.readFileSync(file);
      expect(bytes.subarray(0, 4).toString()).toBe('wOF2');
      // trimmed to Latin, as Poppins: a full file is about 170 KB
      expect(bytes.length).toBeLessThan(60_000);
    }
    expect(fs.existsSync(path.resolve(STYLES, '../assets/fonts/Gelasio/OFL.txt'))).toBe(true);
  });

  it('covers the same characters as Poppins, and Vietnamese', () => {
    const range = (body) => prop(body, 'unicode-range');
    const poppins = new Set(faces('Poppins').map(range));
    expect(poppins.size).toBe(1);
    const latin = [...poppins][0].split(', ');
    // 18 Dec 2026, the user's report: "Bắc Giang" was drawn "Bă´c Giang", ắ built from Gelasio's ă
    // and another font's accent
    const vietnamese = ['U+01A0-01A1', 'U+01AF-01B0', 'U+0300-0301', 'U+0303-0304', 'U+0308-0309', 'U+0323', 'U+0329', 'U+1EA0-1EF9', 'U+20AB'];
    for (const body of faces('Gelasio')) {
      const ranges = range(body).split(', ');
      expect(ranges).toEqual(expect.arrayContaining([...latin, ...vietnamese]));
      expect(ranges).toHaveLength(latin.length + vietnamese.length);
    }
  });

  it('has the Vietnamese letters in its files', () => {
    for (const body of faces('Gelasio')) {
      const url = body.match(/url\('([^']+)'\) format\('woff2'\)/)[1];
      const bytes = fs.readFileSync(path.resolve(STYLES, url));
      // Bigger than the Latin alone (38 and 44 KB): the 103 Vietnamese letters and marks
      expect(bytes.length).toBeGreaterThan(44_000);
    }
  });

  it('is the one font every page preloads, not TravelFont or Poppins', () => {
    const html = fs.readFileSync(path.resolve(process.cwd(), 'index.html'), 'utf8');
    const preloads = [...html.matchAll(/<link rel="preload" href="([^"]+)" as="font"/g)].map((match) => match[1]);
    expect(preloads).toEqual(['/src/assets/fonts/Gelasio/Gelasio.woff2']);
    expect(fs.existsSync(path.resolve(process.cwd(), preloads[0].slice(1)))).toBe(true);
  });

  it('is what the home page and the site’s bar set, never Georgia by name', () => {
    for (const name of ['home.css', 'siteBar.css']) {
      const css = read(name);
      expect(css, name).not.toMatch(/font-family:\s*Georgia/);
    }
    expect(read('home.css')).toMatch(/\[data-home-page\] \{[^}]*font-family: var\(--font-atlas\);/);
  });
});

// 4 Dec 2026, the user's wish: the map's text in Gelasio too (it was Poppins), and with it the
// passport's book, which keeps the map's poster look; TravelFont stays for their titles
describe('the poster look’s faces (the map and the passport’s book)', () => {
  const token = (name) => indexCss.match(new RegExp(`${name}:\\s*([^;]+);`))?.[1].trim();

  it('reads in the atlas serif, its titles in TravelFont with Gelasio behind it', () => {
    expect(token('--face-main')).toBe('var(--font-atlas)');
    expect(token('--face-travel')).toBe(`'TravelFont', var(--font-atlas)`);
  });

  // 28 Dec 2026, the user: TravelFont (SF Comic Script) is the site's for good, so it ships as
  // woff2, half the TTF's size, every glyph kept
  it('ships TravelFont as one real woff2 file, half the TTF it was made from', () => {
    const [travel, ...more] = faces('TravelFont');
    expect(more).toEqual([]);
    const url = travel.match(/url\('([^']+)'\) format\('woff2'\)/)?.[1];
    expect(url).toBe('../assets/fonts/TravelFont/SFComicScript-Bold.woff2');
    const bytes = fs.readFileSync(path.resolve(STYLES, url));
    expect(bytes.subarray(0, 4).toString('latin1')).toBe('wOF2');
    const ttf = fs.readFileSync(path.resolve(STYLES, url.replace(/\.woff2$/, '.ttf')));
    // A woff2 header's totalSfntSize: the font it unpacks to is the TTF's own size
    expect(bytes.readUInt32BE(16)).toBe(ttf.length);
    expect(bytes.length).toBeLessThan(ttf.length * 0.6);
  });

  it('names Poppins nowhere a page’s text could take it from, only in its own faces', () => {
    for (const name of fs.readdirSync(STYLES).filter((file) => file.endsWith('.css'))) {
      const css = read(name).replace(/\/\*[\s\S]*?\*\//g, '').replace(/@font-face\s*\{[^}]*\}/g, '');
      expect(css, name).not.toMatch(/Poppins/);
    }
  });
});
