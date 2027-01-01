// A postcard's postage stamp, drawn on its canvas (25 Dec 2026, the user: "replace any stamps on
// the site with these"): the decorative stamp picked for the card's place, as the scrapbook's
// (components/scrapbook/art/PostageStamp.jsx): its scene (art/StampScene.jsx) in tones of the
// place's deep shade, in the scene's shape (upright, wide, tall, square, a cut shape or a block of
// four), its value in a corner, its stamp's words (never the place's: the postmark names it), an
// overprint where it has one and gold where it's printed in gold. A canvas can't read CSS, so the
// tones are mixed here as styles/postageStamp.css mixes them (in oklab), from brandColours.js
// STAMP_COLOURS, and the sizes are the stylesheet's on a stamp 100 wide.
import { sceneMarkup } from '@/components/scrapbook/art/sceneMarkup';
import { STAMP_COLOURS } from '@/utils/constants/brandColours';
import { font } from '@/utils/shareCard/drawShareCard';
import { stampTintFor } from '@/utils/scrapbook/stampModel';
import { stampOutline } from '@/utils/scrapbook/stampOutlines';
import { sceneCaption, sceneForPlace, sceneLook } from '@/utils/scrapbook/stampScenes';
import { clamp } from '@/utils/functions/numbers';

// The scenes' own canvas
const SCENE_W = 52;
const SCENE_H = 60;
// A rectangular stamp's height, 100 wide (the stylesheet's aspect ratios)
const RECT_HEIGHT = { upright: 125, wide: 80, tall: 500 / 3, square: 100 };
// A block of four: each stamp 50 × 62.5, and the sheet's margin under them for its words
const BLOCK_FACE = { w: 50, h: 62.5 };
const BLOCK_MARGIN = 15;
// A name longer than this is set a size smaller (PostageStamp.jsx LONG_NAME)
const LONG_NAME = 9;
const FAMILY = 'Gelasio';

// ── Colours ────────────────────────────────────────────────────────────────────────────────

const toLinear = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
const toSrgb = (c) => (c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055);

function toOklab(hex) {
  const [r, g, b] = [1, 3, 5].map((i) => toLinear(parseInt(hex.slice(i, i + 2), 16) / 255));
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
  return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s];
}

function fromOklab([L, A, B]) {
  const l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3;
  const m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3;
  const s = (L - 0.0894841775 * A - 1.291485548 * B) ** 3;
  const rgb = [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s];
  return `#${rgb.map((c) => Math.round(clamp(toSrgb(Math.max(0, c)), 0, 1) * 255).toString(16).padStart(2, '0')).join('')}`;
}

/** CSS's `color-mix(in oklab, a, b share%)`, for two `#rrggbb` colours. */
export function mixOklab(a, b, share) {
  const from = toOklab(a);
  const to = toOklab(b);
  const t = share / 100;
  return fromOklab(from.map((value, i) => value * (1 - t) + to[i] * t));
}

const withAlpha = (hex, alpha) => `${hex}${Math.round(alpha * 255).toString(16).padStart(2, '0')}`;

/** A field's tones, as .scrap-postage-scene's --s0…--s-hi, and its golds. */
export function sceneTones(field) {
  const { note, corner, gold } = STAMP_COLOURS;
  return {
    0: mixOklab(field, corner, 70),
    1: mixOklab(field, corner, 48),
    2: mixOklab(field, corner, 24),
    3: field,
    4: mixOklab(field, note, 30),
    5: mixOklab(field, note, 58),
    hi: mixOklab(field, note, 86),
    gold,
    goldDark: mixOklab(gold, corner, 30),
  };
}

// ── The stamp a card gets ──────────────────────────────────────────────────────────────────

/**
 * A card's stamp, for its place (`code`): the scene picked for it (sceneForPlace, as the
 * scrapbook's), on the place's deep shade. -> `{ scene, tint, field, look, words }`
 */
export function postcardStamp(code) {
  const scene = sceneForPlace(code);
  const tint = stampTintFor(code);
  return { scene, tint, field: STAMP_COLOURS.fields[tint] ?? STAMP_COLOURS.fields['atlas-night'], look: sceneLook(scene), words: sceneCaption(scene) };
}

/** The scene as a standalone SVG picture in its field's tones (the stylesheet's rules, with the colours mixed in). */
export function sceneSvg(markup, field) {
  const t = sceneTones(field);
  const rules = [
    ...[0, 1, 2, 3, 4, 5].map((n) => `.s-${n}{fill:${t[n]}}`),
    `.s-hi{fill:${t.hi}}`,
    `.s-ray{fill:${t[4]};fill-opacity:.28}`,
    `.s-gold{fill:${t.gold}}`,
    `.s-gold-dark{fill:${t.goldDark}}`,
    '.s-line-0,.s-line-hi,.s-line-gold{fill:none;stroke-linecap:round;stroke-linejoin:round}',
    `.s-line-0{stroke:${t[0]}}`,
    `.s-line-hi{stroke:${t.hi}}`,
    `.s-line-gold{stroke:${t.gold}}`,
    ...[1, 2, 3, 4, 5].map((n) => `.s-stop-${n}{stop-color:${t[n]}}`),
    `.s-letter{font-family:${FAMILY},Georgia,serif;font-weight:700}`,
  ].join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${markup.viewBox}" width="${SCENE_W * 10}" height="${SCENE_H * 10}"><style>${rules}</style>${markup.inner}</svg>`;
}

/** The card's stamp's scene as a picture's address (a data: URL), or null with no document. */
export function postcardStampUrl(stamp) {
  const markup = stamp ? sceneMarkup(stamp.scene) : null;
  return markup ? `data:image/svg+xml;charset=utf-8,${encodeURIComponent(sceneSvg(markup, stamp.field))}` : null;
}

/** A stamp's height on a stamp 100 wide. */
export function stampHeight(shape) {
  if (shape === 'block') return BLOCK_FACE.h * 2 + BLOCK_MARGIN;
  return stampOutline(shape)?.height ?? RECT_HEIGHT[shape] ?? RECT_HEIGHT.upright;
}

// ── Drawing ────────────────────────────────────────────────────────────────────────────────

// A shape's path: `{ points }` or `{ ellipse }`, or a box
function shapePath(s, area) {
  s.beginPath();
  if (area.ellipse) {
    const { cx, cy, rx, ry } = area.ellipse;
    s.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2);
  } else if (area.points) {
    area.points.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y)));
    s.closePath();
  } else s.rect(area.x, area.y, area.w, area.h);
}

// Holes along a box's edges, one at each corner and the rest evenly between (the CSS mask's)
function boxHoles({ x, y, w, h }, gap) {
  const along = (length) => Math.max(1, Math.round(length / gap));
  const across = along(w);
  const down = along(h);
  const holes = [];
  for (let i = 0; i <= across; i += 1) holes.push([x + (w * i) / across, y], [x + (w * i) / across, y + h]);
  for (let i = 1; i < down; i += 1) holes.push([x, y + (h * i) / down], [x + w, y + (h * i) / down]);
  return holes;
}

// The print's field and its soft light (.scrap-postage-print's), inside `area`, over `box`
function field(s, area, box, colour) {
  s.save();
  shapePath(s, area);
  s.clip();
  s.fillStyle = colour;
  s.fillRect(box.x, box.y, box.w, box.h);
  if (s.createRadialGradient) {
    s.translate(box.x + box.w / 2, box.y + box.h * 0.42);
    s.scale(box.w * 0.7, box.h * 0.6);
    const glow = s.createRadialGradient(0, 0, 0, 0, 0, 1);
    glow.addColorStop(0, withAlpha(STAMP_COLOURS.note, 0.22));
    glow.addColorStop(1, withAlpha(STAMP_COLOURS.note, 0));
    s.fillStyle = glow;
    s.fillRect(-2, -2, 4, 4);
  }
  s.restore();
}

// The scene, filling `box` (a quarter of it for one of a block's stamps, `part`), cut to `area`
function scene(s, image, area, box, part = null) {
  if (!image) return;
  const [qx, qy, qw, qh] = part === null ? [0, 0, SCENE_W, SCENE_H] : [(part % 2) * (SCENE_W / 2), Math.floor(part / 2) * (SCENE_H / 2), SCENE_W / 2, SCENE_H / 2];
  const k = Math.max(box.w / qw, box.h / qh);
  s.save();
  shapePath(s, area);
  s.clip();
  s.drawImage(image, box.x + box.w / 2 - (qx + qw / 2) * k, box.y + box.h / 2 - (qy + qh / 2) * k, SCENE_W * k, SCENE_H * k);
  s.restore();
}

function setText(s, size, colour, spacing = 0.1) {
  s.font = font(size, FAMILY, '700');
  s.fillStyle = colour;
  if ('letterSpacing' in s) s.letterSpacing = `${size * spacing}px`;
}

// The words on up to two lines within `width`, split between words where the longer line is shortest
function wordLines(s, words, width) {
  if (s.measureText(words).width <= width) return [words];
  const parts = words.split(' ');
  let best = [words];
  let widest = Infinity;
  for (let i = 1; i < parts.length; i += 1) {
    const pair = [parts.slice(0, i).join(' '), parts.slice(i).join(' ')];
    const longest = Math.max(...pair.map((line) => s.measureText(line).width));
    if (longest < widest) [best, widest] = [pair, longest];
  }
  return best;
}

// An overprint's words slanting across the picture between two bars
function overprint(s, words, { cx, cy }, ink, fieldColour) {
  s.save();
  s.translate(cx, cy);
  s.rotate((-18 * Math.PI) / 180);
  setText(s, 9.5, ink, 0.14);
  s.textAlign = 'center';
  s.textBaseline = 'middle';
  const text = words.toUpperCase();
  const half = s.measureText(text).width / 2 + 1;
  s.strokeStyle = fieldColour;
  s.lineWidth = 1.6;
  s.strokeText(text, 0, 0);
  s.fillText(text, 0, 0);
  s.fillRect(-half, -7.4, half * 2, 1.1);
  s.fillRect(-half, 6.3, half * 2, 1.1);
  s.restore();
}

// Upright, wide, tall or square: white paper, the print inside it with its frame line, the
// picture above its words' row
function rectStamp(s, stamp, image, height, ink) {
  const paper = { x: 0, y: 0, w: 100, h: height };
  s.fillStyle = STAMP_COLOURS.note;
  s.fillRect(0, 0, 100, height);
  const print = { x: 6, y: 6, w: 88, h: height - 12 };
  field(s, print, print, stamp.field);
  const long = stamp.words.length > LONG_NAME;
  const size = long ? 7.2 : 8.4;
  const row = size * 1.2 + 2.3;
  const art = { x: print.x + 5.3, y: print.y + 5.3, w: print.w - 10.6, h: print.h - 9.5 - row };
  scene(s, image, art, art);
  s.save();
  s.globalAlpha = 0.85;
  s.strokeStyle = ink;
  s.lineWidth = 1.1;
  s.strokeRect(print.x + 3, print.y + 3, print.w - 6, print.h - 6);
  s.restore();
  setText(s, 11.8, ink);
  s.textAlign = 'left';
  s.textBaseline = 'top';
  s.fillText(stamp.look.value, print.x + 6.9, print.y + 6.1);
  setText(s, size, ink, long ? 0.06 : 0.14);
  s.textAlign = 'center';
  s.textBaseline = 'alphabetic';
  const words = stamp.words.toUpperCase();
  const lines = wordLines(s, words, art.w);
  if (lines.length > 1) setText(s, size * 0.86, ink, 0.05);
  const bottom = print.y + print.h - 5.4;
  lines.forEach((line, i) => s.fillText(line, 50, bottom - (lines.length - 1 - i) * size * 0.95, art.w));
  if (stamp.look.overprint) overprint(s, stamp.look.overprint, { cx: 50, cy: art.y + art.h * 0.45 }, ink, stamp.field);
  return boxHoles(paper, 10.5).map(([x, y]) => [x, y, 2.5]);
}

// Where a cut shape's value and words sit (the stylesheet's, in % of the stamp's height and width)
const CUT_LABELS = {
  triangle: { value: { left: 23, bottom: 10.5, size: 8.5 }, words: { inset: 20, bottom: 9.5, start: 17, size: 6.8 } },
  'triangle-down': { value: { bottom: 30 }, words: { inset: 20, top: 9.5 } },
  diamond: { value: { top: 22 }, words: { inset: 25, top: 56 } },
  round: { value: { top: 12 }, words: { inset: 22, bottom: 15 } },
  oval: { value: { top: 9 }, words: { inset: 22, bottom: 11 } },
  hexagon: { value: { top: 13 }, words: { inset: 23, bottom: 19.5 } },
  octagon: { value: { top: 9 }, words: { inset: 20, bottom: 10 } },
};

// A triangle, a diamond, round, an oval, a hexagon or an octagon: its paper cut to the shape, the
// print inside its perforations, the frame line, and its words on a strip of the field
function cutStamp(s, stamp, image, outline, ink) {
  const height = outline.height;
  const box = { x: 0, y: 0, w: 100, h: height };
  s.fillStyle = STAMP_COLOURS.note;
  shapePath(s, outline.edge);
  s.fill();
  field(s, outline.printArea, box, stamp.field);
  scene(s, image, outline.printArea, box);
  s.save();
  s.globalAlpha = 0.9;
  s.strokeStyle = ink;
  s.lineWidth = 0.8;
  shapePath(s, outline.frame);
  s.stroke();
  s.restore();
  const labels = CUT_LABELS[outline.shape];
  // The words on their strip, on up to two lines
  const long = stamp.words.length > LONG_NAME;
  const size = labels.words.size ?? (long ? 6.9 : 7.6);
  setText(s, size, ink, long ? 0.05 : 0.08);
  const left = labels.words.inset + (labels.words.start ?? 0);
  const right = 100 - labels.words.inset;
  const width = right - left - 3;
  const lines = wordLines(s, stamp.words.toUpperCase(), width);
  const strip = lines.length * size * 1.15 + 1.6;
  const top = labels.words.top !== undefined ? (labels.words.top / 100) * height : height - (labels.words.bottom / 100) * height - strip;
  s.fillStyle = withAlpha(stamp.field, 0.88);
  s.fillRect(labels.words.inset, top, right - labels.words.inset, strip);
  setText(s, size, ink, long ? 0.05 : 0.08);
  s.textAlign = 'center';
  s.textBaseline = 'top';
  lines.forEach((line, i) => s.fillText(line, (left + right) / 2, top + 0.8 + i * size * 1.15 + size * 0.08, width));
  // The value
  const value = labels.value;
  setText(s, value.size ?? 11.8, ink);
  s.textBaseline = value.top !== undefined ? 'top' : 'bottom';
  s.textAlign = value.left !== undefined ? 'left' : 'center';
  const vy = value.top !== undefined ? (value.top / 100) * height : height - (value.bottom / 100) * height;
  s.fillText(stamp.look.value, value.left ?? 50, vy);
  if (stamp.look.overprint) overprint(s, stamp.look.overprint, { cx: 50, cy: height * 0.42 }, ink, stamp.field);
  return outline.holes.map(([x, y]) => [x, y, outline.hole]);
}

// A block of four: one picture across them, each stamp with its value, the words on the sheet's
// margin in the field's colour
function blockStamp(s, stamp, image, ink) {
  const height = BLOCK_FACE.h * 2 + BLOCK_MARGIN;
  s.fillStyle = STAMP_COLOURS.note;
  s.fillRect(0, 0, 100, height);
  const holes = [];
  [0, 1, 2, 3].forEach((part) => {
    const face = { x: (part % 2) * BLOCK_FACE.w, y: Math.floor(part / 2) * BLOCK_FACE.h, w: BLOCK_FACE.w, h: BLOCK_FACE.h };
    const print = { x: face.x + 4.2, y: face.y + 4.2, w: face.w - 8.4, h: face.h - 8.4 };
    field(s, print, print, stamp.field);
    const art = { x: print.x + 3.4, y: print.y + 3.4, w: print.w - 6.8, h: print.h - 6.8 };
    scene(s, image, art, art, part);
    s.save();
    s.globalAlpha = 0.85;
    s.strokeStyle = ink;
    s.lineWidth = 0.9;
    s.strokeRect(print.x + 2.5, print.y + 2.5, print.w - 5, print.h - 5);
    s.restore();
    setText(s, 8, ink);
    s.textAlign = 'left';
    s.textBaseline = 'top';
    s.fillText(stamp.look.value, print.x + 4.6, print.y + 3.8);
    holes.push(...boxHoles(face, 7.6).map(([x, y]) => [x, y, 2.3]));
  });
  const long = stamp.words.length > LONG_NAME;
  setText(s, long ? 7.2 : 8.4, stamp.field, long ? 0.06 : 0.14);
  s.textAlign = 'center';
  s.textBaseline = 'middle';
  s.fillText(stamp.words.toUpperCase(), 50, BLOCK_FACE.h * 2 + BLOCK_MARGIN / 2 + 0.6, 94);
  return holes;
}

/**
 * Draw the card's stamp (`stamp`, postcardStamp's) in `box` on `ctx`, as big as fits, at its top
 * right, with its scene's picture (`image`, the loaded postcardStampUrl; the field alone without
 * it) and a soft shadow in `shade`. Drawn on a sheet of its own, its perforations cut out of it.
 * -> where it was drawn, `{ x, y, w, h }`.
 */
export function drawPostageStamp(ctx, box, stamp, image, { shade }) {
  const { shape, gold } = stamp.look;
  const height = stampHeight(shape);
  const unit = Math.min(box.w / 100, box.h / height);
  const placed = { w: Math.round(100 * unit), h: Math.round(height * unit) };
  placed.x = box.x + box.w - placed.w;
  placed.y = box.y;
  const sheet = document.createElement('canvas');
  sheet.width = placed.w;
  sheet.height = placed.h;
  const s = sheet.getContext('2d');
  if (!s) return placed;
  s.scale(placed.w / 100, placed.h / height);
  const ink = gold ? STAMP_COLOURS.gold : STAMP_COLOURS.note;
  const outline = stampOutline(shape);
  let holes;
  if (shape === 'block') holes = blockStamp(s, stamp, image, ink);
  else if (outline) holes = cutStamp(s, stamp, image, outline, ink);
  else holes = rectStamp(s, stamp, image, height, ink);
  // The perforations, cut out of the paper
  s.globalCompositeOperation = 'destination-out';
  s.fillStyle = STAMP_COLOURS.corner;
  for (const [x, y, r] of holes) {
    s.beginPath();
    s.arc(x, y, r, 0, Math.PI * 2);
    s.fill();
  }
  s.globalCompositeOperation = 'source-over';
  ctx.save();
  ctx.shadowColor = shade;
  ctx.shadowBlur = 10;
  ctx.shadowOffsetY = 4;
  ctx.drawImage(sheet, placed.x, placed.y);
  ctx.restore();
  return placed;
}
