// Makes the site's icons from its own round stamp, the passport office's (PassportOfficeStamp:
// "MY PLANET VIEW" round the top, "PASSPORT OFFICE" round the foot, a globe, "OFFICIAL" knocked
// out of a band, stars), in the atlas look's gold on its navy (the contact page's ink; 22 Dec
// 2026, the user's wish: "the stamp design we have might be a good idea"):
//   node images/src/tools/stamp-icons.mjs [outDir]      (from the repo root)
//
// It writes, into client/public/favicon/ or `outDir`:
// - favicon.svg, favicon.ico (16–64) and favicon-96x96.png: the stamp without its words (a
//   navy disc, the gold rings and the globe), as words can't be read at 16–32 px, each size
//   drawn on its own pixel grid so its lines are crisp (FAVICON_GRIDS);
// - apple-touch-icon.png (180) and the manifest's 192 and 512: the whole stamp, tilted as on the
//   site, on a navy square (opaque, as iOS fills transparency with black);
// - web-app-manifest-maskable-512x512.png: the same with the stamp inside the safe circle
//   (radius 40% of the width), for launchers that crop icons to their own shape.
// And, into client/public/brand/ (or `outDir`), the stamp as the site's logo (26 Dec 2026, the
// user's word: the stamp is the logo; the old traveller logo and its tool are gone):
// - logo.png (480): the emails' logo and the structured data's `logo` (LogoUrl, constants.js);
// - og-default.jpg (1200 × 630): the share picture of every page without its own.
//
// The stamp is drawn here as RoundStamp.jsx draws it (the 240 grid); change both together. Its
// words are set in Gelasio, the site's face, so the big icons are drawn by Chromium (the client's
// Playwright), which reads the font file; sharp draws the favicons, which have no words.
import fs from 'node:fs/promises';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const OUT = path.resolve(process.argv[2] || path.join(ROOT, 'client/public/favicon'));
const BRAND_OUT = process.argv[2] ? OUT : path.join(ROOT, 'client/public/brand');
const FONT = path.join(ROOT, 'client/src/assets/fonts/Gelasio/Gelasio.woff2');
const { chromium } = createRequire(path.join(ROOT, 'client/package.json'))('playwright');

// The atlas look's tokens (client/src/styles/index.css)
const GOLD = '#edbd64'; // --atlas-gold
const NAVY_LIGHT = '#0c3762'; // --atlas-field
const NAVY = '#04295b'; // --atlas-night
const NAVY_DEEP = '#031d37'; // --atlas-deep

// The stamp's grid (utils/layout/roundStamp.js)
const C = 120;
const TOP_R = 82;
const FOOT_R = 94;
const TILT = -8;

const round = (n) => Math.round(n * 10) / 10;
const star = (x, y, r) =>
  `M${Array.from({ length: 10 }, (_, i) => {
    const reach = i % 2 ? r * 0.42 : r;
    const deg = ((-90 + i * 36) * Math.PI) / 180;
    return `${round(x + reach * Math.cos(deg))} ${round(y + reach * Math.sin(deg))}`;
  }).join('L')}Z`;

/** The whole stamp, words and all, on the 240 grid, tilted round its centre. */
function stampSvg() {
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240">
  <defs>
    <path id="top" d="M${C - TOP_R} ${C}A${TOP_R} ${TOP_R} 0 0 1 ${C + TOP_R} ${C}"/>
    <path id="foot" d="M${C - FOOT_R} ${C}A${FOOT_R} ${FOOT_R} 0 0 0 ${C + FOOT_R} ${C}"/>
    <mask id="band">
      <rect width="240" height="240" fill="white"/>
      <text x="${C}" y="127" font-size="18" font-weight="700" text-anchor="middle" letter-spacing="0.18em" fill="black">OFFICIAL</text>
    </mask>
  </defs>
  <g transform="rotate(${TILT} ${C} ${C})" font-family="Gelasio">
    <g fill="none" stroke="${GOLD}">
      <circle cx="${C}" cy="${C}" r="112" stroke-width="5"/>
      <circle cx="${C}" cy="${C}" r="104" stroke-width="1.5"/>
      <circle cx="${C}" cy="${C}" r="72" stroke-width="1.5"/>
      <g stroke-width="1.6">
        <circle cx="${C}" cy="78" r="19" stroke-width="2.2"/>
        <path d="M101 78H139M104 68H136M104 88H136M120 59V97"/>
        <ellipse cx="${C}" cy="78" rx="7.5" ry="19"/>
        <ellipse cx="${C}" cy="78" rx="14" ry="19"/>
      </g>
    </g>
    <g fill="${GOLD}" font-weight="600" letter-spacing="0.14em">
      <text font-size="17"><textPath href="#top" startOffset="50%" text-anchor="middle">MY PLANET VIEW</textPath></text>
      <text font-size="15"><textPath href="#foot" startOffset="50%" text-anchor="middle">PASSPORT OFFICE</textPath></text>
    </g>
    <g fill="${GOLD}">
      <path d="${star(C - 88, C, 6)}"/>
      <path d="${star(C + 88, C, 6)}"/>
      <rect x="44" y="104" width="152" height="32" rx="3" mask="url(#band)"/>
      <path d="${star(98, 160, 7)}"/>
      <path d="${star(C, 158, 10)}"/>
      <path d="${star(142, 160, 7)}"/>
    </g>
  </g>
</svg>`;
}

/**
 * The favicon: the stamp without its words, on a navy disc (so it shows on light and dark tab
 * bars alike): the thick outer ring and the globe, solid gold with its lines in navy (an
 * outlined globe blurs into a grid at 16 px). The finer the size, the fewer its lines.
 *
 * Each size is drawn on its own pixel grid, one unit a pixel (22 Dec 2026, the user's wish: the
 * lines on the pixels), so every straight line fills whole rows or columns and comes out crisp,
 * not as two half-tone rows. The middle of an even size falls between two pixels, so a line
 * through it is an even width (an odd one is set half a pixel up or left), and the lines off the
 * middle come in mirror pairs on whole pixels. `ring` and `thin`: [the stroke's middle radius,
 * its width]; `globe`: its radius; `equator` and `middle` (the meridian through the middle):
 * widths; `ellipse`: the meridians either side, [rx, width], or at 16 px `meridians`, straight
 * ones [distance from the middle, width] (an ellipse that narrow shows its flat top and foot as
 * two more bars); `parallels`: [distance from the middle, width]. The 96 px one is the 48 drawn
 * twice as big, so its lines stay on the pixels.
 */
export const FAVICON_GRIDS = {
  16: { ring: [6.5, 1], globe: 4, equator: 2, meridians: [1.5, 1] },
  24: { ring: [10, 2], globe: 6, equator: 2, ellipse: [2.5, 1] },
  32: { ring: [14, 2], thin: [11.5, 1], globe: 8, equator: 2, ellipse: [4, 2] },
  48: { ring: [20.5, 3], thin: [16.5, 1], globe: 12, equator: 2, middle: 2, ellipse: [5.5, 1], parallels: [6.5, 1] },
  64: { ring: [28, 4], thin: [23, 2], globe: 16, equator: 2, middle: 2, ellipse: [8, 2], parallels: [8, 2] },
};

export function faviconSvg(size, spec = FAVICON_GRIDS[size]) {
  const c = size / 2;
  const { ring, thin, globe: r, equator, middle = 0, ellipse, meridians, parallels } = spec;
  const circle = ([radius, width]) => `<circle cx="${c}" cy="${c}" r="${radius}" stroke-width="${width}"/>`;
  const across = (y, width) => `<path d="M${c - r} ${y}H${c + r}" stroke-width="${width}"/>`;
  const onMiddle = (width) => c - (width % 2) / 2;
  const lines = [across(onMiddle(equator), equator)];
  if (middle) lines.push(`<path d="M${onMiddle(middle)} ${c - r}V${c + r}" stroke-width="${middle}"/>`);
  if (parallels) lines.push(across(c - parallels[0], parallels[1]), across(c + parallels[0], parallels[1]));
  if (ellipse) lines.push(`<ellipse cx="${c}" cy="${c}" rx="${ellipse[0]}" ry="${r}" stroke-width="${ellipse[1]}"/>`);
  for (const x of meridians ? [c - meridians[0], c + meridians[0]] : []) {
    lines.push(`<path d="M${x} ${c - r}V${c + r}" stroke-width="${meridians[1]}"/>`);
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${size} ${size}">
  <circle cx="${c}" cy="${c}" r="${c}" fill="${NAVY}"/>
  <g fill="none" stroke="${GOLD}">
    ${[ring, thin].filter(Boolean).map(circle).join('\n    ')}
  </g>
  <circle cx="${c}" cy="${c}" r="${r}" fill="${GOLD}"/>
  <g fill="none" stroke="${NAVY}">
    ${lines.join('\n    ')}
  </g>
</svg>
`;
}

// An .ico holding PNG images (every browser since IE Vista reads them)
function icoFrom(pngs) {
  const header = Buffer.alloc(6 + 16 * pngs.length);
  header.writeUInt16LE(0, 0);
  header.writeUInt16LE(1, 2);
  header.writeUInt16LE(pngs.length, 4);
  let offset = header.length;
  pngs.forEach(({ size, data }, i) => {
    const at = 6 + 16 * i;
    header.writeUInt8(size >= 256 ? 0 : size, at);
    header.writeUInt8(size >= 256 ? 0 : size, at + 1);
    header.writeUInt16LE(1, at + 4);
    header.writeUInt16LE(32, at + 6);
    header.writeUInt32LE(data.length, at + 8);
    header.writeUInt32LE(offset, at + 12);
    offset += data.length;
  });
  return Buffer.concat([header, ...pngs.map((p) => p.data)]);
}

const written = [];
async function save(name, data, dir = OUT) {
  await fs.writeFile(path.join(dir, name), data);
  written.push(`${path.relative(ROOT, path.join(dir, name)).replaceAll('\\', '/')} (${Math.round(data.length / 102.4) / 10} KB)`);
}

const pngOf = (buf) => sharp(buf).removeAlpha().png({ compressionLevel: 9 }).toBuffer();
const faviconAt = (size) => {
  const grid = FAVICON_GRIDS[size] ? size : size / 2;
  return sharp(Buffer.from(faviconSvg(grid)), { density: (72 * size) / grid })
    .resize(size, size)
    .png({ compressionLevel: 9 })
    .toBuffer();
};

/**
 * The whole stamp in the middle of a navy picture, `width` × `height` (square unless given), with
 * `share` of the shorter side across the stamp's box.
 */
async function drawIcons(targets) {
  const font = (await fs.readFile(FONT)).toString('base64');
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ deviceScaleFactor: 1 });
    const out = {};
    for (const { name, width, height = width, share } of targets) {
      const stamp = Math.min(width, height) * share;
      await page.setViewportSize({ width, height });
      await page.setContent(`<!doctype html><style>
        @font-face { font-family: Gelasio; src: url(data:font/woff2;base64,${font}) format('woff2'); font-weight: 400 700; }
        html, body { margin: 0; }
        .icon { width: ${width}px; height: ${height}px; display: grid; place-items: center;
          background: radial-gradient(circle at 50% 42%, ${NAVY_LIGHT}, ${NAVY} 55%, ${NAVY_DEEP}); }
        .icon svg { width: ${stamp}px; height: ${stamp}px; display: block; }
      </style><div class="icon">${stampSvg()}</div>`);
      await page.evaluate(async () => {
        await Promise.all([document.fonts.load('600 17px Gelasio'), document.fonts.load('700 18px Gelasio')]);
        await document.fonts.ready;
      });
      out[name] = await page.screenshot({ clip: { x: 0, y: 0, width, height } });
    }
    return out;
  } finally {
    await browser.close();
  }
}

async function main() {
  await fs.mkdir(OUT, { recursive: true });

  // Favicons: the stamp without its words
  // The SVG is the 32's grid, crisp where tabs draw it at 32 px
  await save('favicon.svg', Buffer.from(faviconSvg(32)));
  const icoPngs = [];
  for (const size of [16, 24, 32, 48, 64]) icoPngs.push({ size, data: await faviconAt(size) });
  await save('favicon.ico', icoFrom(icoPngs));
  await save('favicon-96x96.png', await faviconAt(96));

  // Phone and install icons: the whole stamp. The stamp's outer ring reaches 114.5 of the
  // grid's 120, so a box of `share` w spans 0.954 × share × w: 0.9 leaves a narrow navy rim
  // for iOS's rounded corners, and the maskable 0.82 keeps it in the safe circle (0.8 w)
  const icons = await drawIcons([
    { name: 'apple-touch-icon.png', width: 180, share: 0.9 },
    { name: 'web-app-manifest-192x192.png', width: 192, share: 0.9 },
    { name: 'web-app-manifest-512x512.png', width: 512, share: 0.9 },
    { name: 'web-app-manifest-maskable-512x512.png', width: 512, share: 0.82 },
  ]);
  for (const [name, buf] of Object.entries(icons)) await save(name, await pngOf(buf));

  // The logo (the emails, the structured data) and the default share picture, the stamp as the
  // big icons draw it; the share picture's stamp fills most of its height, so a square crop of
  // the middle (as some apps show it) keeps it whole
  const brand = await drawIcons([
    { name: 'logo.png', width: 480, share: 0.9 },
    { name: 'og-default.jpg', width: 1200, height: 630, share: 0.86 },
  ]);
  await save('logo.png', await pngOf(brand['logo.png']), BRAND_OUT);
  await save('og-default.jpg', await sharp(brand['og-default.jpg']).jpeg({ quality: 85, mozjpeg: true }).toBuffer(), BRAND_OUT);

  console.log(`Into ${path.relative(ROOT, OUT) || OUT}:`);
  for (const line of written) console.log(`  ${line}`);
}

// Run, not imported (a preview can import faviconSvg)
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((err) => {
    console.error('Making the icons failed:', err.message);
    process.exitCode = 1;
  });
}
