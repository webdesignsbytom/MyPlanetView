// The site's other pictures drawn as the share cards' tickets (24 Dec 2026, the user's wish: "can
// we redesign them to match the share cards", drawn in the picture lab, then "ship them to the live
// side replacing the old ones"): the Map Poster and its wallpapers, the year's stories, the travel
// videos' frames and the compare map, each on the navy, cream or admit one ticket (`look`, the
// person's choice: ticketLookChoice.js). The postcards' are in utils/postcards/ticketPostcard.js.
import { TICKET_PARTS as P } from '@/utils/shareCard/ticketCards';
import { canvasPng, drawMap, fittedText, loadFonts, roundedRectPath, CARD_MAP_LOOK, MAP_TOP, MAP_BOTTOM_NO_ANTARCTICA, cardLayout } from '@/utils/shareCard/drawShareCard';
import { drawCover, loadImage } from '@/utils/postcards/drawPostcard';
import { recapCardOptions } from '@/utils/recap/recap';
import { drawPictureCover, panAndZoom, VIDEO_LAYOUT } from '@/utils/travelVideos/videoDrawing';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { COMPARE_COLOURS } from '@/utils/constants/brandColours';
import { LANDMARK_ICON_FILES } from '@/utils/map/landmarkIconFiles';
import { landmarkIconKind } from '@/utils/map/landmarkIconKinds';
import { formatDay } from '@/utils/functions/dates';
import { usesUsDates } from '@/utils/functions/usDates';
import { plural, pluralCount, pluralWord } from '@/utils/functions/plural';
import { clamp } from '@/utils/functions/numbers';
import { yoursOr } from '@/utils/map/mapOwnerWords';

/** The three tickets, as the share cards have them. */
export const TICKET_LOOK_NAMES = Object.freeze([
  { look: 'navy', name: 'Navy', suffix: '' },
  { look: 'cream', name: 'Cream', suffix: 'Cream' },
  { look: 'window', name: 'Admit one', suffix: 'Window' },
]);

const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
const MONTH_NAMES = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const nameOf = (code) => COUNTRY_BY_CODE[code]?.name ?? code;

const dayOf = (iso) => {
  const d = new Date(iso);
  return { day: d.getUTCDate(), month: d.getUTCMonth(), year: d.getUTCFullYear() };
};
// "14 NOV 2026", for Americans "11/14/2026"
const shortDate = (iso) => {
  if (usesUsDates()) return formatDay(iso, { us: true });
  const { day, month, year } = dayOf(iso);
  return `${day} ${MONTHS[month]} ${year}`;
};
// "14 November 2026", for Americans "11/14/2026"
const longDate = (iso) => {
  if (usesUsDates()) return formatDay(iso, { us: true });
  const { day, month, year } = dayOf(iso);
  return `${day} ${MONTH_NAMES[month]} ${year}`;
};

async function ready() {
  await loadFonts();
  await Promise.all([document.fonts?.load?.('700 80px Gelasio'), document.fonts?.load?.('italic 400 40px Gelasio')]);
}

const pictures = new Map();
const pictureOf = (url) => {
  if (!pictures.has(url)) pictures.set(url, loadImage(url));
  return pictures.get(url);
};

function canvasOf(width, height) {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d');
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  return { canvas, ctx };
}

// The ticket's shared parts (ticketCards.js TICKET_PARTS): a look's colours, the paper behind,
// fitted words and the landscape ticket
const lookOf = P.lookOf;
const backdrop = P.backdrop;
const say = P.say;
const sideTicket = P.sideTicket;

const figureOf = (value) => (typeof value === 'number' ? value.toLocaleString('en-GB') : String(value));

// Numbers in a row across a stub (`x`, `width`): the figure, its name under it, gold rules between
function rowStats(ctx, { x, width, top, items, c, figure = 96 }) {
  const col = (width - 80) / items.length;
  items.forEach((s, i) => {
    const cx = x + 40 + col * i + col / 2;
    if (i) {
      ctx.fillStyle = c.L.rule;
      ctx.fillRect(x + 40 + col * i - 1, top + 34, 2, 140);
    }
    say(ctx, figureOf(s.value), { x: cx, y: top + 116, width: col - 40, max: figure, min: 40, colour: c.L.ink });
    say(ctx, s.label, { x: cx, y: top + 170, width: col - 30, max: 24, min: 14, colour: c.L.muted, spacing: 3 });
  });
}

// Numbers down a side stub (centred on `cx`), gold rules between
function stubStats(ctx, { cx, top, bottom, width, items, c, figure = 90 }) {
  const step = (bottom - top) / items.length;
  items.forEach((s, i) => {
    const y = top + step * i;
    if (i) {
      ctx.fillStyle = c.L.rule;
      ctx.fillRect(cx - width * 0.28, y, width * 0.56, 2);
    }
    const size = Math.min(figure, step * 0.48);
    say(ctx, figureOf(s.value), { x: cx, y: y + step * 0.56, width, max: size, min: 30, colour: c.L.ink });
    say(ctx, s.label, { x: cx, y: y + step * 0.56 + 42, width, max: 22, min: 13, colour: c.L.muted, spacing: 3 });
  });
}

// The world across an area, the places in the site's gold and burgundy, a pin on each small one
const openWorld = (ctx, area, codes, c, splitUk = false, mapStyle = null) => P.openWorld(ctx, area, { highlight: codes, splitUk: Boolean(splitUk) }, c.cream, mapStyle);

// A photo as a white-edged print, turned by `tilt` degrees, cropped to fill
function print(ctx, { cx, cy, w, h, tilt, picture }) {
  const border = Math.max(5, Math.round(w * 0.0175));
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate((tilt * Math.PI) / 180);
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.4)';
  ctx.shadowBlur = 24;
  ctx.shadowOffsetY = 10;
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(-w / 2, -h / 2, w, h);
  ctx.restore();
  if (picture) drawCover(ctx, picture, { x: -w / 2 + border, y: -h / 2 + border, w: w - border * 2, h: h - border * 2 });
  ctx.restore();
}

// A small five-pointed star
function star(ctx, x, y, r) {
  ctx.beginPath();
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + (i * Math.PI) / 5;
    const d = i % 2 ? r * 0.45 : r;
    ctx.lineTo(x + Math.cos(a) * d, y + Math.sin(a) * d);
  }
  ctx.closePath();
  ctx.fill();
}

// ── The passport's stamps ────────────────────────────────────────────────────
// 24 Dec 2026, the user's wish ("make the stamps a bit fancier", then "i want cool stamps like
// these" of the site's RoundStamp): the site's round rubber stamp drawn on canvas, on its 240 grid
// with the outer ring at 112. Two rings outside and one in, the landmark round the top and the
// country round the foot, a star either side, the landmark's icon over a band with the date
// knocked out of it, three stars under it.

// Words round a circle about the origin, `gap` between letters: along the top standing on it, or
// (`under`) along the foot hanging from it, so both read upright
function ringWords(ctx, text, r, gap, under = false) {
  const chars = [...text];
  const widths = chars.map((ch) => ctx.measureText(ch).width);
  const total = widths.reduce((a, b) => a + b + gap, -gap);
  const turn = under ? -1 : 1;
  let angle = (-turn * total) / r / 2;
  chars.forEach((ch, i) => {
    ctx.save();
    ctx.rotate(angle + (turn * widths[i]) / r / 2);
    ctx.translate(0, under ? r : -r);
    ctx.fillText(ch, 0, 0);
    ctx.restore();
    angle += (turn * (widths[i] + gap)) / r;
  });
}

// `text` in capitals at up to `size` with `spacing` em between letters, shrunk and then cut to
// fit `turn` radians of a circle of `r`; leaves the font set and returns the words and the gap
function ringFit(ctx, text, { r, size, turn, spacing, min }) {
  const room = r * turn;
  const wide = (words, s) => [...words].reduce((sum, ch) => sum + ctx.measureText(ch).width, 0) + (words.length - 1) * s * spacing;
  let s = size;
  let words = String(text).toUpperCase();
  ctx.font = `600 ${s}px Gelasio`;
  while (s > min && wide(words, s) > room) ctx.font = `600 ${(s -= 0.5)}px Gelasio`;
  while (words.length > 3 && wide(words, s) > room) words = `${words.slice(0, -2).trimEnd()}…`;
  return { words, gap: s * spacing };
}

// The landmark's icon (a white shape on a see-through ground) in the ink, fitted in `box`
function inkedIcon(ctx, icon, colour, box) {
  const scale = Math.min(box.w / icon.width, box.h / icon.height);
  const w = Math.max(1, Math.round(icon.width * scale));
  const h = Math.max(1, Math.round(icon.height * scale));
  const sheet = canvasOf(w, h).canvas;
  const g = sheet.getContext('2d');
  g.drawImage(icon, 0, 0, w, h);
  g.globalCompositeOperation = 'source-in';
  g.fillStyle = colour;
  g.fillRect(0, 0, w, h);
  ctx.drawImage(sheet, box.x + (box.w - w) / 2, box.y + (box.h - h) / 2);
}

// One stamp of radius `r` in `colour`, drawn on its own sheet (so the band's date can be knocked
// out of it, and a video draws it once): the sheet, `r` × 2.2 square, the stamp in its middle
function stampSheet({ r, colour, top, foot, band, icon }) {
  const k = r / 112;
  const size = Math.ceil(r * 2.2);
  const { canvas: sheet, ctx: g } = canvasOf(size, size);
  g.translate(size / 2, size / 2);
  g.strokeStyle = colour;
  g.fillStyle = colour;
  [
    [112, 5],
    [104, 1.5],
    [72, 1.5],
  ].forEach(([ring, width]) => {
    g.lineWidth = Math.max(1, width * k);
    g.beginPath();
    g.arc(0, 0, ring * k, 0, Math.PI * 2);
    g.stroke();
  });
  g.textAlign = 'center';
  g.textBaseline = 'alphabetic';
  const above = ringFit(g, top, { r: 82 * k, size: 17 * k, turn: Math.PI * 0.82, spacing: 0.14, min: 11 * k });
  ringWords(g, above.words, 82 * k, above.gap);
  const below = ringFit(g, foot, { r: 94 * k, size: 15 * k, turn: Math.PI * 0.62, spacing: 0.14, min: 10 * k });
  ringWords(g, below.words, 94 * k, below.gap, true);
  star(g, -88 * k, 0, 6 * k);
  star(g, 88 * k, 0, 6 * k);
  if (icon) inkedIcon(g, icon, colour, { x: -30 * k, y: -72 * k, w: 60 * k, h: 50 * k });
  else star(g, 0, -45 * k, 20 * k);
  roundedRectPath(g, -76 * k, -16 * k, 152 * k, 32 * k, 3 * k);
  g.fill();
  g.save();
  g.globalCompositeOperation = 'destination-out';
  g.textBaseline = 'middle';
  P.spaced(g, band, 0.18 * 18 * k, (text) => fittedText(g, text, { x: 0, y: 1.5 * k, width: 136 * k, max: Math.round(18 * k), min: 9, family: 'Gelasio', weight: '700' }));
  g.restore();
  star(g, -22 * k, 40 * k, 7 * k);
  star(g, 0, 38 * k, 10 * k);
  star(g, 22 * k, 40 * k, 7 * k);
  return sheet;
}

// A stamp's sheet put down at (cx, cy), turned by `tilt` degrees, at nine-tenths ink like the
// site's: `scale` and `alpha` (0 to 1) as it lands in a video
function placeStamp(ctx, sheet, { cx, cy, tilt, scale = 1, alpha = 1 }) {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate((tilt * Math.PI) / 180);
  ctx.scale(scale, scale);
  ctx.globalAlpha = 0.9 * alpha;
  ctx.drawImage(sheet, -sheet.width / 2, -sheet.height / 2);
  ctx.restore();
}

// The landmark's icon picture, or null when its kind has none yet
function stampIconOf(stamp) {
  const url = LANDMARK_ICON_FILES[landmarkIconKind({ id: stamp.landmarkId ?? '', name: stamp.name ?? '' })];
  return url ? pictureOf(url) : Promise.resolve(null);
}

// Where `n` stamps go in an area: rows of one, two or three, each a little off its place and
// turned a little, slightly different sizes. -> [{ cx, cy, r, tilt }]
function stampPlaces(area, n, seed) {
  if (!n) return [];
  const cols = n === 1 ? 1 : n <= 4 ? 2 : 3;
  const rows = Math.ceil(n / cols);
  const cw = area.width / cols;
  const ch = area.height / rows;
  const r = Math.min(cw * 0.48, ch * 0.48, 250);
  const rnd = P.rand(seed);
  return Array.from({ length: n }, (_, i) => {
    const row = Math.floor(i / cols);
    const inRow = Math.min(cols, n - row * cols);
    const col = i % cols;
    const cx = area.x + area.width / 2 + (col - (inRow - 1) / 2) * cw + (rnd() - 0.5) * cw * 0.08;
    const cy = area.y + ch * (row + 0.5) + (rnd() - 0.5) * ch * 0.08;
    return { cx, cy, r: r * (0.93 + rnd() * 0.07), tilt: -8 + (rnd() - 0.5) * 16 };
  });
}

// Each stamp's sheet and place, in turns of the look's gold and its words' colour
function stampsLaidOut(area, stamps, c, seed) {
  const colours = [c.L.sub, c.L.ink];
  return stampPlaces(area, stamps.length, seed).map((place, i) => ({ ...place, sheet: stampSheet({ r: place.r, colour: colours[i % 2], ...stamps[i] }) }));
}

// The stamps spread over an area, all down
function passportStamps(ctx, area, stamps, c, seed) {
  for (const stamp of stampsLaidOut(area, stamps, c, seed)) placeStamp(ctx, stamp.sheet, stamp);
}

// A story-shaped ticket (1,080 × 1,920) from the year cover's: the barcode and corner, the
// kicker, the big title and its tagline, the stub torn off at the foot
function storyTicket(ctx, look, { kicker, title, tagline = '', corner }) {
  const layout = cardLayout('story');
  const g = P.yearTicketBase(ctx, layout, { kicker, title, tagline, corner, trips: [] }, { look });
  const c = lookOf(look);
  const area = { x: g.x + 50, y: g.areaTop, width: g.tw - 100, height: g.areaBottom - g.areaTop };
  const finish = (items) => {
    if (items) g.drawStats(items);
    P.siteLine(ctx, { w: g.w, bottom: g.bottom, story: true, ink: g.L.siteInk });
  };
  return { g, c, area, layout, finish };
}

function storyCanvas() {
  const layout = cardLayout('story');
  return canvasOf(layout.width, layout.height);
}

// ── Wallpapers ───────────────────────────────────────────────────────────────

const mapNumbers = (map) => {
  const n = map.stats?.countries ?? map.visits.length;
  const exact = (n / (map.stats?.countriesInWorld || 195)) * 100;
  const share = exact < 10 ? Math.round(exact * 10) / 10 : Math.round(exact);
  return { n, share, items: [{ value: n, label: pluralWord(n, 'Country', 'Countries') }, { value: map.stats?.continents ?? 0, label: 'Continents' }, { value: `${share}%`, label: 'Of the world' }] };
};
const mapCodes = (map) => map.visits.map((v) => v.countryCode);

// A canvas `width` × `height` with a layout `W` × `H` scaled to fit inside it: the whole canvas's
// size in the layout's units (`full`, for the paper right across it), and `centre()` to move the
// layout to the middle (a sheet of another shape: a tall custom poster, a phone's other screens)
function fittedCanvas(width, height, W, H) {
  const { canvas, ctx } = canvasOf(Math.max(1, Math.round(width)), Math.max(1, Math.round(height)));
  const s = Math.min(width / W, height / H);
  ctx.scale(s, s);
  const full = { w: width / s, h: height / s };
  return { canvas, ctx, full, centre: () => ctx.translate((full.w - W) / 2, (full.h - H) / 2) };
}

/**
 * The map a poster or wallpaper shows, from the Map Poster's options (posterOptions.js
 * mapPosterOptions: its places, its numbers, whether the UK is split) and the title typed in.
 */
export const ticketMapOf = (poster, title = poster.title) => ({
  name: title ?? '',
  stats: poster.stats ?? null,
  visits: (poster.highlight ?? []).map((countryCode) => ({ countryCode })),
  splitUk: Boolean(poster.splitUk),
});

/**
 * A phone's wallpaper (laid out at 1,290 × 2,796, the biggest iPhone's, and drawn `width` ×
 * `height`): the world faint behind the lock screen's clock, then the ticket from just under it to
 * clear of the buttons at the foot: the name, the world (in `mapStyle`'s colours), every
 * country's name, and the numbers on the stub. -> the canvas
 */
export async function ticketPhoneWallpaperCanvas(look, map, { width = 1290, height = 2796, mapStyle = null } = {}) {
  await ready();
  const w = 1290;
  const h = 2796;
  const { canvas, ctx, full, centre } = fittedCanvas(width, height, w, h);
  const c = lookOf(look);
  const { L } = c;
  const { n, share, items } = mapNumbers(map);
  P.paper(ctx, full.w, full.h, L.bg);
  P.grain(ctx, full.w, full.h, P.INK.black, Math.round((full.w * full.h) / 9000), 31);
  centre();
  // The faint world behind the clock (the top quarter)
  ctx.save();
  ctx.translate(0, 400 - h / 2);
  P.mapBackdrop(ctx, w, h, L.mapLine, L.mapFill);
  ctx.restore();
  const x = 96;
  const tw = w - 192;
  const top = 720;
  const bottom = 2470;
  const statsTop = bottom - 230;
  const perf = statsTop - 24;
  P.drawTicket(ctx, { x, y: top, w: tw, h: bottom - top, from: L.from, to: L.to, py: perf, pr: 30 });
  P.perforation(ctx, x + 40, x + tw - 40, perf, L.perf);
  P.barcode(ctx, x + 64, top + 50, 270, 40, 5, c.strip);
  say(ctx, plural(n, 'country', 'countries'), { x: x + tw - 64, y: top + 82, width: 420, max: 28, colour: c.strip, spacing: 2, align: 'right' });
  let y = top + 170;
  if (c.window) {
    say(ctx, 'Admit one', { x: w / 2, y: top + 160, width: tw - 200, max: 36, colour: L.sub, spacing: 10 });
    y = top + 222;
  }
  say(ctx, 'My travel map', { x: w / 2, y, width: tw - 160, max: 30, colour: L.sub, spacing: 7 });
  say(ctx, map.name, { x: w / 2, y: y + 112, width: tw - 140, max: 104, min: 50, colour: L.ink });
  say(ctx, `${pluralCount(map.stats?.continents ?? 0, 'continent', 'continents')} · ${share}% of the world`, { x: w / 2, y: y + 184, width: tw - 160, max: 40, colour: L.sub, weight: 'italic 400' });
  // The world, as wide as the ticket
  const mapTop = y + 224;
  const mapH = 600;
  openWorld(ctx, { x: x + 30, y: mapTop, width: tw - 60, height: mapH }, mapCodes(map), c, map.splitUk, mapStyle);
  // Every country's name, in three columns, under a rule
  const listed = mapCodes(map).map(nameOf).sort((a, b) => a.localeCompare(b));
  const ruleY = mapTop + mapH + 40;
  ctx.fillStyle = L.rule;
  ctx.fillRect(w / 2 - 160, ruleY, 320, 2);
  say(ctx, 'The countries', { x: w / 2, y: ruleY + 62, width: tw - 200, max: 26, colour: L.sub, spacing: 6 });
  const cols = 3;
  const rows = Math.ceil(listed.length / cols);
  const listTop = ruleY + 100;
  const line = Math.min(64, (perf - 50 - listTop) / Math.max(1, rows));
  const colW = (tw - 120) / cols;
  let size = Math.floor(Math.min(38, line * 0.62));
  ctx.font = `400 ${size}px Gelasio`;
  while (size > 18 && listed.some((name) => ctx.measureText(name).width > colW - 16)) ctx.font = `400 ${--size}px Gelasio`;
  listed.forEach((name, i) => {
    const col = Math.floor(i / rows);
    say(ctx, name, { x: x + 60 + colW * col + colW / 2, y: listTop + line * (i % rows) + line * 0.7, width: colW - 16, max: size, min: 14, colour: L.ink, weight: '400' });
  });
  rowStats(ctx, { x, width: tw, top: statsTop, items, c });
  say(ctx, DISPLAY_BUSINESS_URL, { x: w / 2, y: bottom + 84, width: w - 400, max: 34, colour: L.siteInk, spacing: 3 });
  return canvas;
}

/** The phone's wallpaper as a PNG. */
export const drawTicketPhoneWallpaper = async (look, map, options) => canvasPng(await ticketPhoneWallpaperCanvas(look, map, options));

/**
 * A computer's wallpaper (laid out at 1,920 × 1,080 and drawn `width` × `height`, 3,840 × 2,160
 * for the download): a landscape ticket, the world on its face, the numbers on its stub. -> the canvas
 */
export async function ticketDesktopWallpaperCanvas(look, map, { width = 1920, height = 1080, mapStyle = null } = {}) {
  await ready();
  const w = 1920;
  const h = 1080;
  const { canvas, ctx, full, centre } = fittedCanvas(width, height, w, h);
  const c = lookOf(look);
  const { L } = c;
  const { items } = mapNumbers(map);
  backdrop(ctx, full.w, full.h, L);
  centre();
  const x = 150;
  const y = 120;
  const tw = w - 300;
  const th = h - 240;
  const stubW = 400;
  const px = x + tw - stubW;
  sideTicket(ctx, { x, y, w: tw, h: th, px, L });
  const fcx = (x + px) / 2;
  P.barcode(ctx, x + 60, y + 52, 240, 36, 5, c.strip);
  say(ctx, 'My travel map', { x: fcx, y: y + 120, width: px - x - 200, max: 28, colour: L.sub, spacing: 7 });
  say(ctx, map.name, { x: fcx, y: y + 204, width: px - x - 160, max: 84, min: 44, colour: L.ink });
  openWorld(ctx, { x: x + 50, y: y + 240, width: px - x - 100, height: th - 290 }, mapCodes(map), c, map.splitUk, mapStyle);
  const scx = px + stubW / 2;
  let sTop = y + 70;
  if (c.window) {
    say(ctx, 'Admit one', { x: scx, y: y + 92, width: stubW - 80, max: 30, colour: L.sub, spacing: 8 });
    sTop = y + 120;
  }
  stubStats(ctx, { cx: scx, top: sTop, bottom: y + th - 150, width: stubW - 80, items, c });
  P.barcode(ctx, px + 60, y + th - 128, stubW - 120, 44, 9, c.strip);
  say(ctx, DISPLAY_BUSINESS_URL, { x: scx, y: y + th - 48, width: stubW - 70, max: 20, colour: L.muted, spacing: 2 });
  return canvas;
}

/** The computer's wallpaper as a PNG. */
export const drawTicketDesktopWallpaper = async (look, map, options) => canvasPng(await ticketDesktopWallpaperCanvas(look, map, options));

// ── The map poster ──────────────────────────────────────────────────────────

/**
 * The map poster (24 Dec 2026, the user's wish: "remake the posters as well") on a landscape
 * ticket, the map on its face (in a map style's colours with `mapStyle`, ticketCards.js
 * MAP_STYLES) and on its stub the numbers and (`names`) the countries' names. Laid out at 1,414 ×
 * 1,000 and drawn `width` × `height` (a print's pixels at 300 dpi; `height` by default the
 * layout's shape), so every size keeps its look: a sheet of another shape has the paper right
 * across it and the ticket in its middle. -> the canvas
 */
export async function ticketPosterCanvas(look, map, { width = 1414, height = null, names = true, mapStyle = null, subtitle = '' } = {}) {
  await ready();
  const W = 1414;
  const H = 1000;
  const { canvas, ctx, full, centre } = fittedCanvas(width, height ?? (width * H) / W, W, H);
  const c = lookOf(look);
  const { L } = c;
  const { n, items } = mapNumbers(map);
  backdrop(ctx, full.w, full.h, L);
  centre();
  const x = 70;
  const y = 70;
  const w = W - 140;
  const h = H - 140;
  const stubW = 360;
  const px = x + w - stubW;
  sideTicket(ctx, { x, y, w, h, px, L });
  // The face: the barcode, the name, the world
  const fcx = (x + px) / 2;
  P.barcode(ctx, x + 56, y + 50, 230, 34, 5, c.strip);
  const ky = y + 122;
  say(ctx, 'My travel map', { x: fcx, y: ky, width: px - x - 200, max: 24, colour: L.sub, spacing: 7 });
  say(ctx, map.name, { x: fcx, y: ky + 80, width: px - x - 120, max: 76, min: 40, colour: L.ink });
  say(ctx, subtitle, { x: fcx, y: ky + 128, width: px - x - 160, max: 30, colour: L.sub, weight: 'italic 400' });
  const mapTop = ky + 160;
  openWorld(ctx, { x: x + 44, y: mapTop, width: px - x - 88, height: y + h - 44 - mapTop }, mapCodes(map), c, map.splitUk, mapStyle);
  // The stub: the numbers (or, with the names, the count over the countries' names), the barcode
  // and the site
  const scx = px + stubW / 2;
  let sTop = y + 44;
  if (c.window) {
    say(ctx, 'Admit one', { x: scx, y: y + 80, width: stubW - 80, max: 26, colour: L.sub, spacing: 8 });
    sTop = y + 100;
  }
  if (!names) stubStats(ctx, { cx: scx, top: sTop, bottom: y + h - 150, width: stubW - 80, items, c, figure: 80 });
  else {
    say(ctx, String(n), { x: scx, y: sTop + 74, width: stubW - 80, max: 80, colour: L.ink });
    say(ctx, pluralWord(n, 'Country', 'Countries'), { x: scx, y: sTop + 114, width: stubW - 80, max: 22, colour: L.muted, spacing: 3 });
    ctx.fillStyle = L.rule;
    ctx.fillRect(scx - (stubW - 80) * 0.28, sTop + 146, (stubW - 80) * 0.56, 2);
    const listed = mapCodes(map).map(nameOf).sort((a, b) => a.localeCompare(b));
    const rows = Math.max(1, Math.ceil(listed.length / 2));
    const listTop = sTop + 176;
    const line = Math.min(34, (y + h - 160 - listTop) / rows);
    const colW = (stubW - 76) / 2;
    // One size for every name: the biggest the longest fits at
    let size = Math.floor(Math.min(22, line * 0.66));
    ctx.font = `400 ${size}px Gelasio`;
    while (size > 11 && listed.some((name) => ctx.measureText(name).width > colW - 10)) ctx.font = `400 ${--size}px Gelasio`;
    listed.forEach((name, i) => {
      const col = Math.floor(i / rows);
      say(ctx, name, { x: px + 38 + colW * col + 4, y: listTop + line * (i % rows) + line * 0.72, width: colW - 10, max: size, min: 10, colour: L.ink, weight: '400', align: 'left' });
    });
  }
  P.barcode(ctx, px + 60, y + h - 120, stubW - 120, 40, 9, c.strip);
  say(ctx, DISPLAY_BUSINESS_URL, { x: scx, y: y + h - 46, width: stubW - 70, max: 18, colour: L.muted, spacing: 2 });
  return canvas;
}

/** The poster as a PNG. */
export const drawTicketPoster = async (look, map, options) => canvasPng(await ticketPosterCanvas(look, map, options));

/**
 * The Map Poster's picture on its ticket (MapPosterDialog): a phone's or a computer's wallpaper
 * (`wallpaper`), else the poster, `width` × `height`. -> the canvas
 */
export function ticketMapPictureCanvas({ look, map, wallpaper = null, width, height, names = true, mapStyle = null, subtitle = '' }) {
  if (wallpaper === 'phone') return ticketPhoneWallpaperCanvas(look, map, { width, height, mapStyle });
  if (wallpaper === 'desktop') return ticketDesktopWallpaperCanvas(look, map, { width, height, mapStyle });
  return ticketPosterCanvas(look, map, { width, height, names, mapStyle, subtitle });
}

// ── The year's stories (1,080 × 1,920) ───────────────────────────────────────

/**
 * One of the year's stories (recapStories.js STORY_NAMES' kinds, but the year's card) on the
 * ticket: `photos` the year's best (three drawn as prints on the photos' story), `occasion` a look
 * back's (the New Year's greeting, or a birthday's and its `age`, on the cover). `whose`
 * (utils/map/mapOwnerWords.js): a viewer's is the owner's year, "Riley’s year in travel" (2 Jan 2027,
 * the browser test run's finding 38). -> a PNG blob
 */
export async function drawTicketStory(kind, look, { recap, map, photos = [], occasion = null, age = null, whose = null }) {
  const card = recapCardOptions(recap, map, null, { whose });
  const mine = whose === null || whose === undefined ? 'my' : yoursOr(whose, { lower: true });
  const stamped = kind === 'stamps' ? (recap.stamps?.landmarks ?? []) : [];
  const [loaded, icons] = await Promise.all([
    kind === 'photos' ? Promise.all(photos.slice(0, 3).map((p) => pictureOf(p.displayUrl))) : null,
    Promise.all(stamped.map((l) => stampIconOf({ landmarkId: l.id, name: l.name }))),
    ready(),
  ]);
  const { canvas, ctx } = storyCanvas();
  const trips = recap.trips.length;
  if (kind === 'trips') {
    P.yearStackCard(
      ctx,
      cardLayout('story'),
      { ...card.ticket, kicker: 'The trips', title: pluralCount(trips, 'trip', 'trips'), tagline: recap.moments ? `and ${pluralCount(recap.moments, 'moment', 'moments')}` : '', stats: [{ value: trips, label: pluralWord(trips, 'Trip', 'Trips') }, { value: recap.moments, label: 'Moments' }, { value: recap.countries, label: 'Countries' }] },
      look,
    );
    return canvasPng(canvas);
  }
  if (kind === 'cover') {
    const birthday = occasion?.kind === 'birthday';
    const greeting = birthday
      ? `Happy birthday${occasion.name ? `, ${occasion.name}` : ''}!`
      : occasion?.kind === 'newYear'
        ? `Happy New Year! Here’s ${mine} year in travel.`
        : `${mine.charAt(0).toUpperCase()}${mine.slice(1)} year in travel`;
    const title = birthday && age ? `My year at ${age}` : String(recap.year);
    const { area, c, finish } = storyTicket(ctx, look, { kicker: map.name, title, tagline: greeting, corner: pluralCount(trips, 'trip', 'trips').toUpperCase() });
    // The world, the year's countries named under it
    openWorld(ctx, { ...area, height: area.height - 90 }, recap.places, c, map.splitUk);
    say(ctx, recap.places.map(nameOf).join('  ·  '), { x: area.x + area.width / 2, y: area.y + area.height - 20, width: area.width, max: 34, min: 20, colour: c.L.sub, weight: 'italic 400' });
    finish(card.stats);
  } else if (kind === 'places') {
    const fresh = recap.newCountries.length;
    const s = storyTicket(ctx, look, { kicker: 'The places', title: pluralCount(recap.countries, 'country', 'countries'), tagline: fresh ? `${fresh} of them new` : '', corner: pluralCount(recap.continents, 'continent', 'continents').toUpperCase() });
    P.countryTiles(ctx, s.g, { countries: card.ticket.countries }, { top: s.g.areaTop, bottom: s.g.areaBottom });
    s.finish([
      { value: recap.countries, label: 'Countries' },
      { value: fresh, label: 'New' },
      { value: recap.continents, label: 'Continents' },
    ]);
  } else if (kind === 'photos') {
    const { area, finish } = storyTicket(ctx, look, { kicker: 'The photos', title: pluralCount(recap.photos, 'photo', 'photos'), tagline: recap.videos ? `and ${pluralCount(recap.videos, 'video', 'videos')}` : '', corner: `${recap.year}` });
    const pw = area.width * 0.74;
    const ph = pw * 0.66;
    const step = (area.height - ph) / 2;
    const tilts = [-5, 3.5, -2];
    const shifts = [-60, 50, -20];
    (loaded ?? []).forEach((picture, i) => print(ctx, { cx: area.x + area.width / 2 + shifts[i], cy: area.y + ph / 2 + step * i, w: pw, h: ph, tilt: tilts[i], picture }));
    finish(recap.topCountries.slice(0, 3).map((top) => ({ value: top.photos, label: `In ${nameOf(top.countryCode)}` })));
  } else if (kind === 'stamps') {
    const landmarks = recap.stamps?.landmarks ?? [];
    const countries = new Set(landmarks.map((l) => l.countryCode)).size;
    const { area, c, finish } = storyTicket(ctx, look, { kicker: 'Landmarks stamped', title: pluralCount(recap.stamps?.count ?? 0, 'stamp', 'stamps'), tagline: `in ${pluralCount(countries, 'country', 'countries')}`, corner: `${recap.year}` });
    passportStamps(ctx, area, landmarks.map((l, k) => ({ top: l.name, foot: nameOf(l.countryCode), band: String(recap.year), icon: icons[k] })), c, 11);
    finish([
      { value: recap.stamps?.count ?? 0, label: 'Landmarks' },
      { value: countries, label: 'Countries' },
    ]);
  }
  return canvasPng(canvas);
}

// ── The travel videos (1,080 × 1,920) ────────────────────────────────────────
// Each video's frames on the ticket (24 Dec 2026, the user's wish), drawn straight on the video's
// canvas by its painter (utils/travelVideos/: the reveal, the slideshow, the passport, which keep
// their timings), and as single pictures for the picture lab.

/** A frame drawn on a canvas of its own by `draw(ctx)`, to be drawn again and again. -> the canvas */
export function frameCanvas(draw) {
  const { canvas, ctx } = storyCanvas();
  draw(ctx);
  return canvas;
}

/**
 * The map reveal with `codes` coloured in (in the order reached), its count on the title, the
 * place last reached (`latest`: `{ code, year }`) under it, or (`ending`) the words it ends on.
 * `inWorld` the countries in the world, for the share.
 */
export function revealFrame(ctx, look, { name, splitUk = false, codes, count = codes.length, latest = null, inWorld = 195, ending = null }) {
  const year = latest?.year ? String(latest.year) : '';
  const reached = latest ? `${nameOf(latest.code)}${year ? `, ${year}` : ''}` : '';
  const { area, c, finish } = storyTicket(ctx, look, { kicker: name, title: pluralCount(count, 'country', 'countries'), tagline: ending ?? reached, corner: year });
  openWorld(ctx, area, codes, c, splitUk);
  const share = (count / (inWorld || 195)) * 100;
  finish([
    { value: count, label: pluralWord(count, 'Country', 'Countries') },
    { value: `${count ? Math.max(1, share < 10 ? Math.round(share * 10) / 10 : Math.round(share)) : 0}%`, label: 'Of the world' },
    ...(year ? [{ value: year, label: 'Year' }] : []),
  ]);
}

/** The map reveal at `at` (0 to 1) of the way through: the countries so far, the latest named (the picture lab's). */
export async function drawTicketReveal(look, at, map) {
  await ready();
  const visits = [...map.visits].sort((a, b) => String(a.firstVisitedOn).localeCompare(String(b.firstVisitedOn)));
  const n = Math.max(1, Math.min(visits.length, Math.ceil(visits.length * at)));
  const latest = visits[n - 1];
  const canvas = frameCanvas((ctx) =>
    revealFrame(ctx, look, {
      name: map.name,
      splitUk: map.splitUk,
      codes: visits.slice(0, n).map((v) => v.countryCode),
      latest: { code: latest.countryCode, year: String(latest.firstVisitedOn).slice(0, 4) },
      inWorld: map.stats?.countriesInWorld,
    }),
  );
  return canvasPng(canvas);
}

// The slideshow's numbers: its photos, countries and the years they span
function slideshowNumbers(photos) {
  const codes = [...new Set(photos.map((p) => p.countryCode).filter(Boolean))];
  const years = photos.map((p) => dayOf(p.takenAt).year).filter(Number.isFinite);
  const first = years.length ? Math.min(...years) : null;
  const last = years.length ? Math.max(...years) : null;
  return {
    codes,
    span: first === null ? '' : first === last ? String(first) : `${first} – ${last}`,
    items: [
      { value: photos.length, label: pluralWord(photos.length, 'Photo', 'Photos') },
      { value: codes.length, label: pluralWord(codes.length, 'Country', 'Countries') },
      ...(first === null ? [] : [{ value: last - first + 1, label: last === first ? 'Year' : 'Years' }]),
    ],
  };
}

/** The slideshow's first slide: the world with its photos' countries, and how many. */
export function slideshowIntroFrame(ctx, look, { name, splitUk = false, photos }) {
  const { codes, span, items } = slideshowNumbers(photos);
  const { area, c, finish } = storyTicket(ctx, look, { kicker: 'A travel film', title: name, tagline: `${pluralCount(photos.length, 'photo', 'photos')} · ${pluralCount(codes.length, 'country', 'countries')}`, corner: span });
  openWorld(ctx, area, codes, c, splitUk);
  finish(items);
}

/**
 * The card before a country's photos: "Next stop", its name, the month of its first photo, its
 * shape, which stop it is (`stop` of `stops`), its photos and the day they start.
 */
export function slideshowTitleFrame(ctx, look, { code, photos, stop = 1, stops = 1 }) {
  const here = photos.filter((p) => p.countryCode === code);
  const first = here.find((p) => p.takenAt) ?? null;
  const when = first ? dayOf(first.takenAt) : null;
  const { area, c, finish } = storyTicket(ctx, look, { kicker: 'Next stop', title: nameOf(code), tagline: when ? `${MONTH_NAMES[when.month]} ${when.year}` : '', corner: `STOP ${stop} OF ${stops}` });
  P.placeShape(ctx, code, { x: area.x + 40, y: area.y + 20, w: area.width - 80, h: area.height - 40 }, { x: area.x, y: area.y, w: area.width, h: area.height }, c.shape);
  finish([{ value: here.length, label: pluralWord(here.length, 'Photo', 'Photos') }, ...(first ? [{ value: shortDate(first.takenAt).replace(/[ /]\d{4}$/, ''), label: 'Arrived' }] : [])]);
}

/** The slideshow's last slide: "The end", up to four of its photos as prints, its numbers. */
export function slideshowEndFrame(ctx, look, { name, photos, pictures = [] }) {
  const { span, items } = slideshowNumbers(photos);
  const { area, finish } = storyTicket(ctx, look, { kicker: 'The end', title: name, tagline: 'Thanks for watching', corner: span });
  const shown = pictures.filter(Boolean).slice(0, 4);
  const cols = shown.length > 1 ? 2 : 1;
  const rows = Math.ceil(shown.length / cols);
  const cw = area.width / cols;
  const ch = area.height / Math.max(1, rows);
  const rnd = P.rand(5);
  shown.forEach((picture, i) => {
    const w = cw * 0.9;
    const h = Math.min(ch * 0.9, w * 0.72);
    print(ctx, { cx: area.x + cw * ((i % cols) + 0.5), cy: area.y + ch * (Math.floor(i / cols) + 0.5), w, h, tilt: (rnd() - 0.5) * 10, picture });
  });
  finish(items);
}

/**
 * The slideshow's photo (24 Dec 2026, the user's wish: "improve this one the text is terrible"):
 * the photo across the frame, panned and zoomed (`move`, panAndZoom's), its words on a small
 * ticket at the foot, clear of a story's buttons: the photo's number (`index` of `count`), its
 * country and month on the face, the country's outline and the site on the stub.
 */
export function slideshowPhotoFrame(ctx, look, { photo, picture, index = 0, count = 1, move = undefined }) {
  const layout = VIDEO_LAYOUT;
  const c = lookOf(look);
  const { L } = c;
  ctx.fillStyle = P.INK.black;
  ctx.fillRect(0, 0, layout.width, layout.height);
  if (picture) drawPictureCover(ctx, picture, { x: 0, y: 0, width: layout.width, height: layout.height }, move);
  // A soft shade under the ticket, so it sits on the photo
  const bottom = layout.height - layout.clearBottom - 50;
  const th = 250;
  const top = bottom - th;
  const shade = ctx.createLinearGradient(0, top - 260, 0, layout.height);
  shade.addColorStop(0, 'rgba(0,0,0,0)');
  shade.addColorStop(1, 'rgba(0,0,0,0.45)');
  ctx.fillStyle = shade;
  ctx.fillRect(0, top - 260, layout.width, layout.height - top + 260);
  const tw = 880;
  const x = (layout.width - tw) / 2;
  const stubW = 240;
  const px = x + tw - stubW;
  sideTicket(ctx, { x, y: top, w: tw, h: th, px, pr: 20, L });
  const fcx = (x + px) / 2;
  const number = `Photo ${index + 1} of ${count}`;
  say(ctx, c.window ? `Admit one  ·  ${number}` : number, { x: fcx, y: top + 66, width: px - x - 80, max: 22, colour: L.sub, spacing: 5 });
  say(ctx, photo.countryCode ? nameOf(photo.countryCode) : '', { x: fcx, y: top + 154, width: px - x - 90, max: 84, min: 40, colour: L.ink });
  if (photo.takenAt && !Number.isNaN(Date.parse(photo.takenAt))) {
    const { month, year } = dayOf(photo.takenAt);
    say(ctx, `${MONTH_NAMES[month]} ${year}`, { x: fcx, y: top + 208, width: px - x - 90, max: 34, colour: L.sub, weight: 'italic 400' });
  }
  if (photo.countryCode) P.placeShape(ctx, photo.countryCode, { x: px + 44, y: top + 36, w: stubW - 88, h: 130 }, { x: px + 24, y: top + 26, w: stubW - 48, h: 150 }, c.shape);
  say(ctx, DISPLAY_BUSINESS_URL, { x: px + stubW / 2, y: top + th - 36, width: stubW - 50, max: 16, min: 10, colour: L.muted, spacing: 2 });
}

/** The photo slideshow's `kind` of slide (intro, title, end) for the picture lab. */
export async function drawTicketSlideshow(look, kind, { map, photos }) {
  const [loaded] = await Promise.all([kind === 'end' ? Promise.all(photos.map((p) => pictureOf(p.displayUrl))) : null, ready()]);
  const canvas = frameCanvas((ctx) => {
    if (kind === 'intro') slideshowIntroFrame(ctx, look, { name: map.name, splitUk: map.splitUk, photos });
    else if (kind === 'title') {
      const codes = [...new Set(photos.map((p) => p.countryCode))];
      slideshowTitleFrame(ctx, look, { code: photos[0].countryCode, photos, stop: 1, stops: codes.length });
    } else slideshowEndFrame(ctx, look, { name: map.name, photos, pictures: loaded ?? [] });
  });
  return canvasPng(canvas);
}

/** The slideshow's photo at `index` for the picture lab, halfway through its move. */
export async function drawTicketSlideshowPhoto(look, { photos, index = 0 }) {
  const photo = photos[index];
  const [picture] = await Promise.all([pictureOf(photo.displayUrl), ready()]);
  const canvas = frameCanvas((ctx) => slideshowPhotoFrame(ctx, look, { photo, picture, index, count: photos.length, move: panAndZoom(index, 0.5) }));
  return canvasPng(canvas);
}

/** A passport page's stamps as the stamp drawing wants them: the landmark, the country (and UNESCO), the day stamped. */
export const passportStampWords = (page) => {
  const country = nameOf(page.countryCode);
  return (page.stamps ?? []).map((s) => {
    const d = dayOf(s.stampedOn);
    return { top: s.name, foot: s.isUnesco ? `${country} · UNESCO` : country, band: Number.isFinite(d.year) ? shortDate(s.stampedOn) : '' };
  });
};

/** Each landmark stamp's icon picture (null where its kind has none), for `stamps` (the passport's). */
export const stampIconsOf = (stamps) => Promise.all((stamps ?? []).map(stampIconOf));

/**
 * A passport page on the ticket, without its stamps: the country, when it was entered (or lived
 * in since), which page (`index` of `count`) and its numbers. -> the room for the stamps and the
 * look's colours (`area`, `c`)
 */
export function passportPageFrame(ctx, look, { page, index = 0, count = 1 }) {
  const entered = page.enteredOn ? dayOf(page.enteredOn) : null;
  const known = entered && Number.isFinite(entered.year);
  const tagline = !known ? '' : page.status === 'LIVED' ? `Lived here since ${entered.year}` : `Entered ${longDate(page.enteredOn)}`;
  const { area, c, finish } = storyTicket(ctx, look, { kicker: 'My passport', title: nameOf(page.countryCode), tagline, corner: `PAGE ${index + 1} OF ${count}` });
  const stamps = page.stamps ?? [];
  finish([
    { value: stamps.length, label: pluralWord(stamps.length, 'Landmark', 'Landmarks') },
    { value: stamps.filter((s) => s.isUnesco).length, label: 'UNESCO' },
    ...(known ? [{ value: String(entered.year), label: page.status === 'LIVED' ? 'Since' : 'Entered' }] : []),
  ]);
  return { area, c };
}

/**
 * A passport page's stamps laid out on it (`stamps` as passportStampWords gives them, `icons`
 * their pictures), each drawn once: `[{ cx, cy, r, tilt, sheet }]` for placeStamps to put down.
 */
export const passportPageStamps = (area, c, { stamps, icons = [], seed = 3 }) => stampsLaidOut(area, stamps.map((s, k) => ({ ...s, icon: icons[k] ?? null })), c, seed);

/**
 * Stamps put down on a page, `landed(i)` (0 to 1) how far each has landed: it comes down from a
 * little bigger, fading in.
 */
export function placeStamps(ctx, laid, landed = () => 1) {
  laid.forEach((stamp, i) => {
    const p = clamp(landed(i), 0, 1);
    if (p <= 0) return;
    placeStamp(ctx, stamp.sheet, { ...stamp, scale: 1 + 0.35 * (1 - p), alpha: p });
  });
}

/** The passport video at `at` (0 to 1): its page then, the country and its stamps (the picture lab's). */
export async function drawTicketPassport(look, at, passport) {
  const pages = passport.pages;
  const i = Math.min(pages.length - 1, Math.floor(pages.length * at));
  const page = pages[i];
  const [icons] = await Promise.all([stampIconsOf(page.stamps), ready()]);
  const canvas = frameCanvas((ctx) => {
    const { area, c } = passportPageFrame(ctx, look, { page, index: i, count: pages.length });
    placeStamps(ctx, passportPageStamps(area, c, { stamps: passportStampWords(page), icons, seed: 3 + i }));
  });
  return canvasPng(canvas);
}

/**
 * The passport video's first and last frames: "My passport" over the world with its pages'
 * countries, how many pages and stamps (`ending`: the words it ends on, under the title).
 */
export function passportCoverFrame(ctx, look, { name, pages, splitUk = false, ending = null }) {
  const codes = pages.map((page) => page.countryCode);
  const stamps = pages.reduce((sum, page) => sum + (page.stamps?.length ?? 0), 0);
  const { area, c, finish } = storyTicket(ctx, look, { kicker: name, title: 'My passport', tagline: ending ?? `${pluralCount(pages.length, 'page', 'pages')} · ${pluralCount(stamps, 'stamp', 'stamps')}`, corner: `${pages.length} ${pluralWord(pages.length, 'PAGE', 'PAGES')}` });
  openWorld(ctx, area, codes, c, splitUk);
  finish([
    { value: pages.length, label: pluralWord(pages.length, 'Page', 'Pages') },
    { value: stamps, label: pluralWord(stamps, 'Stamp', 'Stamps') },
  ]);
}

/** The fonts the ticket frames are drawn in, loaded (a painter waits for them before its first frame). */
export const ticketFramesReady = ready;

// ── The compare map (1,600 × 800) ────────────────────────────────────────────

/**
 * Two maps' places on a landscape ticket (ComparePage: compareMaps' groups, the two maps' names),
 * both people's in the ticket's gold, one person's in blue, the other's in green (COMPARE_COLOURS),
 * the key on its stub. -> a PNG blob
 */
export async function drawTicketCompare(look, { both, onlyA, onlyB, nameA, nameB }) {
  await ready();
  const W = 1600;
  const H = 800;
  const { canvas, ctx } = canvasOf(W, H);
  const c = lookOf(look);
  const { L } = c;
  backdrop(ctx, W, H, L);
  const x = 40;
  const y = 40;
  const w = W - 80;
  const h = H - 80;
  const stubW = 400;
  const px = x + w - stubW;
  sideTicket(ctx, { x, y, w, h, px, L });
  say(ctx, 'Our maps together', { x: (x + px) / 2, y: y + 84, width: px - x - 160, max: 28, colour: L.sub, spacing: 7 });
  const area = { x: x + 40, y: y + 112, width: px - x - 80, height: h - 150 };
  const view = [P.OPEN_LEFT, MAP_TOP, P.OPEN_RIGHT - P.OPEN_LEFT, MAP_BOTTOM_NO_ANTARCTICA - MAP_TOP];
  const scale = Math.min(area.width / view[2], area.height / view[3]);
  const box = { x: area.x + (area.width - view[2] * scale) / 2, y: area.y + (area.height - view[3] * scale) / 2, width: view[2] * scale, height: view[3] * scale };
  const land = c.cream ? '#ffffff' : '#efe6cf';
  const edge = c.cream ? '#16406e' : '#0a2240';
  const colours = {};
  for (const code of both) colours[code] = COMPARE_COLOURS.both;
  for (const code of onlyA) colours[code] = COMPARE_COLOURS.onlyA;
  for (const code of onlyB) colours[code] = COMPARE_COLOURS.onlyB;
  const palette = { ...CARD_MAP_LOOK.palette, land, landEdge: edge, ice: land, iceEdge: edge, brown: edge };
  drawMap(ctx, { box, highlight: new Set(Object.keys(colours)), splitUk: false, colours, withAntarctica: false, view, detail: null, palette, seaPainter: () => {}, radius: 0, edgeWidth: 1.1, frameWidth: 0 });
  // The key on the stub
  const scx = px + stubW / 2;
  let ky = y + 70;
  if (c.window) {
    say(ctx, 'Admit two', { x: scx, y: y + 90, width: stubW - 80, max: 30, colour: L.sub, spacing: 8 });
    ky = y + 120;
  }
  const rows = [
    [COMPARE_COLOURS.both, both.length, 'Both of you'],
    [COMPARE_COLOURS.onlyA, onlyA.length, `Only ${nameA}`],
    [COMPARE_COLOURS.onlyB, onlyB.length, `Only ${nameB}`],
  ];
  const step = (y + h - 150 - ky) / rows.length;
  rows.forEach(([colour, count, label], i) => {
    const ry = ky + step * i + step / 2;
    ctx.fillStyle = colour;
    ctx.strokeStyle = edge;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(px + 78, ry - 6, 24, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    say(ctx, figureOf(count), { x: px + 124, y: ry + 10, width: stubW - 160, max: 64, colour: L.ink, align: 'left' });
    say(ctx, label, { x: px + 124, y: ry + 44, width: stubW - 160, max: 20, min: 12, colour: L.muted, spacing: 3, align: 'left' });
  });
  P.barcode(ctx, px + 60, y + h - 128, stubW - 120, 44, 13, c.strip);
  say(ctx, DISPLAY_BUSINESS_URL, { x: scx, y: y + h - 48, width: stubW - 70, max: 20, colour: L.muted, spacing: 2 });
  return canvasPng(canvas);
}
