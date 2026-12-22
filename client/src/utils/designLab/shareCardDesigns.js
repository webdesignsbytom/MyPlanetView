// Dev server only (22 Dec 2026, the user's wish: the medal, share and social images "are terrible",
// so try new ones): four new looks for the share cards, each drawn for the medal card, the map card
// and the year's cover, as a post or a story. Drawn with the share card's own parts (the map, the
// medal, the fonts) so a look the user picks can be moved into drawShareCard. No tests: the design lab's rule.
import { cardLayout, cardCanvas, cardMap, drawMap, fittedText, loadFonts, canvasPng, paintWatercolour, CARD_MAP_LOOK, cardMapBox, roundedRectPath, namesOf, mapTransform, drawCountryMap, font, textLines, MAP_TOP, MAP_WIDTH, MAP_BOTTOM_NO_ANTARCTICA, loadCardPhoto } from '@/utils/shareCard/drawShareCard';
import { badgeCardOptions, bucketCardOptions, challengeCardOptions, goalCardOptions, oneShotCardOptions, vsCardOptions } from '@/utils/shareCard/cardOptions';
import { ONE_SHOTS } from '@/utils/oneShots/oneShotItems';
import * as ONE_SHOT_PHOTO_DATA from '@/utils/oneShots/oneShotPhotos';
import { oneShotPhotoInfo } from '@/utils/oneShots/oneShotPhotoInfo';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { loadMedalPicture, medalAspect } from '@/utils/achievements/medalArt';
import { WORLD_VIEW, placeBox } from '@/utils/shareCard/cardMapView';
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import { projectToMap } from '@/utils/map/projection';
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

// A year of three trips, for the year cover's new layouts: each trip with its month (0 is January),
// and each country with the month it was first reached that year
const YEAR_TRIPS_SAMPLE = {
  kicker: 'Charlie & Alex’s travels',
  title: '2025',
  tagline: 'My year in travel',
  highlight: ['FR', 'IT', 'PT', 'MA'],
  trips: [
    { title: 'Easter in Europe', month: 3, dates: '12 – 20 Apr', places: ['France', 'Italy'] },
    { title: 'Long weekend in Lisbon', month: 6, dates: '10 – 14 Jul', places: ['Portugal'] },
    { title: 'Christmas in Marrakech', month: 11, dates: '23 – 29 Dec', places: ['Morocco'] },
  ],
  countries: [
    { code: 'FR', name: 'France', month: 3 },
    { code: 'IT', name: 'Italy', month: 3, isNew: true },
    { code: 'PT', name: 'Portugal', month: 6 },
    { code: 'MA', name: 'Morocco', month: 11, isNew: true },
  ],
  stats: [{ value: 4, label: 'Countries' }, { value: 2, label: 'New countries' }, { value: 86, label: 'Photos' }],
};

export const SAMPLE_CARDS = Object.freeze({
  trip: TRIP_SAMPLE,
  yearTrips: YEAR_TRIPS_SAMPLE,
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

// The other share cards the site makes (22 Dec 2026, the user's wish: each on the page as the site
// draws it today and in the ticket look), in the page's order; `short` is its button at the top
export const EXTRA_KINDS = Object.freeze([
  { id: 'bucket', name: 'Bucket list ticked off', short: 'Bucket list' },
  { id: 'oneShot', name: 'Life’s One Shots ticked', short: 'One Shots' },
  { id: 'badge', name: 'Badge earned', short: 'Badge' },
  { id: 'challenge', name: 'Friends challenge result', short: 'Challenge' },
  { id: 'vs', name: 'Vs mode medals', short: 'Vs mode' },
  { id: 'goal', name: 'Goal reached', short: 'Goal' },
]);

// The year cover's layouts (22 Dec 2026), each drawn in the four ticket looks the map card has
// (the user's wish, the same day): a row of four on the page for each
const YEAR_LAYOUTS = Object.freeze([
  { id: 'yearStack', name: 'A stack of the year’s tickets', note: 'The year’s trips as small cream tickets piled on the navy one, each with its month on a burgundy stub, its name, dates and countries. Up to four (five in a story), then “+ 2 more trips”. No world map.' },
  { id: 'yearShapes', name: 'The countries as shapes', note: 'Each country the year went to drawn as its own outline, with the month it was reached; a new country in gold with a NEW tag. No world map.' },
  { id: 'yearMonths', name: 'Months on the stub', note: 'The stub is twelve tear-off months, the months travelled in gold with their countries’ codes. The numbers move up under the year; the world map stays.' },
  { id: 'yearShapesMonths', name: 'Shapes and months together', note: 'The countries as shapes on the ticket and the twelve months on the stub, the numbers under the year.' },
]);
const YEAR_LOOKS = Object.freeze([
  { suffix: '', look: 'navy', name: 'navy' },
  { suffix: 'Cream', look: 'cream', name: 'cream', note: 'The same in the cream ticket with navy words, laid on navy leather: the small tickets navy, the shapes navy (a new country gold), the months travelled in gold-brown.' },
  { suffix: 'Stub', look: 'stub', name: 'torn stub', note: 'The same as a navy ticket and its cream stub torn apart, the numbers or the twelve months on the stub.' },
  { suffix: 'Window', look: 'window', name: 'admit one', note: 'The same navy ticket with an ADMIT ONE band, on burgundy.' },
]);

// The site's red and tan badge sticker is gone from the badge cards (the user's wish, 22 Dec 2026):
// the badge is drawn only as the little country badges
const NOT_BADGE = EXTRA_KINDS.map((kind) => kind.id).filter((id) => id !== 'badge');

export const DESIGNS = Object.freeze([
  { id: 'ticketNavy', name: 'Site ticket: navy', note: 'The site’s navy ticket: side punches, dashed gold line inside a fine gold edge, barcode, a stub for the numbers.', group: 'ticket', kinds: ['map'] },
  { id: 'ticketCream', name: 'Site ticket: cream', note: 'The same ticket in cream with navy words, laid on navy leather.', group: 'ticket', kinds: ['map'] },
  { id: 'ticketStub', name: 'Site ticket: torn stub', note: 'A navy ticket and its cream stub torn apart, the numbers on the stub.', group: 'ticket', kinds: ['map'] },
  { id: 'ticketWindowMap', name: 'Map ticket: admit one', note: 'The admit one ticket with the world in gold outline across its face, with the medal straight on the navy. Medal card only.', group: 'ticket', kinds: ['medal'] },
  { id: 'ticketCreamMap', name: 'Map ticket: cream', note: 'The cream site ticket with the world in navy outline across its face. Medal card only.', group: 'ticket', kinds: ['medal'] },
  { id: 'ticketNavyMap', name: 'Map ticket: navy', note: 'The navy site ticket with the world in gold outline across its face, under the medal and words. Medal card only: the map and year cards already have a map.', group: 'ticket', kinds: ['medal'] },
  { id: 'ticketStubMap', name: 'Map ticket: torn stub', note: 'The torn navy ticket and cream stub, the world in gold outline across the ticket. Medal card only.', group: 'ticket', kinds: ['medal'] },
  { id: 'ticketWindow', name: 'Site ticket: admit one', note: 'Navy ticket with an ADMIT ONE band, the picture straight on the navy.', group: 'ticket', kinds: ['map'] },
  { id: 'tripRouteNavy', name: 'Trip route: navy', note: 'A close-up map of the trip’s places with a dotted route, the stops listed like boarding-pass legs with their dates and nights, and a strip of the trip’s days with the arrival days stamped.', section: 'tripJourney', kinds: ['trip', 'tripLong'] },
  { id: 'tripRouteBurgundy', name: 'Trip route: burgundy', note: 'The same trip layout as a burgundy ticket on navy, the map in cream.', section: 'tripJourney', kinds: ['trip', 'tripLong'] },
  { id: 'ticketNavyOpen', name: 'Site ticket: navy', note: 'The navy ticket with the bigger map: no box, the world across the ticket’s width on the ticket’s own navy, cream land with navy borders, the places in gold and burgundy, a gold pin on the small ones.', section: 'mapOpen', kinds: ['map'] },
  { id: 'ticketCreamOpen', name: 'Site ticket: cream', note: 'The cream ticket with the bigger map: white land outlined in navy on the cream, the places in gold and burgundy, gold pins on the small ones.', section: 'mapOpen', kinds: ['map'] },
  { id: 'ticketStubOpen', name: 'Site ticket: torn stub', note: 'The torn navy ticket and cream stub with the bigger map on the navy.', section: 'mapOpen', kinds: ['map'] },
  { id: 'ticketWindowOpen', name: 'Site ticket: admit one', note: 'The admit one ticket with the bigger map on the navy.', section: 'mapOpen', kinds: ['map'] },
  ...YEAR_LAYOUTS.flatMap((layout) =>
    YEAR_LOOKS.map((look) => ({ id: `${layout.id}${look.suffix}`, name: `${layout.name}: ${look.name}`, note: look.note ?? layout.note, section: 'yearLayouts', kinds: ['yearTrips'] })),
  ),
  { id: 'extraNavy', name: 'Site ticket: navy', note: 'The navy site ticket: the picture on the navy, the lines under it, the numbers on the stub. A photo is a white-edged print, slightly turned; a place is a close-up map on the Navy atlas sea.', section: 'extra', kinds: NOT_BADGE },
  { id: 'extraCream', name: 'Site ticket: cream', note: 'The same ticket in cream with navy words, laid on navy leather.', section: 'extra', kinds: NOT_BADGE },
  { id: 'extraStub', name: 'Site ticket: torn stub', note: 'A navy ticket and its cream stub torn apart, the numbers on the stub.', section: 'extra', kinds: NOT_BADGE },
  ...[
    ['Navy', 'navy', 'The badge as little round badges, one for each country it counts, the country’s outline inside: navy with a gold rim, the tenth (the one that earned it) gold. Navy, cream and gold only.'],
    ['Cream', 'cream', 'The same little badges on the cream ticket, laid on navy leather.'],
    ['Stub', 'torn stub', 'The same little badges on the torn navy ticket, the numbers on the cream stub.'],
  ].map(([suffix, look, note]) => ({ id: `extra${suffix}Circles`, name: `Country badges: ${look}`, note, section: 'extra', kinds: ['badge'] })),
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

function ticketCard(ctx, layout, kind, card, extras, look, { openMap = false } = {}) {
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
    const headBottom = heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: top + 130, ...(kind === 'year' ? YEAR_HEAD : { titleDy: 72 }) });
    const slot = pictureSlot(layout, kind);
    const sTop = Math.max(slot.top + 20, top + (kind === 'year' ? 350 : kind === 'medal' ? 285 : 240));
    const avail = top + mainH - 100 - sTop - (kind === 'medal' ? NAME_ROOM : 0);
    // The open map stays clear of the side punches (26px round, 70px above the tear)
    if (openMap && kind === 'map') openWorld(ctx, { x: x + 16, y: headBottom + 30, width: tw - 32, height: top + mainH - 70 - 40 - (headBottom + 30) }, card, false);
    else picture(ctx, kind, { x: x + 50, y: sTop, width: tw - 100, height: Math.min(slot.height, avail) }, card, extras, t, { radius: 18 });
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
    const headBottom = heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: top + 172, ...(kind === 'year' ? YEAR_HEAD : { titleDy: 72 }) });
    const slot = pictureSlot(layout, kind);
    const winTop = Math.max(slot.top + 30, top + (kind === 'year' ? 395 : kind === 'medal' ? 320 : 290));
    const winH = Math.min(kind === 'medal' ? slot.height : 440, perf - 50 - winTop - (kind === 'medal' ? NAME_ROOM : 0));
    const win = { x: x + 50, y: winTop, width: tw - 100, height: winH };
    // No cream window and no glow: the medal or the map sits straight on the navy ticket
    if (kind === 'medal') drawMedalIn(ctx, { x: win.x, y: win.y, width: win.width, height: win.height }, extras.medalPicture);
    else if (openMap) openWorld(ctx, { x: x + 16, y: headBottom + 30, width: tw - 32, height: perf - 30 - (headBottom + 30) }, card, false);
    else drawWorld(ctx, { x: win.x, y: win.y + (win.height - (win.width / 1000) * 470) / 2, width: win.width, height: (win.width / 1000) * 470 }, card, extras.shown, t, 18);
  } else {
    const headBottom = heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: top + 130, ...(kind === 'year' ? YEAR_HEAD : { titleDy: 72 }) });
    const slot = pictureSlot(layout, kind);
    const sTop = Math.max(slot.top + 20, top + (kind === 'year' ? 350 : kind === 'medal' ? 285 : 240));
    const avail = perf - 40 - sTop - (kind === 'medal' ? NAME_ROOM : 0);
    if (openMap && kind === 'map') openWorld(ctx, { x: x + 16, y: headBottom + 30, width: tw - 32, height: perf - 30 - (headBottom + 30) }, card, look.startsWith('cream'));
    else picture(ctx, kind, { x: x + 50, y: sTop, width: tw - 100, height: Math.min(slot.height, avail) }, card, extras, t, { radius: 18 });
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
// The room between the trip card's kicker and the trip's name
const TITLE_LEAD = 34;
const ROUTE_CREAM_MAP ={ id: 'cream-route', sea: (c, b) => { c.fillStyle = '#f1e6cc'; c.fillRect(b.x, b.y, b.width, b.height); }, land: '#fffdf6', edge: '#5b3a30', visits: ['#c9a35c', '#8a2a20', '#2f6a6a', '#d98c5f', '#6d7fa3', '#a65b7a'] };

/**
 * A trip's saved name, centred at `x`: on one line as big as fits (110 down to 72px), else on two
 * lines (72 down to 46px), else two lines at 46px with the rest cut with "…". `top` is the kicker's
 * baseline; the name's capitals start about TITLE_LEAD below it. -> the foot of its last line's
 * descenders, so what comes under it clears a big name's "p" and "g" as well as a small one's
 */
function tripTitle(ctx, { title, x, top, width, ink }) {
  ctx.fillStyle = ink;
  for (let size = 110; size >= 72; size -= 2) {
    ctx.font = font(size, 'Gelasio', '700');
    if (ctx.measureText(title).width <= width) {
      const baseline = top + TITLE_LEAD + size * 0.76;
      ctx.fillText(title, x, baseline);
      return baseline + size * 0.24;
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
  const first = top + TITLE_LEAD + size * 0.76;
  lines.forEach((line, i) => ctx.fillText(line, x, first + i * size * 1.1));
  return first + (lines.length - 1) * size * 1.1 + size * 0.24;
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
  ctx.fillText(card.tagline, mid, titleBottom + 42);
  const headBottom = titleBottom + 42;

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

// ---- The map card's open map (22 Dec 2026, the user's wish: a bigger map, a new sea, the site's
// colours and pins): no box round it, the world as wide as the ticket and cut to where its land
// is, the ticket's own colour for the sea (the Navy atlas look: cream land, navy borders; on the
// cream ticket white land outlined in navy), the places in gold and burgundy, and a gold pin on
// each place too small to see at phone size
// (gold and burgundy in turn for drawMap's fourteen visit colours)
const SITE_VISITS = Array.from({ length: 14 }, (_, i) => (i % 2 ? '#8a2a20' : '#d6a640'));
const OPEN_MAP = {
  navy: { land: '#efe6cf', edge: '#0a2240', visits: SITE_VISITS, pin: '#e6c36f', pinEdge: '#0a2240' },
  cream: { land: '#ffffff', edge: '#16406e', visits: SITE_VISITS, pin: '#e6c36f', pinEdge: '#0a2c50' },
};
// A place less than this many pixels across gets a pin (on a phone, about a third of that)
const PIN_UNDER = 30;
// Where the world's main land is, left to right in map units: Alaska to New Zealand. Hawaii, the
// Aleutians' far end and the small Pacific islands (Samoa, Tonga, Fiji) are outside, so the land
// runs the ticket's width; a place visited out there (its pin, as the US's outline reaches round
// the world with the Aleutians) widens it
const OPEN_LEFT = 240;
const OPEN_RIGHT = 1935;

// A map pin with its point at (x, y): a gold head with a navy edge and a navy dot in it
function mapPin(ctx, { x, y }, look, r = 8) {
  const d = r * 2.1;
  const turn = Math.acos(r / d);
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.35)';
  ctx.shadowBlur = 4;
  ctx.shadowOffsetY = 1.5;
  ctx.beginPath();
  ctx.moveTo(x, y);
  ctx.arc(x, y - d, r, Math.PI / 2 + turn, Math.PI / 2 - turn, false);
  ctx.closePath();
  ctx.fillStyle = look.pin;
  ctx.fill();
  ctx.restore();
  ctx.strokeStyle = look.pinEdge;
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.fillStyle = look.pinEdge;
  ctx.beginPath();
  ctx.arc(x, y - d, r * 0.36, 0, Math.PI * 2);
  ctx.fill();
}

function openWorld(ctx, area, card, onCream) {
  const look = onCream ? OPEN_MAP.cream : OPEN_MAP.navy;
  const pinXs = card.highlight.map((code) => COUNTRY_BY_CODE[code]?.pinX).filter(Number.isFinite);
  const left = Math.max(0, Math.min(OPEN_LEFT, ...pinXs.map((px) => px - 30)));
  const right = Math.min(MAP_WIDTH, Math.max(OPEN_RIGHT, ...pinXs.map((px) => px + 30)));
  const view = [left, MAP_TOP, right - left, MAP_BOTTOM_NO_ANTARCTICA - MAP_TOP];
  const scale = Math.min(area.width / view[2], area.height / view[3]);
  const box = { x: area.x + (area.width - view[2] * scale) / 2, y: area.y + (area.height - view[3] * scale) / 2, width: view[2] * scale, height: view[3] * scale };
  const palette = { ...CARD_MAP_LOOK.palette, land: look.land, landEdge: look.edge, ice: look.land, iceEdge: look.edge, brown: look.edge, visits: look.visits };
  drawMap(ctx, { box, highlight: new Set(card.highlight), splitUk: false, colours: {}, withAntarctica: false, view, detail: null, palette, seaPainter: () => {}, radius: 0, edgeWidth: 1.1, frameWidth: 0 });
  const tf = mapTransform({ box, view });
  card.highlight
    .map((code) => {
      const place = COUNTRY_BY_CODE[code];
      if (!place || !Number.isFinite(place.pinX)) return null;
      const b = placeBox(code);
      const across = b ? Math.max(b[2] - b[0], b[3] - b[1]) * tf.scale : 0;
      return across < PIN_UNDER ? { x: tf.x + place.pinX * tf.scale, y: tf.y + place.pinY * tf.scale } : null;
    })
    .filter(Boolean)
    .sort((a, b) => a.y - b.y)
    .forEach((pin) => mapPin(ctx, pin, look));
}

// ---- The year cover's new layouts (22 Dec 2026, the user's wish: the map card and the year cover
// looked the same, a ticket with a world map on it). On the navy site ticket: the year's trips as a
// stack of small tickets, its countries as their own shapes, and its months on the stub
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const MONTH_NAMES = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

function siteLine(ctx, { w, bottom, story, ink }) {
  ctx.fillStyle = ink;
  spaced(ctx, DISPLAY_BUSINESS_URL, 3, (text) => fittedText(ctx, text, { x: w / 2, y: bottom + (story ? 70 : 78), width: w - 308, max: 30, min: 18, family: 'Gelasio', weight: '700' }));
}

/**
 * The year's ticket in one of the map card's looks (`look`: navy, cream, stub, window), its barcode
 * and count of trips, and "2025" under the kicker, with the tagline or (`statsLine`) the year's
 * numbers in one line under it. Gelasio's figures hang below the line (the 5 of 2025), so what's
 * under the year sits lower than on the first year covers. -> the sizes: the room in the middle
 * (`areaTop`, `areaBottom`), the stub's (`stub`, with the colours of what's drawn on it), the
 * colours of the countries' shapes, and `drawStats` for the numbers on the stub
 */
function yearTicketBase(ctx, layout, card, { statsLine = false, look = 'navy' } = {}) {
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
  const cream = look === 'cream';
  const torn = look === 'stub';
  const gapBelow = story ? 56 : 34;
  let areaBottom = perf - gapBelow;
  let stubTop = statsTop;
  if (torn) {
    // Two pieces torn apart, as the map card's torn stub; the punches are in the sides, clear of the middle
    const gap = 26;
    const mainH = perf - top - gap / 2 + 12;
    drawTicket(ctx, { x, y: top, w: tw, h: mainH, from: L.from, to: L.to, py: top + mainH - 70, pr: 26 });
    stubTop = top + mainH + gap;
    drawTicket(ctx, { x, y: stubTop, w: tw, h: bottom - stubTop, from: '#fffaf0', to: '#f1e1c3', py: stubTop + (bottom - stubTop) / 2, pr: 22, dash: 'rgba(138,106,44,0.6)' });
    areaBottom = top + mainH - (story ? 60 : 40);
  } else {
    drawTicket(ctx, { x, y: top, w: tw, h: bottom - top, from: L.from, to: L.to, py: perf, pr: 28 });
    perforation(ctx, x + 40, x + tw - 40, perf, L.perf);
  }
  const stripInk = cream ? '#0a2c50' : '#e6c36f';
  barcode(ctx, x + 60, top + 44, 250, 38, 5, stripInk);
  const trips = card.trips.length;
  ctx.fillStyle = stripInk;
  ctx.textAlign = 'right';
  ctx.font = '700 26px Gelasio';
  ctx.fillText(`${trips} ${trips === 1 ? 'TRIP' : 'TRIPS'}`, x + tw - 60, top + 72);
  ctx.textAlign = 'center';
  let kickerY = top + 130;
  if (look === 'window') {
    ctx.fillStyle = '#e6c36f';
    spaced(ctx, 'Admit one', 10, (text) => fittedText(ctx, text, { x: w / 2, y: top + 126, width: tw - 200, max: 34, min: 22, family: 'Gelasio', weight: '700' }));
    kickerY = top + 172;
  }
  let headBottom = heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: statsLine ? null : card.tagline, big: true, y: kickerY, titleMax: 150, titleDy: 128, taglineDy: 84 });
  if (statsLine) {
    headBottom += 74;
    ctx.fillStyle = L.sub;
    const words = card.stats.map((s) => `${s.value.toLocaleString('en-GB')} ${s.label}`).join('  ·  ');
    spaced(ctx, words, 4, (text) => fittedText(ctx, text, { x: w / 2, y: headBottom, width: tw - 120, max: 28, min: 18, family: 'Gelasio', weight: '700' }));
  }
  // What's drawn on the stub: on the torn stub's cream piece, navy and gold-brown
  const onStub = torn ? { ink: '#0a2c50', muted: '#4b5b6c', rule: '#c9a35c', sub: '#8a6a2c', fill: '#fffaf0' } : { ink: L.ink, muted: L.muted, rule: L.rule, sub: L.sub, fill: L.from };
  // The countries' shapes: cream land on a navy ticket, navy on the cream one; a new one in gold
  const shape = cream ? { fill: '#16406e', edge: '#0a2c50', newFill: '#c9a35c', newEdge: '#0a2c50' } : { fill: L.land, edge: L.sub, newFill: L.sub, newEdge: '#fdf3dc' };
  const drawStats = (items) =>
    torn
      ? stats(ctx, layout, { ...t, ink: '#0a2c50', muted: '#4b5b6c', rule: '#c9a35c' }, { top: stubTop + (bottom - stubTop) / 2 - 100, items, figure: 90 })
      : stats(ctx, layout, t, { top: statsTop, items, figure: 100 });
  return { L, t, w, x, tw, top, bottom, statsTop, perf, story, headBottom, cream, areaTop: headBottom + (story ? 80 : 46), areaBottom, stub: { top: stubTop, bottom, ...onStub }, shape, drawStats };
}

// A landscape ticket with half-circle punches in its top and bottom edges at `px`, where its stub tears off
function sideTicketPath(ctx, x, y, w, h, r, px, pr) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(px - pr, y);
  ctx.arc(px, y, pr, Math.PI, 0, true);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(px + pr, y + h);
  ctx.arc(px, y + h, pr, 0, Math.PI, true);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

// One trip as a small cream ticket (navy on the cream ticket, `onCream`): its month on a burgundy
// stub, its name, dates and countries
function miniTripTicket(ctx, { x, y, w, h, trip, onCream = false }) {
  const stubW = Math.round(h * 1.15);
  const px = x + stubW;
  const pr = 14;
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.45)';
  ctx.shadowBlur = 26;
  ctx.shadowOffsetY = 10;
  const body = ctx.createLinearGradient(x, y, x + w, y + h);
  body.addColorStop(0, onCream ? '#17436f' : '#fffaf0');
  body.addColorStop(1, onCream ? '#081f3a' : '#f1e1c3');
  ctx.fillStyle = body;
  sideTicketPath(ctx, x, y, w, h, 16, px, pr);
  ctx.fill();
  ctx.restore();
  ctx.save();
  sideTicketPath(ctx, x, y, w, h, 16, px, pr);
  ctx.clip();
  const stub = ctx.createLinearGradient(x, y, px, y + h);
  stub.addColorStop(0, '#8a2a20');
  stub.addColorStop(1, '#4d100c');
  ctx.fillStyle = stub;
  ctx.fillRect(x, y, stubW, h);
  ctx.restore();
  ctx.strokeStyle = '#c9a35c';
  ctx.lineWidth = 2.5;
  sideTicketPath(ctx, x, y, w, h, 16, px, pr);
  ctx.stroke();
  ctx.save();
  ctx.setLineDash([8, 7]);
  ctx.beginPath();
  ctx.moveTo(px, y + pr + 8);
  ctx.lineTo(px, y + h - pr - 8);
  ctx.stroke();
  ctx.restore();

  ctx.textAlign = 'center';
  ctx.fillStyle = '#fdf3dc';
  spaced(ctx, MONTHS[trip.month], 4, (text) => fittedText(ctx, text, { x: x + stubW / 2, y: y + h * 0.5, width: stubW - 24, max: Math.round(h * 0.3), min: 20, family: 'Gelasio', weight: '700' }));
  ctx.textAlign = 'left';
  const tx = px + 34;
  const room = x + w - 34 - tx;
  ctx.fillStyle = onCream ? '#fdf3dc' : '#0a2c50';
  fittedText(ctx, trip.title, { x: tx, y: y + h * 0.4, width: room, max: Math.round(h * 0.27), min: Math.round(h * 0.17), family: 'Gelasio', weight: '700' });
  ctx.fillStyle = onCream ? '#e6c36f' : '#8a6a2c';
  spaced(ctx, `${trip.dates}  ·  ${trip.places.join(', ')}`, 2, (text) => fittedText(ctx, text, { x: tx, y: y + h * 0.66, width: room, max: Math.round(h * 0.135), min: 14, family: 'Gelasio', weight: '700' }));
  ctx.textAlign = 'center';
}

function yearStackCard(ctx, layout, card, look = 'navy') {
  const g = yearTicketBase(ctx, layout, card, { look });
  const { areaTop, areaBottom } = g;
  const shown = card.trips.slice(0, g.story ? 5 : 4);
  const more = card.trips.length - shown.length;
  const room = areaBottom - areaTop - (more ? 44 : 0);
  const ticketH = g.story ? 200 : 156;
  const ticketW = g.tw - 150;
  // Piled so each shows its name and its dates line above the next one, spread out when there's room
  const step = shown.length > 1 ? Math.min(ticketH * (g.story ? 1.05 : 0.95), (room - ticketH) / (shown.length - 1)) : 0;
  const pile = ticketH + step * (shown.length - 1);
  const firstY = areaTop + (room - pile) / 2;
  const tilts = [-3, 2.4, -1.6, 2.8, -2.2];
  const shifts = [-20, 24, -10, 18, -22];
  shown.forEach((trip, i) => {
    ctx.save();
    ctx.translate(g.w / 2 + shifts[i % 5], firstY + i * step + ticketH / 2);
    ctx.rotate((tilts[i % 5] * Math.PI) / 180);
    miniTripTicket(ctx, { x: -ticketW / 2, y: -ticketH / 2, w: ticketW, h: ticketH, trip, onCream: g.cream });
    ctx.restore();
  });
  if (more) {
    ctx.fillStyle = g.L.sub;
    ctx.font = 'italic 400 32px Gelasio';
    ctx.fillText(`+ ${more} more ${more === 1 ? 'trip' : 'trips'}`, g.w / 2, areaBottom - 4);
  }
  g.drawStats(card.stats);
  siteLine(ctx, { w: g.w, bottom: g.bottom, story: g.story, ink: g.L.siteInk });
}

// One country's outline (its main stretch of land, placeBox) fitted in `box`, cut to `clip`
function placeShape(ctx, code, box, clip, { fill, edge, bounds = placeBox(code) }) {
  const paths = COUNTRY_SHAPES[code];
  if (!bounds || !paths) return;
  const [x0, y0, x1, y1] = bounds;
  const scale = Math.min(box.w / (x1 - x0), box.h / (y1 - y0));
  ctx.save();
  ctx.beginPath();
  ctx.rect(clip.x, clip.y, clip.w, clip.h);
  ctx.clip();
  ctx.translate(box.x + box.w / 2 - ((x0 + x1) / 2) * scale, box.y + box.h / 2 - ((y0 + y1) / 2) * scale);
  ctx.scale(scale, scale);
  ctx.lineJoin = 'round';
  ctx.lineWidth = 2.5 / scale;
  ctx.fillStyle = fill;
  ctx.strokeStyle = edge;
  for (const d of paths) {
    const path = new Path2D(d);
    ctx.fill(path);
    ctx.stroke(path);
  }
  ctx.restore();
}

function newTag(ctx, { x, y, colour }) {
  ctx.strokeStyle = colour;
  ctx.lineWidth = 2;
  roundedRectPath(ctx, x, y - 15, 70, 30, 15);
  ctx.stroke();
  ctx.fillStyle = colour;
  ctx.font = '700 16px Gelasio';
  ctx.textAlign = 'center';
  spaced(ctx, 'New', 3, (text) => ctx.fillText(text, x + 36, y + 6));
}

// The year's countries as tiles in a grid: the shape, its name and the month it was reached.
// Wide tiles put the words beside the shape, narrow ones under it
function countryTiles(ctx, g, card, { top, bottom }) {
  const list = card.countries.slice(0, 12);
  const n = list.length;
  const cols = n <= 2 ? n : n <= 4 ? 2 : n <= 9 ? 3 : 4;
  const rows = Math.ceil(n / cols);
  const gap = 18;
  const areaW = g.tw - 100;
  const cellW = (areaW - gap * (cols - 1)) / cols;
  const cellH = Math.min(g.story ? 340 : 260, (bottom - top - gap * (rows - 1)) / rows);
  const firstY = top + (bottom - top - (cellH * rows + gap * (rows - 1))) / 2;
  const wide = cellW > 340;
  list.forEach((country, i) => {
    const row = Math.floor(i / cols);
    const col = i % cols;
    const inRow = row === rows - 1 ? n - row * cols : cols;
    const cx = g.x + 50 + (areaW - (inRow * cellW + (inRow - 1) * gap)) / 2 + col * (cellW + gap);
    const cy = firstY + row * (cellH + gap);
    ctx.save();
    ctx.strokeStyle = g.L.rule;
    ctx.globalAlpha = 0.45;
    ctx.lineWidth = 2;
    ctx.setLineDash([6, 6]);
    roundedRectPath(ctx, cx, cy, cellW, cellH, 18);
    ctx.stroke();
    ctx.restore();
    const look = country.isNew ? { fill: g.shape.newFill, edge: g.shape.newEdge } : { fill: g.shape.fill, edge: g.shape.edge };
    const clip = { x: cx + 4, y: cy + 4, w: cellW - 8, h: cellH - 8 };
    if (wide) {
      const shapeW = cellW * 0.44;
      placeShape(ctx, country.code, { x: cx + 22, y: cy + 22, w: shapeW, h: cellH - 44 }, clip, look);
      const tx = cx + 22 + shapeW + 26;
      const room = cx + cellW - 20 - tx;
      const mid = cy + cellH / 2;
      ctx.textAlign = 'left';
      ctx.fillStyle = g.L.ink;
      fittedText(ctx, country.name, { x: tx, y: mid - (country.isNew ? 14 : 2), width: room, max: 36, min: 20, family: 'Gelasio', weight: '700' });
      ctx.fillStyle = g.L.sub;
      ctx.font = 'italic 400 28px Gelasio';
      ctx.fillText(MONTH_NAMES[country.month], tx, mid + (country.isNew ? 24 : 36));
      if (country.isNew) newTag(ctx, { x: tx, y: mid + 62, colour: g.L.sub });
    } else {
      placeShape(ctx, country.code, { x: cx + 16, y: cy + 16, w: cellW - 32, h: cellH - 104 }, clip, look);
      ctx.textAlign = 'center';
      ctx.fillStyle = g.L.ink;
      fittedText(ctx, country.name, { x: cx + cellW / 2, y: cy + cellH - 52, width: cellW - 24, max: 30, min: 16, family: 'Gelasio', weight: '700' });
      ctx.fillStyle = g.L.sub;
      ctx.font = 'italic 400 24px Gelasio';
      ctx.fillText(`${MONTH_NAMES[country.month]}${country.isNew ? ' · new' : ''}`, cx + cellW / 2, cy + cellH - 20);
    }
    ctx.textAlign = 'center';
  });
}

// The stub as twelve tear-off months, the months travelled filled in gold with their countries' codes
function monthStub(ctx, g, card) {
  const byMonth = new Map();
  card.countries.forEach((c) => byMonth.set(c.month, [...(byMonth.get(c.month) ?? []), c.code]));
  const S = g.stub;
  const left = g.x + 44;
  const cw = (g.tw - 88) / 12;
  const top = S.top + 4;
  const bottom = S.bottom - 30;
  for (let m = 0; m < 12; m++) {
    const cx = left + m * cw;
    if (m) {
      ctx.save();
      ctx.strokeStyle = S.rule;
      ctx.globalAlpha = 0.5;
      ctx.lineWidth = 2;
      ctx.setLineDash([5, 6]);
      ctx.beginPath();
      ctx.moveTo(cx, top + 6);
      ctx.lineTo(cx, bottom - 6);
      ctx.stroke();
      ctx.restore();
    }
    const codes = byMonth.get(m);
    if (codes) {
      ctx.fillStyle = S.sub;
      roundedRectPath(ctx, cx + 6, top + 8, cw - 12, bottom - top - 16, 10);
      ctx.fill();
    }
    ctx.fillStyle = codes ? S.fill : S.muted;
    spaced(ctx, MONTHS[m], 0, (text) => fittedText(ctx, text, { x: cx + cw / 2, y: top + 50, width: cw - 22, max: 19, min: 13, family: 'Gelasio', weight: '700' }));
    if (codes) {
      ctx.fillStyle = S.fill;
      const shown = codes.length > 3 ? [...codes.slice(0, 2), `+${codes.length - 2}`] : codes;
      shown.forEach((code, k) => fittedText(ctx, code, { x: cx + cw / 2, y: top + 92 + k * 28, width: cw - 22, max: 20, min: 13, family: 'Gelasio', weight: '700' }));
    } else {
      ctx.save();
      ctx.strokeStyle = S.muted;
      ctx.globalAlpha = 0.45;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(cx + cw / 2, top + 98, 12, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }
  }
}

function yearShapesCard(ctx, layout, card, { months = false, look = 'navy' } = {}) {
  const g = yearTicketBase(ctx, layout, card, { statsLine: months, look });
  countryTiles(ctx, g, card, { top: g.areaTop, bottom: g.areaBottom });
  if (months) monthStub(ctx, g, card);
  else g.drawStats(card.stats);
  siteLine(ctx, { w: g.w, bottom: g.bottom, story: g.story, ink: g.L.siteInk });
}

function yearMonthsCard(ctx, layout, card, look = 'navy') {
  const g = yearTicketBase(ctx, layout, card, { statsLine: true, look });
  const { areaTop: top, areaBottom: bottom } = g;
  const width = g.tw - 100;
  const height = Math.min((width / 1000) * 470, bottom - top);
  drawWorld(ctx, { x: g.x + 50, y: top + (bottom - top - height) / 2, width, height }, card, null, g.t, 18);
  monthStub(ctx, g, card);
  siteLine(ctx, { w: g.w, bottom: g.bottom, story: g.story, ink: g.L.siteInk });
}

// ---- The other share cards in the ticket look (22 Dec 2026, the user's wish). Their words are the
// site's own (cardOptions.js) from a sample: what the mock-ups add is the corner's words, a
// kicker without the date when the corner shows it, and the lines under the picture
const SAMPLE_DAY = '2026-12-22T10:00:00.000Z';
const SAMPLE_MAP = { stats: { countries: 15, continents: 5, landmarks: 25 }, visits: [], splitUk: false };
// Served by the dev server from assets/ (vite.config.js): a test photo, and a One Shot's Commons photo
const BUCKET_PHOTO = '/seed-photos/cinque-terre/display.webp';
const ONE_SHOT_KEY = 'african-elephant';

let extraSamples = null;
function extraSample() {
  if (!extraSamples) {
    const shot = ONE_SHOTS.find((item) => item.key === ONE_SHOT_KEY);
    const ticks = ONE_SHOTS.filter((item) => item.list === shot.list && item.key !== ONE_SHOT_KEY)
      .slice(0, 10)
      .map((item) => ({ itemKey: item.key }))
      .concat({ itemKey: ONE_SHOT_KEY });
    const credit = oneShotPhotoInfo(ONE_SHOT_PHOTO_DATA, ONE_SHOT_KEY);
    const original = {
      bucket: bucketCardOptions({ title: 'Walk the Cinque Terre', countryCode: 'IT', moment: { countryCode: 'IT', photos: [{ kind: 'PHOTO', displayUrl: BUCKET_PHOTO }] } }, { items: 24, done: 7 }),
      oneShot: oneShotCardOptions(shot, { countryCode: 'TZ', photos: [] }, { photo: { ...credit, webp: `/local-media/oneShotPhotos/${ONE_SHOT_KEY}-480.webp` }, ticks }),
      badge: badgeCardOptions({ key: 'countries-10', group: 'countries', earnedAt: SAMPLE_DAY }, SAMPLE_MAP),
      challenge: challengeCardOptions({ title: 'most landmarks this summer', measure: 'LANDMARKS', result: { medal: 'GOLD', rank: 1, memberCount: 6, count: 12 } }),
      vs: vsCardOptions({ title: 'The Smiths vs the Joneses', members: [{ isYou: true, gold: 3, silver: 2, bronze: 1, place: 1, counting: true }, { counting: true }, { counting: true }, { counting: true }] }),
      goal: goalCardOptions({ kind: 'REGION', region: 'scandinavia', progress: { have: 3, need: 3, done: ['DK', 'NO', 'SE'] }, achievedAt: SAMPLE_DAY }, SAMPLE_MAP),
    };
    const day = '22 DEC 2026';
    extraSamples = {
      original,
      ticket: {
        bucket: { ...original.bucket, corner: '7 OF 24', captions: [{ style: 'place', text: 'Italy' }] },
        oneShot: { ...original.oneShot, corner: 'SEEN IT', captions: [{ style: 'place', text: 'Tanzania' }, { style: 'credit', text: original.oneShot.photoCredit }] },
        badge: { ...original.badge, kicker: 'New badge', corner: day, captions: [{ style: 'note', text: original.badge.note }] },
        challenge: { ...original.challenge, corner: '1ST OF 6', captions: [{ style: 'awarded', text: 'Charlie' }, { style: 'note', text: original.challenge.note }] },
        vs: { ...original.vs, corner: '1ST OF 4', captions: [{ style: 'note', text: original.vs.note }] },
        goal: { ...original.goal, kicker: 'Goal reached', corner: day, captions: [{ style: 'place', text: namesOf(new Set(original.goal.highlight)).join(', ') }] },
      },
    };
  }
  return extraSamples;
}

// The close-up map of a place on these cards: the Navy atlas look in a rounded box, the places in
// the site's gold and burgundy
const CLOSE_UP = { sea: '#163f66', land: '#efe6cf', edge: '#0a2240' };
function closeUpMap(ctx, box, card, shown) {
  const palette = { ...CARD_MAP_LOOK.palette, land: CLOSE_UP.land, landEdge: CLOSE_UP.edge, ice: CLOSE_UP.land, iceEdge: CLOSE_UP.edge, brown: CLOSE_UP.edge, visits: SITE_VISITS };
  const sea = (c, b) => {
    c.fillStyle = CLOSE_UP.sea;
    c.fillRect(b.x, b.y, b.width, b.height);
  };
  if (shown?.kind === 'country') drawCountryMap(ctx, { box, geo: shown.geo, palette, seaPainter: sea, radius: 18, frameWidth: 0 });
  else drawMap(ctx, { box, highlight: new Set(card.highlight), splitUk: false, colours: {}, withAntarctica: false, view: shown?.view ?? null, detail: shown?.detail ?? null, palette, seaPainter: sea, radius: 18, edgeWidth: 1.2, frameWidth: 0 });
}

// A photo as a print, slightly turned: a white edge (a photo's frame is white) and a soft shadow,
// the photo cropped to fill it
function photoPrint(ctx, box, picture) {
  const border = 16;
  const w = box.width - 70;
  const h = box.height - 44;
  const pw = picture.width;
  const ph = picture.height;
  ctx.save();
  ctx.translate(box.x + box.width / 2, box.y + box.height / 2);
  ctx.rotate((-2 * Math.PI) / 180);
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.4)';
  ctx.shadowBlur = 26;
  ctx.shadowOffsetY = 10;
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(-w / 2, -h / 2, w, h);
  ctx.restore();
  const iw = w - border * 2;
  const ih = h - border * 2;
  const scale = Math.max(iw / pw, ih / ph);
  ctx.beginPath();
  ctx.rect(-iw / 2, -ih / 2, iw, ih);
  ctx.clip();
  ctx.drawImage(picture, (-pw * scale) / 2, (-ph * scale) / 2, pw * scale, ph * scale);
  ctx.restore();
}

// ---- The badge as little round badges (22 Dec 2026, the user's wish): one for each country it
// counts, its outline inside, the last (the one that earned it) in gold. A sample ten
const BADGE_COUNTRIES = ['FR', 'IT', 'ES', 'PT', 'GR', 'DE', 'US', 'JP', 'TH', 'MA'];
// The United States' outline runs from Alaska to Maine: its badge shows the lower 48 (latitude and
// longitude of two corners), the rest cut off by the badge
const BADGE_MAINLAND = { US: [[49.4, -125], [24.5, -66.9]] };
function badgeBounds(code) {
  const corners = BADGE_MAINLAND[code];
  if (!corners) return placeBox(code);
  const [[north, west], [south, east]] = corners;
  const points = [projectToMap(north, west), projectToMap(north, east), projectToMap(south, west), projectToMap(south, east)];
  return [Math.min(...points.map((p) => p.x)), Math.min(...points.map((p) => p.y)), Math.max(...points.map((p) => p.x)), Math.max(...points.map((p) => p.y))];
}

function countryBadge(ctx, { cx, cy, r, code, earned }) {
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.4)';
  ctx.shadowBlur = 16;
  ctx.shadowOffsetY = 6;
  const face = ctx.createLinearGradient(cx - r, cy - r, cx + r, cy + r);
  face.addColorStop(0, earned ? '#f3d98f' : '#215690');
  face.addColorStop(1, earned ? '#c9a35c' : '#0b2848');
  ctx.fillStyle = face;
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
  const rim = Math.max(3, r * 0.07);
  ctx.strokeStyle = earned ? '#fdf3dc' : '#e6c36f';
  ctx.lineWidth = rim;
  ctx.beginPath();
  ctx.arc(cx, cy, r - rim / 2, 0, Math.PI * 2);
  ctx.stroke();
  ctx.save();
  ctx.setLineDash([4, 5]);
  ctx.strokeStyle = earned ? 'rgba(10,44,80,0.55)' : 'rgba(230,195,111,0.65)';
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.arc(cx, cy, r * 0.82, 0, Math.PI * 2);
  ctx.stroke();
  ctx.restore();
  // The outline in a square inside the dashed ring
  const side = r * 1.08;
  const square = { x: cx - side / 2, y: cy - side / 2, w: side, h: side };
  const bounds = badgeBounds(code);
  placeShape(ctx, code, square, square, earned ? { fill: '#0a2c50', edge: '#fdf3dc', bounds } : { fill: '#f5ecd6', edge: '#e6c36f', bounds });
}

// The badges in rows (five, four in a story) with each country's name under it, centred in `box`
function countryBadges(ctx, box, t, story) {
  const codes = BADGE_COUNTRIES;
  const cols = story ? 4 : 5;
  const rows = Math.ceil(codes.length / cols);
  const nameRoom = story ? 52 : 44;
  const gap = story ? 30 : 22;
  const cellW = box.width / cols;
  const r = Math.min(cellW * 0.42, (box.height - rows * nameRoom - gap * (rows - 1)) / (2 * rows));
  const rowH = r * 2 + nameRoom;
  const firstY = box.y + (box.height - (rowH * rows + gap * (rows - 1))) / 2;
  codes.forEach((code, i) => {
    const row = Math.floor(i / cols);
    const inRow = row === rows - 1 ? codes.length - row * cols : cols;
    const cx = box.x + (box.width - inRow * cellW) / 2 + (i % cols) * cellW + cellW / 2;
    const cy = firstY + row * (rowH + gap) + r;
    const earned = i === codes.length - 1;
    countryBadge(ctx, { cx, cy, r, code, earned });
    ctx.textAlign = 'center';
    ctx.fillStyle = earned ? t.sub : t.ink;
    fittedText(ctx, COUNTRY_BY_CODE[code]?.name ?? code, { x: cx, y: cy + r + (story ? 38 : 32), width: cellW - 10, max: story ? 24 : 21, min: 14, family: 'Gelasio', weight: '700' });
  });
}

// ---- Landmarks beside the challenge's medal (22 Dec 2026, the user's wish): the map's little 3D
// models, two each side, the taller one higher and further out, the other lower and in front
const CHALLENGE_LANDMARKS = ['eiffel-tower', 'colosseum', 'big-ben', 'sagrada-familia'];

async function loadLandmarkPictures(ids) {
  const { LANDMARK_MODELS } = await import('@/utils/map/landmarkModels');
  return Promise.all(
    ids.map(async (id) => {
      const model = LANDMARK_MODELS.find((entry) => entry.id === id);
      if (!model) return null;
      const image = new Image();
      image.src = model.images[320];
      await image.decode();
      return image;
    }),
  );
}

// The medal's box: no more than half the width, so the landmarks keep their room in a tall story
function medalBesideLandmarks(box) {
  return { ...box, x: box.x + box.width / 4, width: box.width / 2 };
}

function landmarksBeside(ctx, box, pictures) {
  if (!pictures?.length) return;
  const aspect = medalAspect({ ribbon: true });
  const medalBox = medalBesideLandmarks(box);
  const medalW = Math.min(medalBox.height, medalBox.width / aspect) * aspect;
  const sideW = (box.width - medalW) / 2 + 20;
  const place = (picture, { right, upper }) => {
    if (!picture) return;
    const pa = picture.naturalWidth / picture.naturalHeight;
    const width = Math.min(sideW * (upper ? 0.92 : 1), box.height * 0.6 * pa);
    const height = width / pa;
    const inset = upper ? 0 : sideW - width;
    const x = right ? box.x + box.width - inset - width : box.x + inset;
    const y = upper ? box.y + box.height * 0.04 : box.y + box.height - height;
    ctx.drawImage(picture, x, y, width, height);
  };
  const [leftUpper, leftLower, rightUpper, rightLower] = pictures;
  place(leftUpper, { right: false, upper: true });
  place(rightUpper, { right: true, upper: true });
  place(leftLower, { right: false, upper: false });
  place(rightLower, { right: true, upper: false });
}

function extraPicture(ctx, kind, box, card, extras, { t, story }) {
  if (kind === 'badge') countryBadges(ctx, box, t, story);
  else if (kind === 'challenge') {
    landmarksBeside(ctx, box, extras.landmarks);
    drawMedalIn(ctx, medalBesideLandmarks(box), extras.medalPicture);
  } else if (kind === 'vs') drawMedalIn(ctx, box, extras.medalPicture);
  else if (extras.photo) photoPrint(ctx, box, extras.photo);
  else closeUpMap(ctx, box, card, extras.fit);
}

// The lines under the picture: "Awarded to" and a name, a sentence, a place, or a photo's credit
const CAPTION_HEIGHT = { awarded: 96, note: 46, place: 46, credit: 34 };
function drawCaptions(ctx, { captions, top, x, width, t }) {
  let y = top;
  for (const caption of captions) {
    if (caption.style === 'awarded') nameLine(ctx, t, { x, y: y + 82, width, name: caption.text });
    else if (caption.style === 'credit') {
      ctx.fillStyle = t.muted;
      fittedText(ctx, caption.text, { x, y: y + 26, width, max: 20, min: 14, family: 'Gelasio', weight: '400' });
    } else {
      ctx.fillStyle = caption.style === 'place' ? t.sub : t.ink;
      fittedText(ctx, caption.text, { x, y: y + 34, width, max: 30, min: 20, family: 'Gelasio', weight: 'italic 400' });
    }
    y += CAPTION_HEIGHT[caption.style];
  }
}

function extraTicketCard(ctx, layout, kind, card, extras, look) {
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
  const torn = look === 'stub';
  let stubTop = null;
  let contentBottom;
  if (torn) {
    // Two pieces torn apart, as the medal and map cards' torn stub
    const gap = 26;
    const mainH = perf - top - gap / 2 + 12;
    drawTicket(ctx, { x, y: top, w: tw, h: mainH, from: L.from, to: L.to, py: top + mainH - 70, pr: 26 });
    stubTop = top + mainH + gap;
    drawTicket(ctx, { x, y: stubTop, w: tw, h: bottom - stubTop, from: '#fffaf0', to: '#f1e1c3', py: stubTop + (bottom - stubTop) / 2, pr: 22, dash: 'rgba(138,106,44,0.6)' });
    contentBottom = top + mainH - 70 - 34;
  } else {
    drawTicket(ctx, { x, y: top, w: tw, h: bottom - top, from: L.from, to: L.to, py: perf, pr: 28 });
    perforation(ctx, x + 40, x + tw - 40, perf, L.perf);
    contentBottom = perf - 30;
  }
  const stripInk = look === 'cream' ? '#0a2c50' : '#e6c36f';
  barcode(ctx, x + 60, top + 44, 250, 38, 5, stripInk);
  ctx.fillStyle = stripInk;
  ctx.textAlign = 'right';
  ctx.font = '700 26px Gelasio';
  ctx.fillText(card.corner, x + tw - 60, top + 72);
  ctx.textAlign = 'center';
  const headBottom = heading(ctx, layout, t, { kicker: card.kicker, title: card.title, y: top + 130, titleDy: 72 });

  const captions = card.captions ?? [];
  const captionsHeight = captions.reduce((sum, caption) => sum + CAPTION_HEIGHT[caption.style], 0) + (captions.length ? 14 : 0);
  // Room under the title, so a medal's ribbon or a turned print's corner stays clear of it
  const pictureTop = headBottom + (story ? 76 : 52);
  const box = { x: x + 50, y: pictureTop, width: tw - 100, height: contentBottom - captionsHeight - pictureTop };
  extraPicture(ctx, kind, box, card, extras, { t, story });
  drawCaptions(ctx, { captions, top: box.y + box.height + 14, x: w / 2, width: tw - 140, t });

  if (torn) stats(ctx, layout, { ...t, ink: '#0a2c50', muted: '#4b5b6c', rule: '#c9a35c' }, { top: stubTop + (bottom - stubTop) / 2 - 100, items: card.stats, figure: 90 });
  else stats(ctx, layout, t, { top: statsTop, items: card.stats, figure: 100 });
  siteLine(ctx, { w, bottom, story, ink: L.siteInk });
}

const DRAW = {
  extraNavy: (ctx, layout, kind, card, extras) => extraTicketCard(ctx, layout, kind, card, extras, 'navy'),
  extraCream: (ctx, layout, kind, card, extras) => extraTicketCard(ctx, layout, kind, card, extras, 'cream'),
  extraStub: (ctx, layout, kind, card, extras) => extraTicketCard(ctx, layout, kind, card, extras, 'stub'),
  extraNavyCircles: (ctx, layout, kind, card, extras) => extraTicketCard(ctx, layout, kind, card, extras, 'navy'),
  extraCreamCircles: (ctx, layout, kind, card, extras) => extraTicketCard(ctx, layout, kind, card, extras, 'cream'),
  extraStubCircles: (ctx, layout, kind, card, extras) => extraTicketCard(ctx, layout, kind, card, extras, 'stub'),
  ticketNavyOpen: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'navy', { openMap: true }),
  ticketCreamOpen: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'cream', { openMap: true }),
  ticketStubOpen: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'stub', { openMap: true }),
  ticketWindowOpen: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'window', { openMap: true }),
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

// The year cover's layouts, each in the four looks
const YEAR_DRAWERS = {
  yearStack: (ctx, layout, card, look) => yearStackCard(ctx, layout, card, look),
  yearShapes: (ctx, layout, card, look) => yearShapesCard(ctx, layout, card, { look }),
  yearMonths: (ctx, layout, card, look) => yearMonthsCard(ctx, layout, card, look),
  yearShapesMonths: (ctx, layout, card, look) => yearShapesCard(ctx, layout, card, { months: true, look }),
};
for (const yearLayout of YEAR_LAYOUTS) {
  for (const { suffix, look } of YEAR_LOOKS) DRAW[`${yearLayout.id}${suffix}`] = (ctx, layout, kind, card) => YEAR_DRAWERS[yearLayout.id](ctx, layout, card, look);
}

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

/** One design of one kind of card as a PNG blob. kind: 'medal' | 'map' | 'year' | 'trip' | 'yearTrips', or an EXTRA_KINDS id; format: 'post' | 'story'. */
export async function drawDesignCard({ design, kind, format = 'post' }) {
  const extra = EXTRA_KINDS.some((entry) => entry.id === kind);
  const card = extra ? extraSample().ticket[kind] : SAMPLE_CARDS[kind];
  const layout = cardLayout(format);
  const [, medalPicture, photo, landmarks] = await Promise.all([
    loadFonts().then(() => document.fonts?.load?.('700 80px Gelasio')),
    card.medal ? loadMedalPicture(card.medal) : null,
    extra && card.photo ? loadCardPhoto(card.photo) : null,
    kind === 'challenge' ? loadLandmarkPictures(CHALLENGE_LANDMARKS) : null,
  ]);
  const { canvas, ctx } = cardCanvas(layout);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  const fit = design.startsWith('tripRoute') || (extra && card.highlight?.length) ? await cardMap(new Set(card.highlight), 'fit') : null;
  DRAW[design](ctx, layout, kind, card, { medalPicture, shown: WORLD_VIEW, fit, photo, landmarks });
  return canvasPng(canvas);
}

// Kept so a picked design can reuse these without another import
export { cardMap, cardMapBox, namesOf, paintWatercolour };
