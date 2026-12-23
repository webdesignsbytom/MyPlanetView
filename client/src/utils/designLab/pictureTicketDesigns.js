// The site's other pictures redrawn as the share cards' tickets (24 Dec 2026, the user's wish:
// "can we redesign them to match the share cards", then "not the posters or Photo slideshow · A
// photo .. but the rest are horrible"): the wallpapers, the postcards, the year's stories, the
// travel videos' frames and the compare map, each on the navy, cream and admit one tickets. For
// the picture lab (/dev/pictures) only: the site draws none of these until the user picks. The
// design lab's rule: no tests.
import { TICKET_PARTS as P, drawTicketCard } from '@/utils/shareCard/ticketCards';
import { canvasPng, drawMap, fittedText, loadFonts, CARD_MAP_LOOK, MAP_TOP, MAP_BOTTOM_NO_ANTARCTICA, cardLayout } from '@/utils/shareCard/drawShareCard';
import { arcText, drawCover, HAND, loadImage, messageLayout } from '@/utils/postcards/drawPostcard';
import { postcardArt } from '@/utils/postcards/postcardArt';
import { recapCardOptions } from '@/utils/recap/recap';
import { drawPictureCover, VIDEO_LAYOUT } from '@/utils/travelVideos/videoDrawing';
import { panAndZoom } from '@/utils/travelVideos/drawSlideshow';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';

/** The three tickets, as the share cards have them. */
export const TICKET_LOOK_NAMES = Object.freeze([
  { look: 'navy', name: 'Navy', suffix: '' },
  { look: 'cream', name: 'Cream', suffix: 'Cream' },
  { look: 'window', name: 'Admit one', suffix: 'Window' },
]);

const NAVY = '#0a2c50';
const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
const MONTH_NAMES = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const nameOf = (code) => COUNTRY_BY_CODE[code]?.name ?? code;
const plural = (n, one, many) => `${n.toLocaleString('en-GB')} ${n === 1 ? one : many}`;
const dayOf = (iso) => {
  const d = new Date(iso);
  return { day: d.getUTCDate(), month: d.getUTCMonth(), year: d.getUTCFullYear() };
};
const shortDate = (iso) => {
  const { day, month, year } = dayOf(iso);
  return `${day} ${MONTHS[month]} ${year}`;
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

// The look's colours: the ticket's (L), its barcode's and the countries' shapes' on its face
function lookOf(look) {
  const L = P.TICKET_LOOKS[look];
  const cream = look === 'cream';
  return { L, cream, window: look === 'window', strip: cream ? NAVY : L.sub, shape: cream ? { fill: '#16406e', edge: NAVY } : { fill: L.land, edge: L.sub } };
}

// The paper behind the ticket: the look's leather, grain and the world faint across it
function backdrop(ctx, w, h, L) {
  P.paper(ctx, w, h, L.bg);
  P.grain(ctx, w, h, '#000000', Math.round((w * h) / 9000), 31);
  P.mapBackdrop(ctx, w, h, L.mapLine, L.mapFill);
}

// Words in Gelasio, smaller to fit `width`; spaced out, in capitals, with `spacing`
function say(ctx, text, { x, y, width, max, min = Math.max(10, Math.round(max * 0.5)), colour, weight = '700', spacing = 0, align = 'center' }) {
  if (text == null || text === '') return;
  ctx.fillStyle = colour;
  ctx.textAlign = align;
  const draw = (words) => fittedText(ctx, words, { x, y, width, max, min, family: 'Gelasio', weight });
  if (spacing) P.spaced(ctx, text, spacing, draw);
  else draw(String(text));
  ctx.textAlign = 'center';
}

const figureOf = (value) => (typeof value === 'number' ? value.toLocaleString('en-GB') : String(value));

// A landscape ticket, its stub on the right torn off at `px` (half-circle punches top and bottom),
// with the share cards' gold edge, the dashed line inside it and the dashed tear line
function sideTicket(ctx, { x, y, w, h, px, pr = 26, L }) {
  const r = 26;
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.35)';
  ctx.shadowBlur = 30;
  ctx.shadowOffsetY = 12;
  const g = ctx.createLinearGradient(x, y, x + w, y + h);
  g.addColorStop(0, L.from);
  g.addColorStop(1, L.to);
  ctx.fillStyle = g;
  P.sideTicketPath(ctx, x, y, w, h, r, px, pr);
  ctx.fill();
  ctx.restore();
  ctx.strokeStyle = '#c9a35c';
  ctx.lineWidth = 3;
  P.sideTicketPath(ctx, x, y, w, h, r, px, pr);
  ctx.stroke();
  ctx.save();
  ctx.beginPath();
  ctx.rect(x - 5, y - 5, w + 10, h + 10);
  for (const cy of [y, y + h]) {
    ctx.moveTo(px + pr + 14, cy);
    ctx.arc(px, cy, pr + 14, 0, Math.PI * 2);
  }
  ctx.clip('evenodd');
  ctx.strokeStyle = 'rgba(201,163,92,0.75)';
  ctx.lineWidth = 2;
  ctx.setLineDash([10, 8]);
  ctx.beginPath();
  ctx.roundRect(x + 14, y + 14, w - 28, h - 28, r - 10);
  ctx.stroke();
  ctx.restore();
  ctx.save();
  ctx.strokeStyle = L.perf;
  ctx.lineWidth = 3;
  ctx.setLineDash([12, 10]);
  ctx.beginPath();
  ctx.moveTo(px, y + pr + 18);
  ctx.lineTo(px, y + h - pr - 18);
  ctx.stroke();
  ctx.restore();
}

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
const openWorld = (ctx, area, codes, c, splitUk = false) => P.openWorld(ctx, area, { highlight: codes, splitUk }, c.cream);

// A photo as a white-edged print, turned by `tilt` degrees, cropped to fill
function print(ctx, { cx, cy, w, h, tilt, picture }) {
  const border = Math.max(10, Math.round(w * 0.035));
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

// A round passport stamp: two rings, the landmark round the top, `small` and `big` in the middle,
// stars at the foot; turned by `tilt` degrees
function roundStamp(ctx, { cx, cy, r, name, small, big, colour, tilt = 0 }) {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate((tilt * Math.PI) / 180);
  ctx.strokeStyle = colour;
  ctx.fillStyle = colour;
  ctx.lineWidth = Math.max(3, r * 0.045);
  ctx.beginPath();
  ctx.arc(0, 0, r, 0, Math.PI * 2);
  ctx.stroke();
  ctx.lineWidth = Math.max(1.5, r * 0.018);
  ctx.beginPath();
  ctx.arc(0, 0, r * 0.7, 0, Math.PI * 2);
  ctx.stroke();
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'center';
  let size = Math.round(r * 0.17);
  let words = String(name).toUpperCase();
  const room = r * 0.85 * Math.PI * 0.92;
  ctx.font = `700 ${size}px Gelasio`;
  while (size > 11 && ctx.measureText(words).width > room) ctx.font = `700 ${--size}px Gelasio`;
  while (words.length > 3 && ctx.measureText(words).width > room) words = `${words.slice(0, -2).trimEnd()}…`;
  arcText(ctx, words, { cx: 0, cy: 0, r: r * 0.85 });
  if (small) P.spaced(ctx, small, 2, (text) => fittedText(ctx, text, { x: 0, y: -r * 0.26, width: r * 1.1, max: Math.round(r * 0.13), min: 10, family: 'Gelasio', weight: '700' }));
  fittedText(ctx, String(big), { x: 0, y: r * 0.08, width: r * 1.15, max: Math.round(r * 0.36), min: 14, family: 'Gelasio', weight: '700' });
  [-1, 0, 1].forEach((i) => star(ctx, i * r * 0.17, r * 0.44, r * 0.06));
  ctx.restore();
  ctx.textBaseline = 'alphabetic';
}

// Stamps spread over an area, in turns of the look's gold and its words' colour
function stampGrid(ctx, area, stamps, c, seed = 7) {
  const n = stamps.length;
  if (!n) return;
  const cols = n === 1 ? 1 : n <= 4 ? 2 : 3;
  const rows = Math.ceil(n / cols);
  const cw = area.width / cols;
  const ch = area.height / rows;
  const r = Math.min(cw * 0.44, ch * 0.44, 250);
  const rnd = P.rand(seed);
  const colours = [c.L.sub, c.L.ink];
  stamps.forEach((s, i) => {
    const row = Math.floor(i / cols);
    const inRow = Math.min(cols, n - row * cols);
    const col = i % cols;
    const cx = area.x + area.width / 2 + (col - (inRow - 1) / 2) * cw + (rnd() - 0.5) * cw * 0.12;
    const cy = area.y + ch * (row + 0.5) + (rnd() - 0.5) * ch * 0.1;
    roundStamp(ctx, { cx, cy, r, ...s, colour: colours[i % 2], tilt: (rnd() - 0.5) * 26 });
  });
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
  const n = map.stats.countries;
  const exact = (n / map.stats.countriesInWorld) * 100;
  const share = exact < 10 ? Math.round(exact * 10) / 10 : Math.round(exact);
  return { n, share, items: [{ value: n, label: n === 1 ? 'Country' : 'Countries' }, { value: map.stats.continents, label: 'Continents' }, { value: `${share}%`, label: 'Of the world' }] };
};
const mapCodes = (map) => map.visits.map((v) => v.countryCode);

/** A phone's wallpaper (1,290 × 2,796): the ticket kept clear of the lock screen's clock and buttons. */
export async function drawTicketPhoneWallpaper(look, map) {
  await ready();
  const w = 1290;
  const h = 2796;
  const { canvas, ctx } = canvasOf(w, h);
  const c = lookOf(look);
  const { L } = c;
  const { n, share, items } = mapNumbers(map);
  backdrop(ctx, w, h, L);
  // The clock takes the top third, the buttons the foot
  const x = 96;
  const tw = w - 192;
  const top = 1020;
  const bottom = 2460;
  const statsTop = bottom - 230;
  const perf = statsTop - 24;
  P.drawTicket(ctx, { x, y: top, w: tw, h: bottom - top, from: L.from, to: L.to, py: perf, pr: 30 });
  P.perforation(ctx, x + 40, x + tw - 40, perf, L.perf);
  P.barcode(ctx, x + 64, top + 50, 270, 40, 5, c.strip);
  say(ctx, `${n} ${n === 1 ? 'country' : 'countries'}`, { x: x + tw - 64, y: top + 82, width: 420, max: 28, colour: c.strip, spacing: 2, align: 'right' });
  let y = top + 170;
  if (c.window) {
    say(ctx, 'Admit one', { x: w / 2, y: top + 160, width: tw - 200, max: 36, colour: L.sub, spacing: 10 });
    y = top + 222;
  }
  say(ctx, 'My travel map', { x: w / 2, y, width: tw - 160, max: 30, colour: L.sub, spacing: 7 });
  say(ctx, map.name, { x: w / 2, y: y + 112, width: tw - 140, max: 104, min: 50, colour: L.ink });
  say(ctx, `${plural(map.stats.continents, 'continent', 'continents')} · ${share}% of the world`, { x: w / 2, y: y + 184, width: tw - 160, max: 40, colour: L.sub, weight: 'italic 400' });
  openWorld(ctx, { x: x + 44, y: y + 230, width: tw - 88, height: perf - 40 - (y + 230) }, mapCodes(map), c, map.splitUk);
  rowStats(ctx, { x, width: tw, top: statsTop, items, c });
  say(ctx, DISPLAY_BUSINESS_URL, { x: w / 2, y: bottom + 84, width: w - 400, max: 34, colour: L.siteInk, spacing: 3 });
  return canvasPng(canvas);
}

/** A computer's wallpaper (drawn at 1,920 × 1,080, half the real size): a landscape ticket, the numbers on its stub. */
export async function drawTicketDesktopWallpaper(look, map) {
  await ready();
  const w = 1920;
  const h = 1080;
  const { canvas, ctx } = canvasOf(w, h);
  const c = lookOf(look);
  const { L } = c;
  const { items } = mapNumbers(map);
  backdrop(ctx, w, h, L);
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
  openWorld(ctx, { x: x + 50, y: y + 240, width: px - x - 100, height: th - 290 }, mapCodes(map), c, map.splitUk);
  const scx = px + stubW / 2;
  let sTop = y + 70;
  if (c.window) {
    say(ctx, 'Admit one', { x: scx, y: y + 92, width: stubW - 80, max: 30, colour: L.sub, spacing: 8 });
    sTop = y + 120;
  }
  stubStats(ctx, { cx: scx, top: sTop, bottom: y + th - 150, width: stubW - 80, items, c });
  P.barcode(ctx, px + 60, y + th - 128, stubW - 120, 44, 9, c.strip);
  say(ctx, DISPLAY_BUSINESS_URL, { x: scx, y: y + th - 48, width: stubW - 70, max: 20, colour: L.muted, spacing: 2 });
  return canvasPng(canvas);
}

// ── The map poster ──────────────────────────────────────────────────────────

/**
 * The map poster (24 Dec 2026, the user's wish: "remake the posters as well") on a landscape
 * ticket, the map on its face (in a map style's colours with `mapStyle`, ticketCards.js
 * MAP_STYLES) and on its stub the numbers and (`names`) the countries' names. Laid out at 1,414 ×
 * 1,000 and drawn `width` wide (a print's 300 dpi), so every size keeps its look.
 */
export async function drawTicketPoster(look, map, { width = 1414, names = true, mapStyle = null, subtitle = '' } = {}) {
  await ready();
  const W = 1414;
  const H = 1000;
  const scale = width / W;
  const { canvas, ctx } = canvasOf(Math.round(W * scale), Math.round(H * scale));
  ctx.scale(scale, scale);
  const c = lookOf(look);
  const { L } = c;
  const { n, items } = mapNumbers(map);
  backdrop(ctx, W, H, L);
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
  P.openWorld(ctx, { x: x + 44, y: mapTop, width: px - x - 88, height: y + h - 44 - mapTop }, { highlight: mapCodes(map), splitUk: Boolean(map.splitUk) }, c.cream, mapStyle);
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
    say(ctx, n === 1 ? 'Country' : 'Countries', { x: scx, y: sTop + 114, width: stubW - 80, max: 22, colour: L.muted, spacing: 3 });
    ctx.fillStyle = L.rule;
    ctx.fillRect(scx - (stubW - 80) * 0.28, sTop + 146, (stubW - 80) * 0.56, 2);
    const listed = mapCodes(map).map(nameOf).sort((a, b) => a.localeCompare(b));
    const rows = Math.ceil(listed.length / 2);
    const listTop = sTop + 176;
    const line = Math.min(34, (y + h - 160 - listTop) / rows);
    const colW = (stubW - 76) / 2;
    listed.forEach((name, i) => {
      const col = Math.floor(i / rows);
      say(ctx, name, { x: px + 38 + colW * col + 4, y: listTop + line * (i % rows) + line * 0.72, width: colW - 10, max: Math.min(22, line * 0.66), min: 11, colour: L.ink, weight: '400', align: 'left' });
    });
  }
  P.barcode(ctx, px + 60, y + h - 120, stubW - 120, 40, 9, c.strip);
  say(ctx, DISPLAY_BUSINESS_URL, { x: scx, y: y + h - 46, width: stubW - 70, max: 18, colour: L.muted, spacing: 2 });
  return canvasPng(canvas);
}

// ── Postcards (1,200 × 800) ──────────────────────────────────────────────────

const POSTCARD_TICKET = { x: 40, y: 40, w: 1120, h: 720 };

/** A postcard's front: the photo as a print on the ticket, "Greetings from" and the place on its stub. */
export async function drawTicketPostcardFront(look, card) {
  const art = postcardArt(card);
  const [picture] = await Promise.all([pictureOf(art.cover?.url), ready()]);
  const { canvas, ctx } = canvasOf(1200, 800);
  const c = lookOf(look);
  const { L } = c;
  const { x, y, w, h } = POSTCARD_TICKET;
  const stubW = 340;
  const px = x + w - stubW;
  backdrop(ctx, 1200, 800, L);
  sideTicket(ctx, { x, y, w, h, px, pr: 24, L });
  if (picture) P.photoPrint(ctx, { x: x + 24, y: y + 30, width: px - x - 34, height: h - 60 }, picture);
  const cx = px + stubW / 2;
  let sy = y + 82;
  if (c.window) {
    say(ctx, 'Admit one', { x: cx, y: y + 80, width: stubW - 70, max: 28, colour: L.sub, spacing: 8 });
    sy = y + 128;
  }
  say(ctx, 'Greetings from', { x: cx, y: sy, width: stubW - 60, max: 24, colour: L.sub, spacing: 5 });
  say(ctx, art.placeName, { x: cx, y: sy + 74, width: stubW - 50, max: 64, min: 28, colour: L.ink });
  const shapeTop = sy + 110;
  const shapeBottom = y + h - 196;
  P.placeShape(ctx, card.countryCode, { x: px + 50, y: shapeTop, w: stubW - 100, h: shapeBottom - shapeTop }, { x: px + 20, y: shapeTop - 10, w: stubW - 40, h: shapeBottom - shapeTop + 20 }, c.shape);
  say(ctx, shortDate(card.sentAt), { x: cx, y: y + h - 152, width: stubW - 60, max: 26, colour: L.ink, spacing: 4 });
  P.barcode(ctx, px + 50, y + h - 126, stubW - 100, 42, 7, c.strip);
  say(ctx, DISPLAY_BUSINESS_URL, { x: cx, y: y + h - 44, width: stubW - 60, max: 18, colour: L.muted, spacing: 2 });
  return canvasPng(canvas);
}

// The stamp: a white perforated stamp with the photo and the place's name
function perforatedStamp(ctx, box, picture, placeName) {
  const stamp = document.createElement('canvas');
  stamp.width = box.w;
  stamp.height = box.h;
  const s = stamp.getContext('2d');
  s.fillStyle = '#ffffff';
  s.fillRect(0, 0, box.w, box.h);
  const pic = { x: 14, y: 14, w: box.w - 28, h: box.h - 56 };
  if (picture) drawCover(s, picture, pic, { focusY: 0.35 });
  else {
    s.fillStyle = NAVY;
    s.fillRect(pic.x, pic.y, pic.w, pic.h);
  }
  s.fillStyle = NAVY;
  s.textAlign = 'center';
  s.textBaseline = 'alphabetic';
  fittedText(s, placeName.toUpperCase(), { x: box.w / 2, y: box.h - 18, width: box.w - 28, max: 17, min: 10, family: 'Gelasio', weight: '700' });
  s.globalCompositeOperation = 'destination-out';
  const hole = 6;
  for (let hx = 8; hx <= box.w - 4; hx += 16) {
    for (const hy of [0, box.h]) {
      s.beginPath();
      s.arc(hx, hy, hole, 0, Math.PI * 2);
      s.fill();
    }
  }
  for (let hy = 8; hy <= box.h - 4; hy += 16) {
    for (const hx of [0, box.w]) {
      s.beginPath();
      s.arc(hx, hy, hole, 0, Math.PI * 2);
      s.fill();
    }
  }
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.35)';
  ctx.shadowBlur = 10;
  ctx.shadowOffsetY = 4;
  ctx.drawImage(stamp, box.x, box.y);
  ctx.restore();
}

// The postmark in the ticket's gold: two rings, the place round the top, the day in the middle,
// and waves across the stamp beside it
function postmark(ctx, { cx, cy, r, linesTo, place, sentAt, colour }) {
  const { day, month, year } = dayOf(sentAt);
  ctx.save();
  ctx.globalAlpha = 0.85;
  ctx.strokeStyle = colour;
  ctx.fillStyle = colour;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.stroke();
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.arc(cx, cy, r - 24, 0, Math.PI * 2);
  ctx.stroke();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = '700 15px Gelasio';
  arcText(ctx, place.toUpperCase(), { cx, cy, r: r - 12 });
  ctx.font = '700 22px Gelasio';
  ctx.fillText(`${day} ${MONTHS[month]}`, cx, cy - 8);
  ctx.font = '700 18px Gelasio';
  ctx.fillText(String(year), cx, cy + 16);
  ctx.lineWidth = 3;
  for (let i = 0; i < 4; i++) {
    const y0 = cy - 27 + i * 18;
    ctx.beginPath();
    for (let lx = cx + r - 4; lx <= linesTo; lx += 4) {
      const ly = y0 + Math.sin((lx - cx) / 14) * 5;
      if (lx === cx + r - 4) ctx.moveTo(lx, ly);
      else ctx.lineTo(lx, ly);
    }
    ctx.stroke();
  }
  ctx.restore();
  ctx.textBaseline = 'alphabetic';
}

/** A postcard's back: the ticket torn down the middle, the message on the left, the stamp, postmark and "To" on the right. */
export async function drawTicketPostcardBack(look, card) {
  const art = postcardArt(card);
  const [picture] = await Promise.all([pictureOf(art.cover?.url), ready()]);
  const { canvas, ctx } = canvasOf(1200, 800);
  const c = lookOf(look);
  const { L } = c;
  const { x, y, w, h } = POSTCARD_TICKET;
  const px = 640;
  backdrop(ctx, 1200, 800, L);
  sideTicket(ctx, { x, y, w, h, px, pr: 24, L });
  // The message, then who it's from
  const lx = x + 56;
  const lw = px - x - 56 - 50;
  say(ctx, c.window ? 'Admit one · post card' : 'Post card', { x: (x + px) / 2, y: y + 78, width: lw, max: 24, colour: L.sub, spacing: 9 });
  const { size, lineHeight, lines } = messageLayout(ctx, card.message, { w: lw, h: 430, max: 40, min: 22, family: HAND, weight: '' });
  ctx.fillStyle = L.ink;
  ctx.textAlign = 'left';
  ctx.font = `${size}px ${HAND}`;
  lines.forEach((line, i) => ctx.fillText(line, lx, y + 120 + size + i * lineHeight));
  if (card.fromName) {
    ctx.textAlign = 'right';
    fittedText(ctx, card.fromName, { x: px - 50, y: y + h - 64, width: lw - 60, max: 44, min: 26, family: HAND, weight: '' });
  }
  ctx.textAlign = 'center';
  // The stamp and postmark
  const rx = px + 50;
  const rr = x + w - 50;
  const stamp = { x: rr - 160, y: y + 44, w: 160, h: 196 };
  perforatedStamp(ctx, stamp, picture, art.placeName);
  postmark(ctx, { cx: stamp.x - 60, cy: stamp.y + 142, r: 72, linesTo: stamp.x + stamp.w - 10, place: art.placeName, sentAt: card.sentAt, colour: L.sub });
  // "To" and the address lines
  const first = y + 420;
  say(ctx, 'To', { x: rx, y: first - 14, width: 80, max: 24, colour: L.sub, spacing: 4, align: 'left' });
  if (card.toName) {
    ctx.fillStyle = L.ink;
    ctx.textAlign = 'left';
    fittedText(ctx, card.toName, { x: rx + 66, y: first - 14, width: rr - rx - 66, max: 44, min: 24, family: HAND, weight: '' });
    ctx.textAlign = 'center';
  }
  ctx.fillStyle = L.rule;
  for (let i = 0; i < 3; i++) ctx.fillRect(rx, first + i * 70, rr - rx, 2);
  P.barcode(ctx, rx, y + h - 92, 180, 34, 11, c.strip);
  say(ctx, DISPLAY_BUSINESS_URL, { x: rr, y: y + h - 62, width: 200, max: 18, colour: L.muted, spacing: 2, align: 'right' });
  return canvasPng(canvas);
}

// ── The year's stories (1,080 × 1,920) ───────────────────────────────────────

/** One of the year's stories (recapStories.js STORY_NAMES' kinds) on the ticket. */
export async function drawTicketStory(kind, look, { recap, map, photos = [] }) {
  const card = recapCardOptions(recap, map);
  const suffix = TICKET_LOOK_NAMES.find((entry) => entry.look === look)?.suffix ?? '';
  // The year's card itself, in the share window's "Months" design (the trips story is its trip stack)
  if (kind === 'share') return drawTicketCard({ ...card, design: `yearMonths${suffix}`, format: 'story' });
  const [loaded] = await Promise.all([kind === 'photos' ? Promise.all(photos.slice(0, 3).map((p) => pictureOf(p.displayUrl))) : null, ready()]);
  const { canvas, ctx } = storyCanvas();
  const trips = recap.trips.length;
  if (kind === 'trips') {
    P.yearStackCard(
      ctx,
      cardLayout('story'),
      { ...card.ticket, kicker: 'The trips', title: plural(trips, 'trip', 'trips'), tagline: recap.moments ? `and ${plural(recap.moments, 'moment', 'moments')}` : '', stats: [{ value: trips, label: trips === 1 ? 'Trip' : 'Trips' }, { value: recap.moments, label: 'Moments' }, { value: recap.countries, label: 'Countries' }] },
      look,
    );
    return canvasPng(canvas);
  }
  if (kind === 'cover') {
    const { area, c, finish } = storyTicket(ctx, look, { kicker: map.name, title: String(recap.year), tagline: 'My year in travel', corner: plural(trips, 'trip', 'trips').toUpperCase() });
    // The world, the year's countries named under it
    openWorld(ctx, { ...area, height: area.height - 90 }, recap.places, c, map.splitUk);
    say(ctx, recap.places.map(nameOf).join('  ·  '), { x: area.x + area.width / 2, y: area.y + area.height - 20, width: area.width, max: 34, min: 20, colour: c.L.sub, weight: 'italic 400' });
    finish(card.stats);
  } else if (kind === 'places') {
    const fresh = recap.newCountries.length;
    const s = storyTicket(ctx, look, { kicker: 'The places', title: plural(recap.countries, 'country', 'countries'), tagline: fresh ? `${fresh} of them new` : '', corner: plural(recap.continents, 'continent', 'continents').toUpperCase() });
    P.countryTiles(ctx, s.g, { countries: card.ticket.countries }, { top: s.g.areaTop, bottom: s.g.areaBottom });
    s.finish([
      { value: recap.countries, label: 'Countries' },
      { value: fresh, label: 'New' },
      { value: recap.continents, label: 'Continents' },
    ]);
  } else if (kind === 'photos') {
    const { area, finish } = storyTicket(ctx, look, { kicker: 'The photos', title: plural(recap.photos, 'photo', 'photos'), tagline: recap.videos ? `and ${plural(recap.videos, 'video', 'videos')}` : '', corner: `${recap.year}` });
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
    const { area, c, finish } = storyTicket(ctx, look, { kicker: 'Landmarks stamped', title: plural(recap.stamps?.count ?? 0, 'stamp', 'stamps'), tagline: `in ${plural(countries, 'country', 'countries')}`, corner: `${recap.year}` });
    stampGrid(ctx, area, landmarks.map((l) => ({ name: l.name, small: nameOf(l.countryCode), big: recap.year })), c, 11);
    finish([
      { value: recap.stamps?.count ?? 0, label: 'Landmarks' },
      { value: countries, label: 'Countries' },
    ]);
  }
  return canvasPng(canvas);
}

// ── The travel videos' frames (1,080 × 1,920) ────────────────────────────────

/** The map reveal at `at` (0 to 1) of the way through: the countries so far, the latest named. */
export async function drawTicketReveal(look, at, map) {
  await ready();
  const { canvas, ctx } = storyCanvas();
  const visits = [...map.visits].sort((a, b) => String(a.firstVisitedOn).localeCompare(String(b.firstVisitedOn)));
  const n = Math.max(1, Math.min(visits.length, Math.ceil(visits.length * at)));
  const latest = visits[n - 1];
  const year = String(latest.firstVisitedOn).slice(0, 4);
  const { area, c, finish } = storyTicket(ctx, look, { kicker: map.name, title: plural(n, 'country', 'countries'), tagline: `${nameOf(latest.countryCode)}, ${year}`, corner: year });
  openWorld(ctx, area, visits.slice(0, n).map((v) => v.countryCode), c, map.splitUk);
  finish([
    { value: n, label: n === 1 ? 'Country' : 'Countries' },
    { value: `${Math.max(1, Math.round((n / map.stats.countriesInWorld) * 100))}%`, label: 'Of the world' },
    { value: year, label: 'Year' },
  ]);
  return canvasPng(canvas);
}

/** The photo slideshow's `kind` of slide (intro, title, end; its photos keep today's look). */
export async function drawTicketSlideshow(look, kind, { map, photos }) {
  const [loaded] = await Promise.all([kind === 'end' ? Promise.all(photos.map((p) => pictureOf(p.displayUrl))) : null, ready()]);
  const { canvas, ctx } = storyCanvas();
  const codes = [...new Set(photos.map((p) => p.countryCode))];
  const years = photos.map((p) => dayOf(p.takenAt).year);
  const span = `${Math.min(...years)} – ${Math.max(...years)}`;
  const numbers = [
    { value: photos.length, label: 'Photos' },
    { value: codes.length, label: 'Countries' },
    { value: Math.max(...years) - Math.min(...years) + 1, label: 'Years' },
  ];
  if (kind === 'intro') {
    const { area, c, finish } = storyTicket(ctx, look, { kicker: 'A travel film', title: map.name, tagline: `${plural(photos.length, 'photo', 'photos')} · ${plural(codes.length, 'country', 'countries')}`, corner: span });
    openWorld(ctx, area, codes, c, map.splitUk);
    finish(numbers);
  } else if (kind === 'title') {
    const code = photos[0].countryCode;
    const { month, year } = dayOf(photos[0].takenAt);
    const here = photos.filter((p) => p.countryCode === code).length;
    const { area, c, finish } = storyTicket(ctx, look, { kicker: 'Next stop', title: nameOf(code), tagline: `${MONTH_NAMES[month]} ${year}`, corner: `STOP 1 OF ${codes.length}` });
    P.placeShape(ctx, code, { x: area.x + 40, y: area.y + 20, w: area.width - 80, h: area.height - 40 }, { x: area.x, y: area.y, w: area.width, h: area.height }, c.shape);
    finish([
      { value: here, label: here === 1 ? 'Photo' : 'Photos' },
      { value: shortDate(photos[0].takenAt).replace(/ \d{4}$/, ''), label: 'Arrived' },
    ]);
  } else {
    const { area, finish } = storyTicket(ctx, look, { kicker: 'The end', title: map.name, tagline: 'Thanks for watching', corner: span });
    const cols = 2;
    const rows = Math.ceil((loaded ?? []).length / cols);
    const cw = area.width / cols;
    const ch = area.height / Math.max(1, rows);
    const rnd = P.rand(5);
    (loaded ?? []).forEach((picture, i) => {
      const w = cw * 0.9;
      const h = Math.min(ch * 0.9, w * 0.72);
      print(ctx, { cx: area.x + cw * ((i % cols) + 0.5), cy: area.y + ch * (Math.floor(i / cols) + 0.5), w, h, tilt: (rnd() - 0.5) * 10, picture });
    });
    finish(numbers);
  }
  return canvasPng(canvas);
}

/**
 * The slideshow's photo (24 Dec 2026, the user's wish: "improve this one the text is terrible"):
 * today's photo, panned and zoomed, its words on a small ticket at the foot, clear of a story's
 * buttons: the photo's number, its country and month on the face, the country's outline and the
 * site on the stub (no longer floating on the photo).
 */
export async function drawTicketSlideshowPhoto(look, { photos, index = 0 }) {
  const photo = photos[index];
  const [picture] = await Promise.all([pictureOf(photo.displayUrl), ready()]);
  const layout = VIDEO_LAYOUT;
  const { canvas, ctx } = canvasOf(layout.width, layout.height);
  const c = lookOf(look);
  const { L } = c;
  ctx.fillStyle = '#000000';
  ctx.fillRect(0, 0, layout.width, layout.height);
  if (picture) drawPictureCover(ctx, picture, { x: 0, y: 0, width: layout.width, height: layout.height }, panAndZoom(index, 0.5));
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
  const { month, year } = dayOf(photo.takenAt);
  const fcx = (x + px) / 2;
  const count = `Photo ${index + 1} of ${photos.length}`;
  say(ctx, c.window ? `Admit one  ·  ${count}` : count, { x: fcx, y: top + 66, width: px - x - 80, max: 22, colour: L.sub, spacing: 5 });
  say(ctx, nameOf(photo.countryCode), { x: fcx, y: top + 154, width: px - x - 90, max: 84, min: 40, colour: L.ink });
  say(ctx, `${MONTH_NAMES[month]} ${year}`, { x: fcx, y: top + 208, width: px - x - 90, max: 34, colour: L.sub, weight: 'italic 400' });
  P.placeShape(ctx, photo.countryCode, { x: px + 44, y: top + 36, w: stubW - 88, h: 130 }, { x: px + 24, y: top + 26, w: stubW - 48, h: 150 }, c.shape);
  say(ctx, DISPLAY_BUSINESS_URL, { x: px + stubW / 2, y: top + th - 36, width: stubW - 50, max: 16, min: 10, colour: L.muted, spacing: 2 });
  return canvasPng(canvas);
}

/** The passport video at `at` (0 to 1): its page then, the country and its stamps. */
export async function drawTicketPassport(look, at, passport) {
  await ready();
  const { canvas, ctx } = storyCanvas();
  const pages = passport.pages;
  const i = Math.min(pages.length - 1, Math.floor(pages.length * at));
  const page = pages[i];
  const entered = dayOf(page.enteredOn);
  const tagline = page.status === 'LIVED' ? `Lived here since ${entered.year}` : `Entered ${entered.day} ${MONTH_NAMES[entered.month]} ${entered.year}`;
  const { area, c, finish } = storyTicket(ctx, look, { kicker: 'My passport', title: nameOf(page.countryCode), tagline, corner: `PAGE ${i + 1} OF ${pages.length}` });
  stampGrid(
    ctx,
    area,
    page.stamps.map((s) => {
      const d = dayOf(s.stampedOn);
      return { name: s.name, small: `${d.day} ${MONTHS[d.month]}`, big: d.year };
    }),
    c,
    3 + i,
  );
  finish([
    { value: page.stamps.length, label: page.stamps.length === 1 ? 'Landmark' : 'Landmarks' },
    { value: page.stamps.filter((s) => s.isUnesco).length, label: 'UNESCO' },
    { value: String(entered.year), label: page.status === 'LIVED' ? 'Since' : 'Entered' },
  ]);
  return canvasPng(canvas);
}

// ── The compare map (1,600 × 800) ────────────────────────────────────────────

// Both people's places in the ticket's gold, one person's in blue, the other's in green
const COMPARE = { both: '#d6a640', onlyA: '#5b8fd0', onlyB: '#6fae8f' };

/** Two maps' places on a landscape ticket, the key on its stub. */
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
  for (const code of both) colours[code] = COMPARE.both;
  for (const code of onlyA) colours[code] = COMPARE.onlyA;
  for (const code of onlyB) colours[code] = COMPARE.onlyB;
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
    [COMPARE.both, both.length, 'Both of you'],
    [COMPARE.onlyA, onlyA.length, `Only ${nameA}`],
    [COMPARE.onlyB, onlyB.length, `Only ${nameB}`],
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
