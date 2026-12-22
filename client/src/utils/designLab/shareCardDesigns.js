// Dev server only (22 Dec 2026, the user's wish: the medal, share and social images "are terrible",
// so try new ones): four new looks for the share cards, each drawn for the medal card, the map card
// and the year's cover, as a post or a story. Drawn with the share card's own parts (the map, the
// medal, the fonts) so a look the user picks can be moved into drawShareCard. No tests: the design lab's rule.
import { cardLayout, cardCanvas, cardMap, drawMap, fittedText, loadFonts, canvasPng, paintWatercolour, CARD_MAP_LOOK, cardMapBox, roundedRectPath, namesOf, mapTransform, drawCountryMap, font, textLines } from '@/utils/shareCard/drawShareCard';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { loadMedalPicture, medalAspect } from '@/utils/achievements/medalArt';
import { WORLD_VIEW } from '@/utils/shareCard/cardMapView';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';

// The sample trip, by its saved name (Trip.title, up to 120 letters), and the same trip with a long one
const TRIP_SAMPLE = {
  kicker: 'Charlie & Alex’s trip',
  title: 'Easter in Europe',
  tagline: '12 – 20 April 2025',
  started: 'Apr 2025',
  days: 9,
  highlight: ['FR', 'IT'],
  stops: [
    { code: 'FR', name: 'France', date: '12 APR', day: 1, nights: 5, isNew: false },
    { code: 'IT', name: 'Italy', date: '17 APR', day: 6, nights: 3, isNew: true },
  ],
  stats: [{ value: 9, label: 'Days' }, { value: 2, label: 'Countries' }, { value: 4, label: 'Photos' }],
};

export const SAMPLE_CARDS = Object.freeze({
  trip: TRIP_SAMPLE,
  tripLong: { ...TRIP_SAMPLE, title: 'Charlie’s 40th birthday trip: a slow spring wander through Provence, the Riviera and the Amalfi Coast' },
  medal: { kicker: 'Silver medal', title: 'Malta', medal: 'silver', earned: '22 Dec 2026', person: 'Charlie', stats: [{ value: 2, label: 'Landmarks stamped' }, { value: 3, label: 'Landmarks in Malta' }] },
  map: {
    kicker: 'My travel map',
    title: 'Charlie & Alex’s travels',
    highlight: ['FR', 'IT', 'ES', 'GB', 'US', 'MX', 'IN', 'MA', 'ZA', 'NZ', 'TR', 'GR', 'PT', 'TZ', 'MY'],
    stats: [{ value: 15, label: 'Countries' }, { value: 5, label: 'Continents' }, { value: 25, label: 'Landmarks' }],
  },
  year: {
    kicker: 'Charlie & Alex’s travels',
    title: '2025',
    tagline: 'My year in travel',
    highlight: ['FR', 'IT'],
    stats: [{ value: 2, label: 'Countries' }, { value: 1, label: 'New country' }, { value: 4, label: 'Photos' }],
  },
});

export const DESIGNS = Object.freeze([
  { id: 'ticketNavy', name: 'Site ticket: navy', note: 'The site’s navy ticket: side punches, dashed gold line inside a fine gold edge, barcode, a stub for the numbers.', group: 'ticket', kinds: ['map', 'year'] },
  { id: 'ticketCream', name: 'Site ticket: cream', note: 'The same ticket in cream with navy words, laid on navy leather.', group: 'ticket', kinds: ['map', 'year'] },
  { id: 'ticketStub', name: 'Site ticket: torn stub', note: 'A navy ticket and its cream stub torn apart, the numbers on the stub.', group: 'ticket', kinds: ['map', 'year'] },
  { id: 'ticketWindowMap', name: 'Map ticket: admit one', note: 'The admit one ticket with the world in gold outline across its face, with the medal straight on the navy. Medal card only.', group: 'ticket', kinds: ['medal'] },
  { id: 'ticketCreamMap', name: 'Map ticket: cream', note: 'The cream site ticket with the world in navy outline across its face. Medal card only.', group: 'ticket', kinds: ['medal'] },
  { id: 'ticketNavyMap', name: 'Map ticket: navy', note: 'The navy site ticket with the world in gold outline across its face, under the medal and words. Medal card only: the map and year cards already have a map.', group: 'ticket', kinds: ['medal'] },
  { id: 'ticketStubMap', name: 'Map ticket: torn stub', note: 'The torn navy ticket and cream stub, the world in gold outline across the ticket. Medal card only.', group: 'ticket', kinds: ['medal'] },
  { id: 'ticketWindow', name: 'Site ticket: admit one', note: 'Navy ticket with an ADMIT ONE band, the picture straight on the navy.', group: 'ticket', kinds: ['map', 'year'] },
  { id: 'tripRouteNavy', name: 'Trip route: navy', note: 'A close-up map of the trip’s places with a dotted route, the stops listed like boarding-pass legs with their dates and nights, and a strip of the trip’s days with the arrival days stamped.', section: 'tripJourney', kinds: ['trip', 'tripLong'] },
  { id: 'tripRouteBurgundy', name: 'Trip route: burgundy', note: 'The same trip layout as a burgundy ticket on navy, the map in cream.', section: 'tripJourney', kinds: ['trip', 'tripLong'] },
]);

const rand = (seed) => {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

const THEMES = {
};

function paper(ctx, w, h, colours) {
  const g = ctx.createLinearGradient(0, 0, 0, h);
  g.addColorStop(0, colours[0]);
  g.addColorStop(1, colours[1]);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, w, h);
}

function grain(ctx, w, h, colour, count, seed) {
  const r = rand(seed);
  ctx.fillStyle = colour;
  for (let i = 0; i < count; i++) {
    ctx.globalAlpha = 0.05 + r() * 0.15;
    ctx.beginPath();
    ctx.arc(r() * w, r() * h, 0.6 + r() * 1.4, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
}

function spaced(ctx, text, spacing, fn) {
  if ('letterSpacing' in ctx) ctx.letterSpacing = `${spacing}px`;
  fn(String(text).toUpperCase());
  if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
}

function heading(ctx, layout, t, { kicker, title, tagline, big = false, y = null, titleMax = null, titleDy = null, taglineDy = 70 }) {
  const mid = layout.width / 2;
  const ky = y ?? layout.kickerY;
  ctx.fillStyle = t.sub;
  spaced(ctx, kicker, 7, (text) => fittedText(ctx, text, { x: mid, y: ky, width: layout.width - 220, max: 28, min: 18, family: 'Gelasio', weight: '700' }));
  ctx.fillStyle = t.ink;
  fittedText(ctx, title, { x: mid, y: ky + (titleDy ?? (big ? 190 : 92)), width: t.titleWidth ?? layout.width - 180, max: titleMax ?? (big ? 230 : 84), min: 40, family: 'Gelasio', weight: '700' });
  let bottom = ky + (titleDy ?? (big ? 190 : 92));
  if (tagline) {
    ctx.fillStyle = t.sub;
    ctx.font = 'italic 400 40px Gelasio';
    ctx.fillText(tagline, mid, bottom + taglineDy);
    bottom += taglineDy;
  }
  return bottom;
}

function stats(ctx, layout, t, { top, items, figure = 112, dividers = true }) {
  const column = (layout.width - 160) / items.length;
  items.forEach((s, i) => {
    const x = 80 + column * i + column / 2;
    if (i && dividers) {
      ctx.fillStyle = t.rule;
      ctx.fillRect(80 + column * i - 1, top + 18, 2, 140);
    }
    ctx.fillStyle = t.accent === t.ink ? t.ink : t.ink;
    fittedText(ctx, typeof s.value === 'number' ? s.value.toLocaleString('en-GB') : s.value, { x, y: top + 100, width: column - 40, max: figure, min: 48, family: 'Gelasio', weight: '700' });
    ctx.fillStyle = t.muted;
    spaced(ctx, s.label, 3, (text) => fittedText(ctx, text, { x, y: top + 156, width: column - 30, max: 24, min: 16, family: 'Gelasio', weight: '700' }));
  });
}

function drawMedalIn(ctx, box, picture) {
  if (!picture) return;
  const aspect = medalAspect({ ribbon: true });
  const height = Math.min(box.height, box.width / aspect);
  const width = height * aspect;
  ctx.drawImage(picture, box.x + (box.width - width) / 2, box.y + (box.height - height) / 2, width, height);
}

function drawWorld(ctx, box, card, shown, t, radius = 28, sea = 'water') {
  const marked = new Set(card.highlight);
  const palette = { ...CARD_MAP_LOOK.palette, land: t.land, landEdge: t.landEdge, brown: t.rule };
  const look = { ...CARD_MAP_LOOK, palette, radius, seaPainter: sea === 'water' ? CARD_MAP_LOOK.seaPainter : (c, b) => { c.fillStyle = sea; c.fillRect(b.x, b.y, b.width, b.height); } };
  drawMap(ctx, { box, highlight: marked, splitUk: false, colours: {}, withAntarctica: false, view: null, detail: null, ...look });
}

// What goes in the picture box for each kind of card
function picture(ctx, kind, box, card, extras, t, opts = {}) {
  if (kind === 'medal') {
    drawMedalIn(ctx, box, extras.medalPicture);
    return;
  }
  const mapBox = { ...box, height: Math.min(box.height, ((box.width / 1000) * 470)) };
  mapBox.y = box.y + (box.height - mapBox.height) / 2;
  drawWorld(ctx, mapBox, card, extras.shown, t, opts.radius ?? 28, opts.sea ?? 'water');
}

function pictureSlot(layout, kind) {
  const story = layout.id === 'story';
  return { top: layout.contentTop + (story ? 150 : 40) + (kind === 'year' ? 160 : 0), height: kind === 'medal' ? (story ? 780 : 600) : 470 };
}


// ---- The site's ticket look (styles/stubTicket.css, bucketList.css .bucket-ticket): a navy (or
// cream) ticket with half-circle punches at its sides, a fine gold edge, a dashed gold line
// just inside it, a barcode strip, and a stub cut off by a perforation

// A big world map in outline behind a ticket, the background colour showing as a card under it
// (22 Dec 2026, the user's wish): fine lines and the faintest fill, cropped by the card's edges
// One place and size for the background map, which the ticket's own map shares so the two line up
function backdropBox(w, h) {
  const width = w * 1.55;
  return { x: (w - width) / 2, y: h / 2 - (width / 1000) * 235, width, height: (width / 1000) * 470 };
}

function mapBackdrop(ctx, w, h, line, fill) {
  const box = backdropBox(w, h);
  const palette = { ...CARD_MAP_LOOK.palette, land: fill, landEdge: line, ice: fill, iceEdge: line, brown: line };
  drawMap(ctx, { box, highlight: new Set(), splitUk: false, colours: {}, withAntarctica: false, view: null, detail: null, palette, seaPainter: () => {}, radius: 0, edgeWidth: 2.2, frameWidth: 0 });
}

const YEAR_HEAD = { titleMax: 150, titleDy: 128, taglineDy: 56 };
// A medal card's name line under the medal: "Awarded to" in small gold capitals, the person's name big
const NAME_ROOM = 96;
function nameLine(ctx, t, { x, y, width, name }) {
  ctx.fillStyle = t.sub;
  spaced(ctx, 'Awarded to', 5, (text) => fittedText(ctx, text, { x, y: y - 46, width, max: 20, min: 14, family: 'Gelasio', weight: '700' }));
  ctx.fillStyle = t.ink;
  fittedText(ctx, name, { x, y, width, max: 46, min: 28, family: 'Gelasio', weight: '700' });
}

function ticketPath(ctx, x, y, w, h, r, py, pr) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  if (py != null) {
    ctx.lineTo(x + w, py - pr);
    ctx.arc(x + w, py, pr, -Math.PI / 2, Math.PI / 2, true);
  }
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  if (py != null) {
    ctx.lineTo(x, py + pr);
    ctx.arc(x, py, pr, Math.PI / 2, -Math.PI / 2, true);
  }
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

function drawTicket(ctx, { x, y, w, h, r = 26, py = null, pr = 28, from, to, edge = '#c9a35c', dash = 'rgba(201,163,92,0.75)' }) {
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.35)';
  ctx.shadowBlur = 30;
  ctx.shadowOffsetY = 12;
  const g = ctx.createLinearGradient(x, y, x + w, y + h);
  g.addColorStop(0, from);
  g.addColorStop(1, to);
  ctx.fillStyle = g;
  ticketPath(ctx, x, y, w, h, r, py, pr);
  ctx.fill();
  ctx.restore();
  ctx.strokeStyle = edge;
  ctx.lineWidth = 3;
  ticketPath(ctx, x, y, w, h, r, py, pr);
  ctx.stroke();
  // The dashed line just inside the edge, kept clear of the punches
  ctx.save();
  ctx.beginPath();
  ctx.rect(x - 5, y - 5, w + 10, h + 10);
  if (py != null) {
    ctx.moveTo(x + pr + 14, py);
    ctx.arc(x, py, pr + 14, 0, Math.PI * 2);
    ctx.moveTo(x + w + pr + 14, py);
    ctx.arc(x + w, py, pr + 14, 0, Math.PI * 2);
  }
  ctx.clip('evenodd');
  ctx.strokeStyle = dash;
  ctx.lineWidth = 2;
  ctx.setLineDash([10, 8]);
  roundedRectPath(ctx, x + 14, y + 14, w - 28, h - 28, Math.max(4, r - 10));
  ctx.stroke();
  ctx.restore();
}

function barcode(ctx, x, y, w, hgt, seed, colour) {
  const r = rand(seed);
  ctx.fillStyle = colour;
  let bx = x;
  while (bx < x + w) {
    const bw = 2 + Math.floor(r() * 5);
    ctx.fillRect(bx, y, Math.min(bw, x + w - bx), hgt);
    bx += bw + 2 + Math.floor(r() * 4);
  }
}

function perforation(ctx, x1, x2, y, colour) {
  ctx.save();
  ctx.strokeStyle = colour;
  ctx.lineWidth = 3;
  ctx.setLineDash([12, 10]);
  ctx.beginPath();
  ctx.moveTo(x1, y);
  ctx.lineTo(x2, y);
  ctx.stroke();
  ctx.restore();
}

const TICKET_LOOKS = {
  navy: { siteInk: '#8a6a2c', mapLine: 'rgba(10,44,80,0.42)', mapFill: 'rgba(10,44,80,0.05)', bg: ['#fbf3e3', '#f1e1c3'], from: '#17436f', to: '#081f3a', ink: '#fdf3dc', sub: '#e6c36f', muted: '#b9c6d8', rule: '#c9a35c', land: '#f5ecd6', landEdge: '#6c819b', perf: '#c9a35c', accent: '#e6c36f' },
  cream: { siteInk: '#e6c36f', mapLine: 'rgba(230,195,111,0.45)', mapFill: 'rgba(230,195,111,0.06)', bg: ['#16406e', '#0a2c50'], from: '#fffaf0', to: '#f1e1c3', ink: '#0a2c50', sub: '#8a6a2c', muted: '#4b5b6c', rule: '#c9a35c', land: '#fdf9f1', landEdge: '#6f8399', perf: '#b8a37a', accent: '#8a6a2c' },
  stub: { siteInk: '#8a6a2c', mapLine: 'rgba(10,44,80,0.42)', mapFill: 'rgba(10,44,80,0.05)', bg: ['#efe2c6', '#e2d0a8'], from: '#17436f', to: '#081f3a', ink: '#fdf3dc', sub: '#e6c36f', muted: '#b9c6d8', rule: '#c9a35c', land: '#f5ecd6', landEdge: '#6c819b', perf: '#c9a35c', accent: '#e6c36f' },
  window: { siteInk: '#e6c36f', mapLine: 'rgba(230,195,111,0.45)', mapFill: 'rgba(230,195,111,0.06)', bg: ['#7d1f17', '#4d100c'], from: '#17436f', to: '#081f3a', ink: '#fdf3dc', sub: '#e6c36f', muted: '#b9c6d8', rule: '#c9a35c', land: '#fdf9f1', landEdge: '#6f8399', perf: '#c9a35c', accent: '#e6c36f' },
};


TICKET_LOOKS.windowMap = { ...TICKET_LOOKS.window, faceLine: 'rgba(230,195,111,0.34)', faceFill: 'rgba(230,195,111,0.06)' };
TICKET_LOOKS.navyMap = { ...TICKET_LOOKS.navy, faceLine: 'rgba(230,195,111,0.34)', faceFill: 'rgba(230,195,111,0.06)' };
TICKET_LOOKS.creamMap = { ...TICKET_LOOKS.cream, faceLine: 'rgba(10,44,80,0.26)', faceFill: 'rgba(10,44,80,0.05)' };
TICKET_LOOKS.stubMap = { ...TICKET_LOOKS.stub, faceLine: 'rgba(230,195,111,0.34)', faceFill: 'rgba(230,195,111,0.06)' };

// The world in outline across a ticket's face, cut to its shape, under what's drawn next
function mapOnTicket(ctx, L, { x, y, w, h, py, pr }) {
  if (!L.faceLine) return;
  ctx.save();
  ticketPath(ctx, x, y, w, h, 26, py, pr);
  ctx.clip();
  const box = backdropBox(ctx.canvas.width, ctx.canvas.height);
  const palette = { ...CARD_MAP_LOOK.palette, land: L.faceFill, landEdge: L.faceLine, ice: L.faceFill, iceEdge: L.faceLine, brown: L.faceLine };
  drawMap(ctx, { box, highlight: new Set(), splitUk: false, colours: {}, withAntarctica: false, view: null, detail: null, palette, seaPainter: () => {}, radius: 0, edgeWidth: 2, frameWidth: 0 });
  ctx.restore();
}

function ticketCard(ctx, layout, kind, card, extras, look) {
  const L = TICKET_LOOKS[look];
  const { width: w, height: h } = layout;
  const story = layout.id === 'story';
  const t = { ink: L.ink, sub: L.sub, muted: L.muted, rule: L.rule, accent: L.accent, land: L.land, landEdge: L.landEdge, titleWidth: w - 168 - 110 };
  paper(ctx, w, h, L.bg);
  grain(ctx, w, h, '#000000', 160, 31);
  mapBackdrop(ctx, w, h, L.mapLine, L.mapFill);
  const x = 84;
  const tw = w - 168;
  const top = story ? 215 : 118;
  const bottom = h - (story ? 305 : 148);
  const statsTop = bottom - 200;
  const perf = statsTop - 24;
  // The corner's words: a medal's date earned, else how many countries the card counts (a map's
  // all, a year's from that year)
  const countries = card.highlight?.length ?? 0;
  const ticketNo = kind === 'medal' ? card.earned.toUpperCase() : `${countries} ${countries === 1 ? 'COUNTRY' : 'COUNTRIES'}`;
  const stripY = top + 64;
  const stripInk = look.startsWith('cream') ? '#0a2c50' : '#e6c36f';

  if (look === 'stub' || look === 'stubMap') {
    // Two pieces torn apart: the main ticket and its stub below
    const gap = 26;
    const mainH = perf - top - gap / 2 + 12;
    drawTicket(ctx, { x, y: top, w: tw, h: mainH, from: L.from, to: L.to, py: top + mainH - 70, pr: 26 });
    mapOnTicket(ctx, L, { x, y: top, w: tw, h: mainH, py: top + mainH - 70, pr: 26 });
    const stubTop = top + mainH + gap;
    drawTicket(ctx, { x, y: stubTop, w: tw, h: bottom - stubTop, from: '#fffaf0', to: '#f1e1c3', py: stubTop + (bottom - stubTop) / 2, pr: 22, dash: 'rgba(138,106,44,0.6)' });
    barcode(ctx, x + 60, stripY - 20, 250, 38, 5, L.sub);
    ctx.fillStyle = L.sub;
    ctx.textAlign = 'right';
    ctx.font = '700 26px Gelasio';
    ctx.fillText(ticketNo, x + tw - 60, stripY + 8);
    ctx.textAlign = 'center';
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: top + 130, ...(kind === 'year' ? YEAR_HEAD : { titleDy: 72 }) });
    const slot = pictureSlot(layout, kind);
    const sTop = Math.max(slot.top + 20, top + (kind === 'year' ? 350 : kind === 'medal' ? 285 : 240));
    const avail = top + mainH - 100 - sTop - (kind === 'medal' ? NAME_ROOM : 0);
    picture(ctx, kind, { x: x + 50, y: sTop, width: tw - 100, height: Math.min(slot.height, avail) }, card, extras, t, { radius: 18 });
    if (kind === 'medal') nameLine(ctx, t, { x: w / 2, y: top + mainH - 100, width: tw - 140, name: card.person });
    stats(ctx, layout, { ...t, ink: '#0a2c50', muted: '#4b5b6c', rule: '#c9a35c' }, { top: stubTop + (bottom - stubTop) / 2 - 100, items: card.stats, figure: 90 });
    ctx.fillStyle = '#8a6a2c';
    spaced(ctx, DISPLAY_BUSINESS_URL, 3, (text) => fittedText(ctx, text, { x: w / 2, y: bottom + (layout.id === 'story' ? 70 : 78), width: tw - 140, max: 30, min: 18, family: 'Gelasio', weight: '700' }));
    return;
  }

  // One ticket with a stub punched off at the perforation
  drawTicket(ctx, { x, y: top, w: tw, h: bottom - top, from: L.from, to: L.to, py: perf, pr: 28 });
  mapOnTicket(ctx, L, { x, y: top, w: tw, h: bottom - top, py: perf, pr: 28 });
  perforation(ctx, x + 40, x + tw - 40, perf, L.perf);
  barcode(ctx, x + 60, stripY - 20, 250, 38, 5, stripInk);
  ctx.fillStyle = stripInk;
  ctx.textAlign = 'right';
  ctx.font = '700 26px Gelasio';
  ctx.fillText(ticketNo, x + tw - 60, stripY + 8);
  ctx.textAlign = 'center';

  if (look === 'window' || look === 'windowMap') {
    ctx.fillStyle = '#e6c36f';
    spaced(ctx, 'Admit one', 10, (text) => fittedText(ctx, text, { x: w / 2, y: stripY + 62, width: tw - 200, max: 34, min: 22, family: 'Gelasio', weight: '700' }));
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: top + 172, ...(kind === 'year' ? YEAR_HEAD : { titleDy: 72 }) });
    const slot = pictureSlot(layout, kind);
    const winTop = Math.max(slot.top + 30, top + (kind === 'year' ? 395 : kind === 'medal' ? 320 : 290));
    const winH = Math.min(kind === 'medal' ? slot.height : 440, perf - 50 - winTop - (kind === 'medal' ? NAME_ROOM : 0));
    const win = { x: x + 50, y: winTop, width: tw - 100, height: winH };
    // No cream window and no glow: the medal or the map sits straight on the navy ticket
    if (kind === 'medal') drawMedalIn(ctx, { x: win.x, y: win.y, width: win.width, height: win.height }, extras.medalPicture);
    else drawWorld(ctx, { x: win.x, y: win.y + (win.height - (win.width / 1000) * 470) / 2, width: win.width, height: (win.width / 1000) * 470 }, card, extras.shown, t, 18);
  } else {
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: top + 130, ...(kind === 'year' ? YEAR_HEAD : { titleDy: 72 }) });
    const slot = pictureSlot(layout, kind);
    const sTop = Math.max(slot.top + 20, top + (kind === 'year' ? 350 : kind === 'medal' ? 285 : 240));
    const avail = perf - 40 - sTop - (kind === 'medal' ? NAME_ROOM : 0);
    picture(ctx, kind, { x: x + 50, y: sTop, width: tw - 100, height: Math.min(slot.height, avail) }, card, extras, t, { radius: 18 });
  }
  if (kind === 'medal') nameLine(ctx, t, { x: w / 2, y: perf - 36, width: tw - 140, name: card.person });
  stats(ctx, layout, t, { top: statsTop, items: card.stats, figure: 100 });
  ctx.fillStyle = L.siteInk;
  spaced(ctx, DISPLAY_BUSINESS_URL, 3, (text) => fittedText(ctx, text, { x: w / 2, y: bottom + (story ? 70 : 78), width: tw - 140, max: 30, min: 18, family: 'Gelasio', weight: '700' }));
}

// ---- The trip card as a journey (22 Dec 2026, the user's wish; tried first as the year cover, but a
// route and legs are one trip's story): the trip's places close up with a dotted route between them,
// its stops listed like boarding-pass legs, and a strip of its days with the arrival days stamped
const ROUTE_LOOKS = {
  navy: { bg: ['#fbf3e3', '#f1e1c3'], from: '#17436f', to: '#081f3a', ink: '#fdf3dc', sub: '#e6c36f', muted: '#b9c6d8', rule: '#c9a35c', route: '#e6c36f', siteInk: '#8a6a2c', mapStyle: 'night-gold' },
  burgundy: { bg: ['#16406e', '#0a2c50'], from: '#8a2a20', to: '#4d100c', ink: '#fdf3dc', sub: '#f0cf84', muted: '#ecd2c8', rule: '#e6c36f', route: '#fff4d6', siteInk: '#e6c36f', mapStyle: 'cream-route' },
};
const ROUTE_CREAM_MAP = { id: 'cream-route', sea: (c, b) => { c.fillStyle = '#f1e6cc'; c.fillRect(b.x, b.y, b.width, b.height); }, land: '#fffdf6', edge: '#5b3a30', visits: ['#c9a35c', '#8a2a20', '#2f6a6a', '#d98c5f', '#6d7fa3', '#a65b7a'] };

/**
 * A trip's saved name, centred at `x`: on one line as big as fits (110 down to 72px), else on two
 * lines (72 down to 46px), else two lines at 46px with the rest cut with "…". -> its last baseline
 */
function tripTitle(ctx, { title, x, top, width, ink }) {
  ctx.fillStyle = ink;
  for (let size = 110; size >= 72; size -= 2) {
    ctx.font = font(size, 'Gelasio', '700');
    if (ctx.measureText(title).width <= width) {
      const baseline = top + 16 + size * 0.76;
      ctx.fillText(title, x, baseline);
      return baseline;
    }
  }
  let size = 72;
  let lines = [];
  for (; size >= 46; size -= 2) {
    ctx.font = font(size, 'Gelasio', '700');
    lines = textLines(ctx, title, width, 99);
    if (lines.length <= 2) break;
  }
  if (lines.length > 2) {
    size = 46;
    ctx.font = font(size, 'Gelasio', '700');
    lines = textLines(ctx, title, width, 2);
  }
  const first = top + 16 + size * 0.76;
  lines.forEach((line, i) => ctx.fillText(line, x, first + i * size * 1.1));
  return first + (lines.length - 1) * size * 1.1;
}

function tripRouteCard(ctx, layout, card, extras, look) {
  const L = ROUTE_LOOKS[look];
  const { width: w, height: h } = layout;
  const story = layout.id === 'story';
  const t = { ink: L.ink, sub: L.sub, muted: L.muted, rule: L.rule, titleWidth: w - 168 - 110 };
  paper(ctx, w, h, L.bg);
  grain(ctx, w, h, '#000000', 160, 31);
  const x = 84;
  const tw = w - 168;
  const top = story ? 215 : 118;
  const bottom = h - (story ? 305 : 148);
  const statsTop = bottom - 200;
  const perf = statsTop - 24;
  drawTicket(ctx, { x, y: top, w: tw, h: bottom - top, from: L.from, to: L.to, py: perf, pr: 28 });
  perforation(ctx, x + 40, x + tw - 40, perf, L.rule);
  barcode(ctx, x + 60, top + 44, 250, 38, 5, L.sub);
  ctx.fillStyle = L.sub;
  ctx.textAlign = 'right';
  ctx.font = '700 26px Gelasio';
  ctx.fillText(card.started.toUpperCase(), x + tw - 60, top + 72);
  ctx.textAlign = 'center';
  // The kicker, the trip's saved name (one or two lines) and its dates
  const mid = w / 2;
  ctx.fillStyle = L.sub;
  spaced(ctx, card.kicker, 7, (text) => fittedText(ctx, text, { x: mid, y: top + 130, width: tw - 160, max: 28, min: 18, family: 'Gelasio', weight: '700' }));
  const titleBottom = tripTitle(ctx, { title: card.title, x: mid, top: top + 130, width: tw - 110, ink: L.ink });
  ctx.fillStyle = L.sub;
  ctx.font = 'italic 400 40px Gelasio';
  ctx.fillText(card.tagline, mid, titleBottom + 52);
  const headBottom = titleBottom + 52;

  // From the bottom up: the days, the legs, then the map takes the room left
  const gap = 8;
  const dayCount = Math.min(card.days, 14);
  const cell = Math.min(64, (tw - 120 - gap * (dayCount - 1)) / dayCount);
  const cellH = story ? 56 : 46;
  const daysLeft = x + (tw - (cell * dayCount + gap * (dayCount - 1))) / 2;
  const monthsTop = perf - 26 - cellH;
  const arrivals = new Set(card.stops.map((stop) => stop.day));
  for (let i = 0; i < dayCount; i++) {
    const cx = daysLeft + i * (cell + gap);
    if (arrivals.has(i + 1)) {
      ctx.fillStyle = L.sub;
      roundedRectPath(ctx, cx, monthsTop, cell, cellH, 8);
      ctx.fill();
      ctx.fillStyle = L.from;
    } else {
      ctx.save();
      ctx.strokeStyle = L.rule;
      ctx.globalAlpha = 0.55;
      ctx.lineWidth = 2;
      ctx.setLineDash([5, 5]);
      roundedRectPath(ctx, cx + 1, monthsTop + 1, cell - 2, cellH - 2, 8);
      ctx.stroke();
      ctx.restore();
      ctx.fillStyle = L.muted;
    }
    ctx.font = '700 22px Gelasio';
    ctx.fillText(String(i + 1), cx + cell / 2, monthsTop + cellH / 2 + 8);
  }

  const rowH = story ? 64 : 52;
  const rows = card.stops.slice(0, story ? 5 : 3);
  const legsBottom = monthsTop - 22;
  const legsTop = legsBottom - rows.length * rowH;
  rows.forEach((stop, i) => {
    const y = legsTop + i * rowH;
    const baseline = y + rowH / 2 + 12;
    ctx.save();
    ctx.strokeStyle = L.rule;
    ctx.globalAlpha = 0.4;
    ctx.setLineDash([6, 6]);
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(x + 60, y + rowH);
    ctx.lineTo(x + tw - 60, y + rowH);
    ctx.stroke();
    ctx.restore();
    ctx.fillStyle = L.sub;
    ctx.beginPath();
    ctx.arc(x + 78, y + rowH / 2, 17, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = L.from;
    ctx.font = '700 20px Gelasio';
    ctx.textAlign = 'center';
    ctx.fillText(String(i + 1), x + 78, baseline - 4);
    ctx.textAlign = 'left';
    ctx.fillStyle = L.sub;
    ctx.font = '700 22px Gelasio';
    if ('letterSpacing' in ctx) ctx.letterSpacing = '2px';
    ctx.fillText(stop.date, x + 112, baseline - 2);
    if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
    ctx.fillStyle = L.ink;
    ctx.font = '700 34px Gelasio';
    ctx.fillText(stop.name, x + 250, baseline);
    if (stop.isNew) {
      const tagX = x + 250 + ctx.measureText(stop.name).width + 18;
      ctx.strokeStyle = L.sub;
      ctx.lineWidth = 2;
      roundedRectPath(ctx, tagX, y + rowH / 2 - 15, 70, 30, 15);
      ctx.stroke();
      ctx.fillStyle = L.sub;
      ctx.font = '700 16px Gelasio';
      ctx.textAlign = 'center';
      if ('letterSpacing' in ctx) ctx.letterSpacing = '3px';
      ctx.fillText('NEW', tagX + 36, y + rowH / 2 + 5);
      if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
    }
    ctx.textAlign = 'right';
    ctx.fillStyle = L.muted;
    ctx.font = '700 22px Gelasio';
    if ('letterSpacing' in ctx) ctx.letterSpacing = '2px';
    ctx.fillText(`${stop.nights} ${stop.nights === 1 ? 'NIGHT' : 'NIGHTS'}`, x + tw - 60, baseline - 2);
    if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
  });
  ctx.textAlign = 'center';

  // The map, close up on the trip's places, the route over it
  const mapTop = headBottom + 46;
  const mapBox = { x: x + 50, y: mapTop, width: tw - 100, height: Math.max(200, legsTop - 22 - mapTop) };
  const style = look === 'navy' ? MAP_STYLES.find((m) => m.id === L.mapStyle) : ROUTE_CREAM_MAP;
  const palette = { ...CARD_MAP_LOOK.palette, land: style.land, landEdge: style.edge, ice: style.land, iceEdge: style.edge, brown: style.edge, visits: spread(style.visits) };
  const shown = extras.fit ?? { kind: 'world', view: null };
  const marked = new Set(card.highlight);
  if (shown.kind === 'country') {
    drawCountryMap(ctx, { box: mapBox, geo: shown.geo, palette, seaPainter: style.sea, radius: 18, frameWidth: 0 });
  } else {
    drawMap(ctx, { box: mapBox, highlight: marked, splitUk: false, colours: {}, withAntarctica: false, view: shown.view ?? null, detail: shown.detail ?? null, palette, seaPainter: style.sea, radius: 18, edgeWidth: 1.1, frameWidth: 0 });
    const tf = mapTransform({ box: mapBox, view: shown.view ?? null });
    const pins = card.stops.map((stop) => {
      const place = COUNTRY_BY_CODE[stop.code];
      return place ? { x: tf.x + place.pinX * tf.scale, y: tf.y + place.pinY * tf.scale } : null;
    }).filter(Boolean);
    ctx.save();
    roundedRectPath(ctx, mapBox.x, mapBox.y, mapBox.width, mapBox.height, 18);
    ctx.clip();
    ctx.strokeStyle = L.route;
    ctx.lineWidth = 5;
    ctx.lineCap = 'round';
    ctx.setLineDash([2, 14]);
    for (let i = 1; i < pins.length; i++) {
      const a = pins[i - 1];
      const b = pins[i];
      const lift = Math.hypot(b.x - a.x, b.y - a.y) * 0.3;
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      ctx.quadraticCurveTo((a.x + b.x) / 2, Math.min(a.y, b.y) - lift, b.x, b.y);
      ctx.stroke();
    }
    ctx.setLineDash([]);
    pins.forEach((pin, i) => {
      ctx.fillStyle = L.route;
      ctx.beginPath();
      ctx.arc(pin.x, pin.y, 19, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = L.from;
      ctx.font = '700 22px Gelasio';
      ctx.fillText(String(i + 1), pin.x, pin.y + 8);
    });
    ctx.restore();
  }

  stats(ctx, layout, t, { top: statsTop, items: card.stats, figure: 100 });
  ctx.fillStyle = L.siteInk;
  spaced(ctx, DISPLAY_BUSINESS_URL, 3, (text) => fittedText(ctx, text, { x: w / 2, y: bottom + (story ? 70 : 78), width: tw - 140, max: 30, min: 18, family: 'Gelasio', weight: '700' }));
}

const DRAW = {
  ticketNavy: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'navy'),
  ticketCream: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'cream'),
  ticketStub: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'stub'),
  ticketWindowMap: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'windowMap'),
  ticketNavyMap: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'navyMap'),
  ticketCreamMap: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'creamMap'),
  ticketStubMap: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'stubMap'),
  tripRouteNavy: (ctx, layout, kind, card, extras) => tripRouteCard(ctx, layout, card, extras, 'navy'),
  tripRouteBurgundy: (ctx, layout, kind, card, extras) => tripRouteCard(ctx, layout, card, extras, 'burgundy'),
  ticketWindow: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'window'),
};

// ---- Map designs (22 Dec 2026, the user's wish: "not a fan of the blue for the oceans"): the same
// world map and places in other colours, no blue sea, to pick one from
const spread = (list) => Array.from({ length: 14 }, (_, i) => list[i % list.length]);
const flat = (sea) => (ctx, box) => {
  ctx.fillStyle = sea;
  ctx.fillRect(box.x, box.y, box.width, box.height);
};
const soft = (sea, wash) => (ctx, box) => {
  flat(sea)(ctx, box);
  const g = ctx.createRadialGradient(box.x + box.width / 2, box.y + box.height / 2, box.width * 0.1, box.x + box.width / 2, box.y + box.height / 2, box.width * 0.7);
  g.addColorStop(0, 'rgba(255,255,255,0.0)');
  g.addColorStop(1, wash);
  ctx.fillStyle = g;
  ctx.fillRect(box.x, box.y, box.width, box.height);
};

export const MAP_STYLES = Object.freeze([
  { id: 'blue-classic', name: 'Classic atlas blue', note: 'Plain mid blue sea, cream land, slate outlines: a school atlas.', sea: flat('#8fbcd9'), land: '#f6f0dc', edge: '#5b7186', visits: ['#d9734e', '#e2b04a', '#6a9a5c', '#9a6aa8', '#c9577a', '#3f7a8a'] },
  { id: 'blue-pale', name: 'Pale sky blue', note: 'Very light flat blue sea, white land, grey-blue outlines.', sea: flat('#d9e9f4'), land: '#ffffff', edge: '#7e93a6', visits: ['#e2735a', '#f0b84a', '#5a9a6a', '#8a6ab0', '#d9577a', '#3f86b0'] },
  { id: 'blue-deep', name: 'Deep ocean blue', note: 'Rich deep blue sea, sand land, navy outlines.', sea: soft('#1f5f8f', 'rgba(5,30,60,0.35)'), land: '#ece2c6', edge: '#10304f', visits: ['#e9b949', '#e2735a', '#f4f0e0', '#8fd0b5', '#f0a0c0', '#ffd9a0'] },
  { id: 'blue-teal', name: 'Teal blue', note: 'Blue-green sea, ivory land, warm places.', sea: flat('#6fb1b8'), land: '#faf5e4', edge: '#41727a', visits: ['#d9573f', '#e8a93a', '#7a5a9a', '#2f6a8a', '#c9577a', '#5a8a4a'] },
  { id: 'blue-navy-atlas', name: 'Navy atlas', note: 'Navy sea, cream land, gold and coral places.', sea: flat('#163f66'), land: '#efe6cf', edge: '#0a2240', visits: ['#e6b04a', '#e2735a', '#7fb8a0', '#c98ab0', '#ffffff', '#8aa4d0'] },
  { id: 'night-gold', name: 'Night and gold', note: 'Deep navy sea, dark blue land, gold outlines, cream places.', sea: flat('#0a2c50'), land: '#1c4673', edge: '#c9a35c', visits: ['#f6e6b8', '#e6c36f', '#f2b8a0', '#cfe3d0', '#f0d6e0', '#ffffff'] },
  { id: 'sepia', name: 'Sepia chart', note: 'Tea-stained paper sea, parchment land, brown ink.', sea: soft('#dcc796', 'rgba(110,70,25,0.35)'), land: '#f5ead0', edge: '#6b4a22', visits: ['#9c3f27', '#3f6b5f', '#c98a2e', '#7a4a6b', '#5a6f8a', '#b86a3c'] },
  { id: 'blueprint', name: 'Blueprint', note: 'Dark slate sea, land drawn in pale line, bright places.', sea: flat('#1d2b3a'), land: '#27394d', edge: '#9fb6cc', visits: ['#ffd479', '#8fe0c0', '#ff9f8a', '#b9a4ff', '#7fd0ff', '#ffffff'] },
  { id: 'burgundy', name: 'Burgundy and cream', note: 'Burgundy sea, cream land, gold places.', sea: soft('#6b1d16', 'rgba(30,5,3,0.45)'), land: '#f6e8c8', edge: '#4a120d', visits: ['#e6c36f', '#c9a35c', '#f2a65a', '#9bb89a', '#d98c8c', '#fff4d6'] },
  { id: 'charcoal', name: 'Charcoal', note: 'Charcoal sea, slate land, amber and mint places.', sea: flat('#25292f'), land: '#434b56', edge: '#7a8594', visits: ['#f2b84b', '#7fd6b3', '#f08a6a', '#9db4ff', '#e6a0d4', '#ffffff'] },
  { id: 'gold-foil', name: 'Gold foil on navy', note: 'Navy sea, land in gold, places in cream.', sea: soft('#0a2c50', 'rgba(0,10,25,0.5)'), land: '#c9a35c', edge: '#0a2c50', visits: ['#fff4d6', '#ffffff', '#f6d98f', '#e8f0f7', '#f0d6c0', '#d6e6d0'] },
  { id: 'ink', name: 'Black ink', note: 'Off-white paper, black outlines, red places.', sea: flat('#f4efe3'), land: '#ffffff', edge: '#1c1c1c', visits: ['#d6322a', '#1c1c1c', '#e8a33a', '#d6322a', '#555555', '#e8a33a'] },
]);

/** One map style as a PNG blob: the sample map card's places, no card round it. */
export async function drawMapStyle(styleId) {
  const style = MAP_STYLES.find((m) => m.id === styleId);
  const width = 1000;
  const box = { x: 0, y: 0, width, height: (width / 1000) * 470 };
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = box.height;
  const ctx = canvas.getContext('2d');
  const palette = { ...CARD_MAP_LOOK.palette, land: style.land, landEdge: style.edge, ice: style.land, iceEdge: style.edge, brown: style.edge, visits: spread(style.visits) };
  drawMap(ctx, { box, highlight: new Set(SAMPLE_CARDS.map.highlight), splitUk: false, colours: {}, withAntarctica: false, view: null, detail: null, palette, seaPainter: style.sea, radius: 0, edgeWidth: 1.1, frameWidth: 0 });
  return canvasPng(canvas);
}

/** One design of one kind of card as a PNG blob. kind: 'medal' | 'map' | 'year'; format: 'post' | 'story'. */
export async function drawDesignCard({ design, kind, format = 'post' }) {
  const card = SAMPLE_CARDS[kind];
  const layout = cardLayout(format);
  const [, medalPicture] = await Promise.all([loadFonts().then(() => document.fonts?.load?.('700 80px Gelasio')), card.medal ? loadMedalPicture(card.medal) : null]);
  const { canvas, ctx } = cardCanvas(layout);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  const fit = design.startsWith('tripRoute') ? await cardMap(new Set(card.highlight), 'fit') : null;
  DRAW[design](ctx, layout, kind, card, { medalPicture, shown: WORLD_VIEW, fit });
  return canvasPng(canvas);
}

// Kept so a picked design can reuse these without another import
export { cardMap, cardMapBox, namesOf, paintWatercolour };
