// Dev server only (22 Dec 2026, the user's wish: the medal, share and social images "are terrible",
// so try new ones): four new looks for the share cards, each drawn for the medal card, the map card
// and the year's cover, as a post or a story. Drawn with the share card's own parts (the map, the
// medal, the fonts) so a look the user picks can be moved into drawShareCard. No tests: the design lab's rule.
import { cardLayout, cardCanvas, cardMap, drawMap, fittedText, loadFonts, canvasPng, paintWatercolour, CARD_MAP_LOOK, cardMapBox, roundedRectPath, namesOf } from '@/utils/shareCard/drawShareCard';
import { loadMedalPicture, medalAspect } from '@/utils/achievements/medalArt';
import { WORLD_VIEW } from '@/utils/shareCard/cardMapView';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';

export const SAMPLE_CARDS = Object.freeze({
  medal: { kicker: 'Silver medal', title: 'Malta', medal: 'silver', stats: [{ value: 2, label: 'Landmarks stamped' }, { value: 3, label: 'Landmarks in Malta' }] },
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
  { id: 'night', name: 'Night atlas', note: 'Deep navy sky, gold foil, rays behind the picture.' },
  { id: 'airmail', name: 'Airmail', note: 'Cream envelope with the red and navy border, a postmark and a stamp-edged picture.' },
  { id: 'poster', name: 'Travel poster', note: 'Burgundy with a cream arched window and big gold figures.' },
  { id: 'stamp', name: 'Passport stamp', note: 'Cream page, the picture inside a round rubber stamp in burgundy ink.' },
  { id: 'watercolour', name: 'Watercolour', note: 'The card’s watercolour sea washed over the whole picture, a cream paper laid on it.' },
  { id: 'boarding', name: 'Boarding pass', note: 'A ticket with notched sides, a perforation and a barcode stub for the numbers.' },
  { id: 'deco', name: 'Art deco', note: 'Near-black navy, gold fan and stepped corners, the picture in a gold-ringed window.' },
  { id: 'parchment', name: 'Old parchment', note: 'Sepia chart paper with a faint compass rose and brown ink.' },
  { id: 'minimal', name: 'Minimal', note: 'Plain off-white, thin navy rules, big figures; the map on flat navy sea.' },
  { id: 'polaroid', name: 'Polaroid', note: 'A tilted white-framed print on soft teal, the caption written under it.' },
  { id: 'ticketNavy', name: 'Site ticket: navy', note: 'The site’s navy ticket: side punches, dashed gold line inside a fine gold edge, barcode, a stub for the numbers.', group: 'ticket' },
  { id: 'ticketCream', name: 'Site ticket: cream', note: 'The same ticket in cream with navy words, laid on navy leather.', group: 'ticket' },
  { id: 'ticketStub', name: 'Site ticket: torn stub', note: 'A navy ticket and its cream stub torn apart, the numbers on the stub.', group: 'ticket' },
  { id: 'ticketWindow', name: 'Site ticket: admit one', note: 'Navy ticket with an ADMIT ONE band, the picture in a cream window with a dashed edge.', group: 'ticket' },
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
  night: { ink: '#fdf3dc', sub: '#d9b96e', accent: '#e6c36f', muted: '#a9b8cc', rule: '#e6c36f', land: '#f5ecd6', landEdge: '#6c819b', sea: ['#16406e', '#0b2a4d'] },
  airmail: { ink: '#0a2c50', sub: '#9c2a1c', accent: '#9c2a1c', muted: '#4b5b6c', rule: '#c9a35c', land: '#fdf9f1', landEdge: '#6f8399' },
  poster: { ink: '#fbf3e3', sub: '#e6c36f', accent: '#e6c36f', muted: '#e9cfc4', rule: '#e6c36f', land: '#fdf9f1', landEdge: '#6f8399' },
  stamp: { ink: '#0a2c50', sub: '#8d2418', accent: '#8d2418', muted: '#4b5b6c', rule: '#8d2418', land: '#fdf9f1', landEdge: '#6f8399' },
  watercolour: { ink: '#0a2c50', sub: '#8a6a2c', accent: '#8a6a2c', muted: '#4b5b6c', rule: '#c9a35c', land: '#fdf9f1', landEdge: '#6f8399' },
  boarding: { ink: '#0a2c50', sub: '#8a6a2c', accent: '#8a6a2c', muted: '#4b5b6c', rule: '#c9a35c', land: '#fdf9f1', landEdge: '#6f8399' },
  deco: { ink: '#f6ecd0', sub: '#d8b45f', accent: '#d8b45f', muted: '#a9b8cc', rule: '#d8b45f', land: '#f5ecd6', landEdge: '#6c819b' },
  parchment: { ink: '#4a2c14', sub: '#7a3b1c', accent: '#7a3b1c', muted: '#6b4d2e', rule: '#8a6a3c', land: '#f4e8c8', landEdge: '#7a5a30' },
  minimal: { ink: '#0a2c50', sub: '#0a2c50', accent: '#0a2c50', muted: '#5b6b7c', rule: '#0a2c50', land: '#f7f1e3', landEdge: '#8798ab' },
  polaroid: { ink: '#0a2c50', sub: '#2f6a6a', accent: '#2f6a6a', muted: '#2f4a5a', rule: '#2f6a6a', land: '#fdf9f1', landEdge: '#6f8399' },
};

function paper(ctx, w, h, colours) {
  const g = ctx.createLinearGradient(0, 0, 0, h);
  g.addColorStop(0, colours[0]);
  g.addColorStop(1, colours[1]);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, w, h);
}

function cream(ctx, w, h) {
  ctx.fillStyle = '#fbf3e3';
  ctx.fillRect(0, 0, w, h);
  ctx.save();
  ctx.translate(w / 2, h / 2);
  ctx.scale(1, h / w);
  const shade = ctx.createRadialGradient(0, 0, w * 0.3, 0, 0, w * 0.8);
  shade.addColorStop(0, 'rgba(241,225,195,0)');
  shade.addColorStop(1, 'rgba(241,225,195,1)');
  ctx.fillStyle = shade;
  ctx.fillRect(-w, -w, w * 2, w * 2);
  ctx.restore();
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

function heading(ctx, layout, t, { kicker, title, tagline, big = false, y = null }) {
  const mid = layout.width / 2;
  const ky = y ?? layout.kickerY;
  ctx.fillStyle = t.sub;
  spaced(ctx, kicker, 7, (text) => fittedText(ctx, text, { x: mid, y: ky, width: layout.width - 220, max: 28, min: 18, family: 'Gelasio', weight: '700' }));
  ctx.fillStyle = t.ink;
  fittedText(ctx, title, { x: mid, y: ky + (big ? 190 : 92), width: layout.width - 180, max: big ? 230 : 84, min: 40, family: 'Gelasio', weight: '700' });
  let bottom = ky + (big ? 190 : 92);
  if (tagline) {
    ctx.fillStyle = t.sub;
    ctx.font = 'italic 400 40px Gelasio';
    ctx.fillText(tagline, mid, bottom + 70);
    bottom += 70;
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

function site(ctx, layout, t) {
  ctx.fillStyle = t.sub;
  spaced(ctx, DISPLAY_BUSINESS_URL, 3, (text) => fittedText(ctx, text, { x: layout.width / 2, y: layout.siteLineY, width: layout.width - 200, max: 32, min: 22, family: 'Gelasio', weight: '700' }));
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
  navy: { bg: ['#fbf3e3', '#f1e1c3'], from: '#17436f', to: '#081f3a', ink: '#fdf3dc', sub: '#e6c36f', muted: '#b9c6d8', rule: '#c9a35c', land: '#f5ecd6', landEdge: '#6c819b', perf: '#c9a35c', accent: '#e6c36f' },
  cream: { bg: ['#16406e', '#0a2c50'], from: '#fffaf0', to: '#f1e1c3', ink: '#0a2c50', sub: '#8a6a2c', muted: '#4b5b6c', rule: '#c9a35c', land: '#fdf9f1', landEdge: '#6f8399', perf: '#b8a37a', accent: '#8a6a2c' },
  stub: { bg: ['#efe2c6', '#e2d0a8'], from: '#17436f', to: '#081f3a', ink: '#fdf3dc', sub: '#e6c36f', muted: '#b9c6d8', rule: '#c9a35c', land: '#f5ecd6', landEdge: '#6c819b', perf: '#c9a35c', accent: '#e6c36f' },
  window: { bg: ['#7d1f17', '#4d100c'], from: '#17436f', to: '#081f3a', ink: '#fdf3dc', sub: '#e6c36f', muted: '#b9c6d8', rule: '#c9a35c', land: '#fdf9f1', landEdge: '#6f8399', perf: '#c9a35c', accent: '#e6c36f' },
};

function ticketCard(ctx, layout, kind, card, extras, look) {
  const L = TICKET_LOOKS[look];
  const { width: w, height: h } = layout;
  const story = layout.id === 'story';
  const t = { ink: L.ink, sub: L.sub, muted: L.muted, rule: L.rule, accent: L.accent, land: L.land, landEdge: L.landEdge };
  paper(ctx, w, h, L.bg);
  grain(ctx, w, h, '#000000', 160, 31);
  const x = 56;
  const tw = w - 112;
  const top = story ? 200 : 50;
  const bottom = h - (story ? 200 : 50);
  const statsTop = layout.siteLineY - 64 - 178 + 10;
  const perf = statsTop - 24;
  const ticketNo = `Nº ${kind === 'medal' ? '0017' : kind === 'map' ? '0025' : '2025'}`;
  const stripY = top + 64;
  const stripInk = look === 'cream' ? '#0a2c50' : '#e6c36f';

  if (look === 'stub') {
    // Two pieces torn apart: the main ticket and its stub below
    const gap = 26;
    const mainH = perf - top - gap / 2 + 12;
    drawTicket(ctx, { x, y: top, w: tw, h: mainH, from: L.from, to: L.to, py: top + mainH - 70, pr: 26 });
    const stubTop = top + mainH + gap;
    drawTicket(ctx, { x, y: stubTop, w: tw, h: bottom - stubTop, from: '#fffaf0', to: '#f1e1c3', py: stubTop + (bottom - stubTop) / 2, pr: 22, dash: 'rgba(138,106,44,0.6)' });
    barcode(ctx, x + 60, stripY - 20, 250, 38, 5, L.sub);
    ctx.fillStyle = L.sub;
    ctx.textAlign = 'right';
    ctx.font = '700 26px Gelasio';
    ctx.fillText(ticketNo, x + tw - 60, stripY + 8);
    ctx.textAlign = 'center';
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: top + 130 });
    const slot = pictureSlot(layout, kind);
    const sTop = Math.max(slot.top + 20, top + (kind === 'year' ? 330 : 240));
    const avail = top + mainH - 100 - sTop;
    picture(ctx, kind, { x: x + 50, y: sTop, width: tw - 100, height: Math.min(slot.height, avail) }, card, extras, t, { radius: 18 });
    stats(ctx, layout, { ...t, ink: '#0a2c50', muted: '#4b5b6c', rule: '#c9a35c' }, { top: stubTop + (bottom - stubTop) / 2 - 112, items: card.stats, figure: 84 });
    ctx.fillStyle = '#8a6a2c';
    spaced(ctx, DISPLAY_BUSINESS_URL, 3, (text) => fittedText(ctx, text, { x: w / 2, y: bottom - 22, width: tw - 120, max: 24, min: 18, family: 'Gelasio', weight: '700' }));
    return;
  }

  // One ticket with a stub punched off at the perforation
  drawTicket(ctx, { x, y: top, w: tw, h: bottom - top, from: L.from, to: L.to, py: perf, pr: 28 });
  perforation(ctx, x + 40, x + tw - 40, perf, L.perf);
  barcode(ctx, x + 60, stripY - 20, 250, 38, 5, stripInk);
  ctx.fillStyle = stripInk;
  ctx.textAlign = 'right';
  ctx.font = '700 26px Gelasio';
  ctx.fillText(ticketNo, x + tw - 60, stripY + 8);
  ctx.textAlign = 'center';

  if (look === 'window') {
    ctx.fillStyle = '#e6c36f';
    spaced(ctx, 'Admit one', 10, (text) => fittedText(ctx, text, { x: w / 2, y: stripY + 62, width: tw - 200, max: 34, min: 22, family: 'Gelasio', weight: '700' }));
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: top + 195 });
    const slot = pictureSlot(layout, kind);
    const winTop = Math.max(slot.top + 30, top + (kind === 'year' ? 425 : 315));
    const winH = Math.min(kind === 'medal' ? slot.height : 440, perf - 50 - winTop);
    const win = { x: x + 50, y: winTop, width: tw - 100, height: winH };
    ctx.fillStyle = '#fbf3e3';
    roundedRectPath(ctx, win.x, win.y, win.width, win.height, 18);
    ctx.fill();
    ctx.save();
    ctx.strokeStyle = '#8a6a2c';
    ctx.lineWidth = 2;
    ctx.setLineDash([9, 7]);
    roundedRectPath(ctx, win.x + 10, win.y + 10, win.width - 20, win.height - 20, 10);
    ctx.stroke();
    ctx.restore();
    if (kind === 'medal') drawMedalIn(ctx, { x: win.x, y: win.y + 16, width: win.width, height: win.height - 28 }, extras.medalPicture);
    else drawWorld(ctx, { x: win.x + 24, y: win.y + (win.height - ((win.width - 48) / 1000) * 470) / 2, width: win.width - 48, height: ((win.width - 48) / 1000) * 470 }, card, extras.shown, t, 8);
  } else {
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: top + 130 });
    const slot = pictureSlot(layout, kind);
    const sTop = Math.max(slot.top + 20, top + (kind === 'year' ? 330 : 240));
    const avail = perf - 40 - sTop;
    if (kind === 'medal') {
      const g = ctx.createRadialGradient(w / 2, sTop + avail * 0.6, 10, w / 2, sTop + avail * 0.6, 360);
      g.addColorStop(0, look === 'navy' ? 'rgba(230,195,111,0.28)' : 'rgba(201,163,92,0.25)');
      g.addColorStop(1, 'rgba(230,195,111,0)');
      ctx.fillStyle = g;
      ctx.fillRect(x, sTop - 40, tw, avail + 80);
    }
    picture(ctx, kind, { x: x + 50, y: sTop, width: tw - 100, height: Math.min(slot.height, avail) }, card, extras, t, { radius: 18 });
  }
  stats(ctx, layout, t, { top: statsTop, items: card.stats, figure: 100 });
  ctx.fillStyle = L.sub;
  spaced(ctx, DISPLAY_BUSINESS_URL, 3, (text) => fittedText(ctx, text, { x: w / 2, y: layout.siteLineY, width: tw - 140, max: 28, min: 18, family: 'Gelasio', weight: '700' }));
}

const DRAW = {
  night(ctx, layout, kind, card, extras) {
    const t = THEMES.night;
    const { width: w, height: h } = layout;
    paper(ctx, w, h, t.sea);
    // Stars
    const r = rand(5);
    ctx.fillStyle = '#fdf3dc';
    for (let i = 0; i < 160; i++) {
      ctx.globalAlpha = 0.15 + r() * 0.6;
      ctx.beginPath();
      ctx.arc(r() * w, r() * h, 0.6 + r() * 1.8, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    const pictureH = kind === 'year' ? 470 : kind === 'map' ? 470 : layout.id === 'story' ? 800 : 640;
    const stripTop = layout.contentTop + 20;
    const bottomRoom = layout.siteLineY - 80 - 178;
    const top = layout.id === 'story' ? stripTop + 140 : stripTop + (kind === 'medal' ? 20 : 40);
    const cy = top + pictureH / 2;
    // Rays behind the picture
    ctx.save();
    ctx.translate(w / 2, cy);
    for (let i = 0; i < 36; i++) {
      ctx.rotate((Math.PI * 2) / 36);
      const g = ctx.createLinearGradient(0, 0, 0, -w * 0.8);
      g.addColorStop(0, 'rgba(230,195,111,0.30)');
      g.addColorStop(1, 'rgba(230,195,111,0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(-14, 0);
      ctx.lineTo(14, 0);
      ctx.lineTo(60, -w * 0.8);
      ctx.lineTo(-60, -w * 0.8);
      ctx.fill();
    }
    ctx.restore();
    // Foil frame
    ctx.strokeStyle = t.accent;
    ctx.lineWidth = 3;
    roundedRectPath(ctx, 34, 34, w - 68, h - 68, 44);
    ctx.stroke();
    ctx.lineWidth = 1.5;
    roundedRectPath(ctx, 46, 46, w - 92, h - 92, 34);
    ctx.stroke();
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year' });
    if (kind === 'medal') {
      const glow = ctx.createRadialGradient(w / 2, cy + 60, 20, w / 2, cy + 60, 340);
      glow.addColorStop(0, 'rgba(255,236,170,0.55)');
      glow.addColorStop(1, 'rgba(255,236,170,0)');
      ctx.fillStyle = glow;
      ctx.fillRect(0, cy - 300, w, 700);
    }
    picture(ctx, kind, { x: 70, y: top + (kind === 'year' ? 150 : 0), width: w - 140, height: pictureH }, card, extras, t, { radius: 28 });
    stats(ctx, layout, t, { top: layout.siteLineY - 64 - 178 + (bottomRoom < 0 ? 0 : 0), items: card.stats });
    site(ctx, layout, t);
  },

  airmail(ctx, layout, kind, card, extras) {
    const t = THEMES.airmail;
    const { width: w, height: h } = layout;
    cream(ctx, w, h);
    grain(ctx, w, h, '#b79b64', 300, 3);
    // Airmail border: slanted red and navy stripes round the edge
    ctx.save();
    ctx.beginPath();
    ctx.rect(0, 0, w, h);
    ctx.rect(46, 46, w - 92, h - 92);
    ctx.clip('evenodd');
    const stripe = 46;
    for (let x = -h; x < w + h; x += stripe * 2) {
      ctx.fillStyle = '#b3261e';
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x + stripe, 0);
      ctx.lineTo(x + stripe + h, h);
      ctx.lineTo(x + h, h);
      ctx.fill();
      ctx.fillStyle = '#0a2c50';
      ctx.beginPath();
      ctx.moveTo(x + stripe, 0);
      ctx.lineTo(x + stripe * 2, 0);
      ctx.lineTo(x + stripe * 2 + h, h);
      ctx.lineTo(x + stripe + h, h);
      ctx.fill();
    }
    ctx.restore();
    ctx.fillStyle = '#fbf3e3';
    ctx.fillRect(0, 0, 0, 0);
    ctx.strokeStyle = '#fbf3e3';
    ctx.lineWidth = 6;
    ctx.strokeRect(46, 46, w - 92, h - 92);
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: layout.kickerY + 14 });
    const pictureH = kind === 'medal' ? (layout.id === 'story' ? 720 : 560) : 470;
    const top = layout.contentTop + (layout.id === 'story' ? 150 : 40) + (kind === 'year' ? 170 : 0);
    // The stamp: a white perforated card holding the picture
    const sx = 130;
    const sw = w - 260;
    const sh = pictureH + 70;
    ctx.save();
    ctx.shadowColor = 'rgba(10,44,80,0.3)';
    ctx.shadowBlur = 22;
    ctx.shadowOffsetY = 8;
    ctx.fillStyle = '#fffdf7';
    ctx.fillRect(sx, top, sw, sh);
    ctx.restore();
    ctx.globalCompositeOperation = 'destination-out';
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = '#fbf3e3';
    const hole = 11;
    for (let x = sx + 4; x < sx + sw; x += 30) {
      ctx.beginPath();
      ctx.arc(x, top, hole / 1.2, 0, Math.PI * 2);
      ctx.arc(x, top + sh, hole / 1.2, 0, Math.PI * 2);
      ctx.fill();
    }
    for (let y = top + 4; y < top + sh; y += 30) {
      ctx.beginPath();
      ctx.arc(sx, y, hole / 1.2, 0, Math.PI * 2);
      ctx.arc(sx + sw, y, hole / 1.2, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.strokeStyle = '#c9a35c';
    ctx.lineWidth = 2;
    ctx.strokeRect(sx + 24, top + 24, sw - 48, sh - 48);
    picture(ctx, kind, { x: sx + 40, y: top + 35, width: sw - 80, height: pictureH }, card, extras, t, { radius: 4 });
    // Postmark
    const pm = { x: sx + sw - 30, y: top + 6 };
    ctx.save();
    ctx.translate(pm.x, pm.y);
    ctx.rotate(-0.22);
    ctx.globalAlpha = 0.72;
    ctx.strokeStyle = '#7d2418';
    ctx.fillStyle = '#7d2418';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.arc(0, 0, 78, 0, Math.PI * 2);
    ctx.stroke();
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(0, 0, 66, 0, Math.PI * 2);
    ctx.stroke();
    ctx.font = '700 17px Gelasio';
    ctx.fillText('MY PLANET VIEW', 0, -14);
    ctx.fillText('22 DEC 2026', 0, 20);
    ctx.lineWidth = 3;
    for (let i = 0; i < 4; i++) {
      ctx.beginPath();
      ctx.moveTo(-250, -30 + i * 18);
      ctx.bezierCurveTo(-200, -50 + i * 18, -160, -10 + i * 18, -90, -30 + i * 18);
      ctx.stroke();
    }
    ctx.restore();
    stats(ctx, layout, t, { top: layout.siteLineY - 64 - 178 + 10, items: card.stats });
    ctx.fillStyle = t.sub;
    site(ctx, layout, t);
  },

  poster(ctx, layout, kind, card, extras) {
    const t = THEMES.poster;
    const { width: w, height: h } = layout;
    paper(ctx, w, h, ['#7d1f17', '#4d100c']);
    grain(ctx, w, h, '#fbe9c8', 360, 8);
    ctx.strokeStyle = t.accent;
    ctx.lineWidth = 3;
    roundedRectPath(ctx, 34, 34, w - 68, h - 68, 8);
    ctx.stroke();
    ctx.lineWidth = 1.5;
    roundedRectPath(ctx, 52, 52, w - 104, h - 104, 4);
    ctx.stroke();
    // The arched window
    const story = layout.id === 'story';
    const arch = { x: 150, y: layout.contentTop + (story ? 150 : 40) + (kind === 'year' ? 150 : 0), width: w - 300, height: kind === 'medal' ? (story ? 800 : 640) : 470 };
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year' });
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(arch.x, arch.y + arch.height);
    ctx.lineTo(arch.x, arch.y + arch.width / 2);
    ctx.arc(arch.x + arch.width / 2, arch.y + arch.width / 2, arch.width / 2, Math.PI, 0);
    ctx.lineTo(arch.x + arch.width, arch.y + arch.height);
    ctx.closePath();
    const window = ctx.createLinearGradient(0, arch.y, 0, arch.y + arch.height);
    window.addColorStop(0, '#fff6dc');
    window.addColorStop(1, '#f0dcae');
    ctx.fillStyle = window;
    ctx.fill();
    ctx.lineWidth = 8;
    ctx.strokeStyle = t.accent;
    ctx.stroke();
    ctx.clip();
    if (kind === 'medal') {
      drawMedalIn(ctx, { x: arch.x, y: arch.y + 70, width: arch.width, height: arch.height - 90 }, extras.medalPicture);
    } else {
      const mapBox = { x: arch.x + 12, y: arch.y + arch.height - 440, width: arch.width - 24, height: 420 };
      mapBox.height = Math.min(mapBox.height, ((mapBox.width / 1000) * 470));
      mapBox.y = arch.y + arch.height - mapBox.height - 10;
      drawWorld(ctx, mapBox, card, extras.shown, t, 0);
    }
    ctx.restore();
    ctx.fillStyle = t.ink;
    stats(ctx, layout, { ...t, ink: '#e6c36f' }, { top: layout.siteLineY - 64 - 178 + 10, items: card.stats });
    site(ctx, layout, t);
  },

  stamp(ctx, layout, kind, card, extras) {
    const t = THEMES.stamp;
    const { width: w, height: h } = layout;
    cream(ctx, w, h);
    // Faint guilloche lines like a passport page
    ctx.strokeStyle = 'rgba(138,106,44,0.10)';
    ctx.lineWidth = 1.4;
    for (let k = 0; k < 14; k++) {
      ctx.beginPath();
      for (let x = 0; x <= w; x += 8) {
        const y = h / 2 + Math.sin(x / 70 + k * 0.45) * (60 + k * 24) * Math.sin(k + 1);
        if (x) ctx.lineTo(x, y);
        else ctx.moveTo(x, y);
      }
      ctx.stroke();
    }
    ctx.strokeStyle = '#c9a35c';
    ctx.lineWidth = 3;
    roundedRectPath(ctx, 34, 34, w - 68, h - 68, 44);
    ctx.stroke();
    ctx.lineWidth = 1.5;
    roundedRectPath(ctx, 46, 46, w - 92, h - 92, 34);
    ctx.stroke();
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year' });
    const story = layout.id === 'story';
    const size = kind === 'medal' ? (story ? 800 : 640) : kind === 'year' ? 470 : 600;
    const cy = layout.contentTop + (kind === 'year' ? 230 : 40) + (story ? 170 : 0) + size / 2;
    const cx = w / 2;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(-0.06);
    ctx.fillStyle = 'rgba(255,255,255,0.35)';
    ctx.beginPath();
    ctx.arc(0, 0, size / 2 - 6, 0, Math.PI * 2);
    ctx.fill();
    ctx.save();
    ctx.beginPath();
    ctx.arc(0, 0, size / 2 - 40, 0, Math.PI * 2);
    ctx.clip();
    ctx.rotate(0.06);
    ctx.translate(-cx, -cy);
    if (kind === 'medal') {
      drawMedalIn(ctx, { x: cx - size / 2, y: cy - size / 2 + 20, width: size, height: size - 30 }, extras.medalPicture);
    } else {
      const mapBox = { x: cx - size / 2 - 60, y: cy - 150, width: size + 120, height: 300 };
      mapBox.height = (mapBox.width / 1000) * 470;
      mapBox.y = cy - mapBox.height / 2;
      drawWorld(ctx, mapBox, card, extras.shown, t, 0);
    }
    ctx.restore();
    // The ink ring, with lettering round it
    ctx.globalAlpha = 0.85;
    ctx.strokeStyle = t.accent;
    ctx.fillStyle = t.accent;
    ctx.lineWidth = 9;
    ctx.beginPath();
    ctx.arc(0, 0, size / 2 - 6, 0, Math.PI * 2);
    ctx.stroke();
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(0, 0, size / 2 - 40, 0, Math.PI * 2);
    ctx.stroke();
    const ring = `${DISPLAY_BUSINESS_URL.toUpperCase()}  ·  ${kind === 'medal' ? 'COLLECTION COMPLETE' : kind === 'year' ? 'YEAR IN TRAVEL' : 'MY TRAVEL MAP'}  ·  `;
    ctx.font = '700 24px Gelasio';
    const radius = size / 2 - 23;
    const repeated = ring;
    const step = (Math.PI * 2) / repeated.length;
    for (let i = 0; i < repeated.length; i++) {
      ctx.save();
      ctx.rotate(i * step - Math.PI / 2);
      ctx.translate(0, -radius);
      ctx.fillText(repeated[i], 0, 8);
      ctx.restore();
    }
    ctx.restore();
    ctx.globalAlpha = 1;
    stats(ctx, layout, t, { top: layout.siteLineY - 64 - 178 + 10, items: card.stats });
    site(ctx, layout, t);
  },

  watercolour(ctx, layout, kind, card, extras) {
    const t = THEMES.watercolour;
    const { width: w, height: h } = layout;
    paintWatercolour(ctx, { x: 0, y: 0, width: w, height: h }, { seed: 41 });
    ctx.save();
    ctx.shadowColor = 'rgba(10,44,80,0.35)';
    ctx.shadowBlur = 40;
    ctx.shadowOffsetY = 14;
    ctx.fillStyle = '#fbf3e3';
    roundedRectPath(ctx, 70, 70, w - 140, h - 140, 36);
    ctx.fill();
    ctx.restore();
    ctx.strokeStyle = '#c9a35c';
    ctx.lineWidth = 2;
    roundedRectPath(ctx, 90, 90, w - 180, h - 180, 26);
    ctx.stroke();
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: layout.kickerY + 10 });
    const slot = pictureSlot(layout, kind);
    picture(ctx, kind, { x: 120, y: slot.top, width: w - 240, height: slot.height }, card, extras, t, { radius: 22 });
    stats(ctx, layout, t, { top: layout.siteLineY - 64 - 178 + 10, items: card.stats });
    site(ctx, layout, t);
  },

  boarding(ctx, layout, kind, card, extras) {
    const t = THEMES.boarding;
    const { width: w, height: h } = layout;
    paper(ctx, w, h, ['#16406e', '#0a2c50']);
    grain(ctx, w, h, '#ffffff', 200, 12);
    const x = 60;
    const y = 90;
    const tw = w - 120;
    const th = h - 180;
    const perf = layout.siteLineY - 64 - 178 - 20;
    ctx.save();
    ctx.shadowColor = 'rgba(0,0,0,0.4)';
    ctx.shadowBlur = 30;
    ctx.shadowOffsetY = 12;
    ctx.fillStyle = '#fbf3e3';
    roundedRectPath(ctx, x, y, tw, th, 28);
    ctx.fill();
    ctx.restore();
    // Notches
    ctx.fillStyle = '#12365f';
    for (const nx of [x, x + tw]) {
      ctx.beginPath();
      ctx.arc(nx, perf, 30, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.strokeStyle = '#b8a37a';
    ctx.lineWidth = 3;
    ctx.setLineDash([14, 12]);
    ctx.beginPath();
    ctx.moveTo(x + 40, perf);
    ctx.lineTo(x + tw - 40, perf);
    ctx.stroke();
    ctx.setLineDash([]);
    // Navy band
    ctx.save();
    roundedRectPath(ctx, x, y, tw, 84, 28);
    ctx.clip();
    ctx.fillStyle = '#0a2c50';
    ctx.fillRect(x, y, tw, 84);
    ctx.restore();
    ctx.fillStyle = '#e6c36f';
    spaced(ctx, 'Boarding pass', 8, (text) => fittedText(ctx, text, { x: w / 2, y: y + 54, width: tw - 120, max: 30, min: 20, family: 'Gelasio', weight: '700' }));
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: y + 160 });
    const slot = pictureSlot(layout, kind);
    const top = slot.top + 40;
    const hh = Math.min(slot.height, perf - top - 30);
    picture(ctx, kind, { x: x + 50, y: top, width: tw - 100, height: hh }, card, extras, t, { radius: 18 });
    stats(ctx, layout, t, { top: perf + 20, items: card.stats, figure: 96 });
    // Barcode
    const r = rand(77);
    ctx.fillStyle = '#0a2c50';
    let bx = x + 120;
    while (bx < x + tw - 120) {
      const bw = 2 + Math.floor(r() * 5);
      ctx.fillRect(bx, layout.siteLineY - 56, bw, 34);
      bx += bw + 2 + Math.floor(r() * 4);
    }
    site(ctx, layout, t);
  },

  deco(ctx, layout, kind, card, extras) {
    const t = THEMES.deco;
    const { width: w, height: h } = layout;
    paper(ctx, w, h, ['#10243a', '#060f1a']);
    // Gold fan rising from the foot
    ctx.save();
    ctx.translate(w / 2, h + 40);
    ctx.strokeStyle = 'rgba(216,180,95,0.22)';
    ctx.lineWidth = 2;
    for (let i = 0; i < 28; i++) {
      const a = Math.PI + (i / 27) * Math.PI;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.lineTo(Math.cos(a) * h * 1.1, Math.sin(a) * h * 1.1);
      ctx.stroke();
    }
    for (let k = 1; k <= 6; k++) {
      ctx.beginPath();
      ctx.arc(0, 0, k * 150, Math.PI, 0);
      ctx.stroke();
    }
    ctx.restore();
    // Stepped corner frame
    ctx.strokeStyle = t.accent;
    ctx.lineWidth = 4;
    const m = 44;
    const c = 60;
    ctx.beginPath();
    ctx.moveTo(m + c, m); ctx.lineTo(w - m - c, m); ctx.lineTo(w - m - c, m + 14); ctx.lineTo(w - m, m + 14 + 0); ctx.lineTo(w - m, m + c);
    ctx.moveTo(w - m, h - m - c); ctx.lineTo(w - m, h - m - 14); ctx.lineTo(w - m - c, h - m - 14); ctx.lineTo(w - m - c, h - m); ctx.lineTo(m + c, h - m);
    ctx.moveTo(m + c, h - m); ctx.lineTo(m + c, h - m - 14); ctx.lineTo(m, h - m - 14); ctx.lineTo(m, h - m - c);
    ctx.moveTo(m, m + c); ctx.lineTo(m, m + 14); ctx.lineTo(m + c, m + 14); ctx.lineTo(m + c, m);
    ctx.stroke();
    ctx.lineWidth = 1.5;
    ctx.strokeRect(m + 22, m + 22, w - 2 * m - 44, h - 2 * m - 44);
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year' });
    const slot = pictureSlot(layout, kind);
    const win = { x: 110, y: slot.top, width: w - 220, height: slot.height };
    ctx.fillStyle = '#0a1a2c';
    ctx.strokeStyle = t.accent;
    ctx.lineWidth = 6;
    roundedRectPath(ctx, win.x, win.y, win.width, win.height, kind === 'medal' ? win.width / 2 : 18);
    ctx.fill();
    ctx.stroke();
    ctx.lineWidth = 2;
    roundedRectPath(ctx, win.x + 14, win.y + 14, win.width - 28, win.height - 28, kind === 'medal' ? win.width / 2 - 14 : 8);
    ctx.stroke();
    ctx.save();
    roundedRectPath(ctx, win.x + 14, win.y + 14, win.width - 28, win.height - 28, kind === 'medal' ? win.width / 2 - 14 : 8);
    ctx.clip();
    if (kind === 'medal') {
      const g = ctx.createRadialGradient(w / 2, win.y + win.height * 0.6, 10, w / 2, win.y + win.height * 0.6, 360);
      g.addColorStop(0, 'rgba(216,180,95,0.35)');
      g.addColorStop(1, 'rgba(216,180,95,0)');
      ctx.fillStyle = g;
      ctx.fillRect(win.x, win.y, win.width, win.height);
      drawMedalIn(ctx, { x: win.x, y: win.y + 40, width: win.width, height: win.height - 60 }, extras.medalPicture);
    } else {
      const box = { x: win.x + 14, y: win.y + 14, width: win.width - 28, height: win.height - 28 };
      drawWorld(ctx, box, card, extras.shown, t, 0);
    }
    ctx.restore();
    stats(ctx, layout, t, { top: layout.siteLineY - 64 - 178 + 10, items: card.stats });
    site(ctx, layout, t);
  },

  parchment(ctx, layout, kind, card, extras) {
    const t = THEMES.parchment;
    const { width: w, height: h } = layout;
    ctx.fillStyle = '#ead7a8';
    ctx.fillRect(0, 0, w, h);
    const v = ctx.createRadialGradient(w / 2, h / 2, w * 0.25, w / 2, h / 2, h * 0.75);
    v.addColorStop(0, 'rgba(120,80,30,0)');
    v.addColorStop(1, 'rgba(120,80,30,0.45)');
    ctx.fillStyle = v;
    ctx.fillRect(0, 0, w, h);
    grain(ctx, w, h, '#6b4a22', 900, 21);
    const slot = pictureSlot(layout, kind);
    // Compass rose behind the picture
    ctx.save();
    ctx.translate(w / 2, slot.top + slot.height / 2);
    ctx.strokeStyle = 'rgba(122,59,28,0.28)';
    ctx.lineWidth = 2;
    for (const r of [330, 300, 210]) {
      ctx.beginPath();
      ctx.arc(0, 0, r, 0, Math.PI * 2);
      ctx.stroke();
    }
    for (let i = 0; i < 16; i++) {
      ctx.rotate(Math.PI / 8);
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.lineTo(0, -(i % 2 ? 300 : 420));
      ctx.stroke();
    }
    ctx.restore();
    ctx.strokeStyle = '#7a3b1c';
    ctx.lineWidth = 4;
    ctx.strokeRect(44, 44, w - 88, h - 88);
    ctx.lineWidth = 1.5;
    ctx.strokeRect(58, 58, w - 116, h - 116);
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year' });
    if (kind === 'medal') {
      drawMedalIn(ctx, { x: 70, y: slot.top, width: w - 140, height: slot.height }, extras.medalPicture);
    } else {
      const box = { x: 80, y: slot.top + (slot.height - ((w - 160) / 1000) * 470) / 2, width: w - 160, height: ((w - 160) / 1000) * 470 };
      ctx.save();
      ctx.shadowColor = 'rgba(74,44,20,0.4)';
      ctx.shadowBlur = 18;
      ctx.shadowOffsetY = 6;
      ctx.fillStyle = '#c3b78e';
      ctx.fillRect(box.x, box.y, box.width, box.height);
      ctx.restore();
      drawWorld(ctx, box, card, extras.shown, t, 2, '#c3b78e');
      ctx.strokeStyle = '#7a3b1c';
      ctx.lineWidth = 4;
      ctx.strokeRect(box.x, box.y, box.width, box.height);
    }
    stats(ctx, layout, t, { top: layout.siteLineY - 64 - 178 + 10, items: card.stats });
    site(ctx, layout, t);
  },

  minimal(ctx, layout, kind, card, extras) {
    const t = THEMES.minimal;
    const { width: w, height: h } = layout;
    ctx.fillStyle = '#f7f5f0';
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = t.ink;
    ctx.fillRect(90, layout.id === 'story' ? 230 : 90, w - 180, 3);
    ctx.fillRect(90, h - (layout.id === 'story' ? 200 : 60), w - 180, 3);
    heading(ctx, layout, t, { kicker: card.kicker, title: card.title, tagline: card.tagline, big: kind === 'year', y: layout.kickerY + 20 });
    const slot = pictureSlot(layout, kind);
    if (kind === 'medal') {
      drawMedalIn(ctx, { x: 70, y: slot.top, width: w - 140, height: slot.height }, extras.medalPicture);
    } else {
      const box = { x: 90, y: slot.top + (slot.height - ((w - 180) / 1000) * 470) / 2, width: w - 180, height: ((w - 180) / 1000) * 470 };
      drawWorld(ctx, box, card, extras.shown, t, 0, '#0a2c50');
    }
    stats(ctx, layout, { ...t, rule: '#c9c3b3' }, { top: layout.siteLineY - 64 - 178 + 10, items: card.stats, figure: 124 });
    site(ctx, layout, t);
  },

  polaroid(ctx, layout, kind, card, extras) {
    const t = THEMES.polaroid;
    const { width: w, height: h } = layout;
    paper(ctx, w, h, ['#d4e8e4', '#b9d6d2']);
    ctx.fillStyle = 'rgba(255,255,255,0.35)';
    for (let x = 30; x < w; x += 54) for (let y = 30; y < h; y += 54) { ctx.beginPath(); ctx.arc(x, y, 2.5, 0, Math.PI * 2); ctx.fill(); }
    ctx.fillStyle = t.sub;
    spaced(ctx, card.kicker, 7, (text) => fittedText(ctx, text, { x: w / 2, y: layout.kickerY, width: w - 220, max: 28, min: 18, family: 'Gelasio', weight: '700' }));
    const slot = pictureSlot(layout, kind);
    const fw = w - 220;
    const inner = fw - 80;
    const innerH = kind === 'medal' ? slot.height * 0.9 : (inner / 1000) * 470 + 60;
    const fh = innerH + 40 + 190;
    const top = layout.kickerY + 60;
    ctx.save();
    ctx.translate(w / 2, top + fh / 2);
    ctx.rotate(-0.04);
    ctx.shadowColor = 'rgba(10,44,80,0.35)';
    ctx.shadowBlur = 36;
    ctx.shadowOffsetY = 16;
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(-fw / 2, -fh / 2, fw, fh);
    ctx.shadowColor = 'transparent';
    ctx.fillStyle = kind === 'medal' ? '#eef3f4' : '#fff';
    const px = -fw / 2 + 40;
    const py = -fh / 2 + 40;
    ctx.fillRect(px, py, inner, innerH);
    ctx.save();
    ctx.beginPath();
    ctx.rect(px, py, inner, innerH);
    ctx.clip();
    ctx.translate(w / 2, top + fh / 2);
    ctx.rotate(0.04);
    ctx.translate(-w / 2, -(top + fh / 2));
    ctx.restore();
    // Draw the picture un-rotated relative to the frame by drawing inside the same transform
    if (kind === 'medal') {
      drawMedalIn(ctx, { x: px, y: py, width: inner, height: innerH }, extras.medalPicture);
    } else {
      // The world map drawn within the rotated frame
      const mb = { x: px, y: py + 30, width: inner, height: (inner / 1000) * 470 };
      drawWorld(ctx, mb, card, extras.shown, t, 0);
    }
    ctx.fillStyle = t.ink;
    fittedText(ctx, card.title, { x: 0, y: py + innerH + 100, width: fw - 100, max: kind === 'year' ? 130 : 78, min: 40, family: 'Gelasio', weight: '700' });
    if (card.tagline) {
      ctx.fillStyle = t.sub;
      ctx.font = 'italic 400 36px Gelasio';
      ctx.fillText(card.tagline, 0, py + innerH + 150);
    }
    ctx.restore();
    stats(ctx, layout, t, { top: layout.siteLineY - 64 - 178 + 10, items: card.stats });
    site(ctx, layout, t);
  },

  ticketNavy: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'navy'),
  ticketCream: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'cream'),
  ticketStub: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'stub'),
  ticketWindow: (ctx, layout, kind, card, extras) => ticketCard(ctx, layout, kind, card, extras, 'window'),
};

/** One design of one kind of card as a PNG blob. kind: 'medal' | 'map' | 'year'; format: 'post' | 'story'. */
export async function drawDesignCard({ design, kind, format = 'post' }) {
  const card = SAMPLE_CARDS[kind];
  const layout = cardLayout(format);
  const [, medalPicture] = await Promise.all([loadFonts().then(() => document.fonts?.load?.('700 80px Gelasio')), card.medal ? loadMedalPicture(card.medal) : null]);
  const { canvas, ctx } = cardCanvas(layout);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  DRAW[design](ctx, layout, kind, card, { medalPicture, shown: WORLD_VIEW });
  return canvasPng(canvas);
}

// Kept so a picked design can reuse these without another import
export { cardMap, cardMapBox, namesOf, paintWatercolour };
