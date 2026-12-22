// The share card (21 Nov 2026, the user's wish, from the business review: "one tap makes an
// image of your map ... for Instagram stories and WhatsApp"): a picture of a map in the
// poster look, drawn on a canvas in the browser, nothing sent anywhere. Portrait, 1080 × 1350
// (Instagram's 4:5; WhatsApp and stories show it whole). The places in `highlight` wear
// their pastel (or the map design's colour), the rest plain land; under the map, up to three
// big numbers. It never shows a pin or a name other than the title, and a photo only when
// its card brings one (a bucket list item ticked off, 10 Dec 2026: `photo`).
// A card can ask for its places close up (`mapView: 'fit'`, cardMapView.js; 24 Nov 2026, the
// user's wish): one country's own map with its states or provinces, or the world cropped round
// places near each other. The trip card always does; the year's card when its owner chooses.
// A card comes as a post or a story (`format`; 10 Dec 2026, job 7): the same card, laid out by
// cardLayout for its shape, a story's words clear of the bands the apps cover.
// Its look since 19 Dec 2026 (the user's redesign): the site's own, the cream paper in a fine gold
// double edge, the title in navy in the site's serif, the map's sea a watercolour wash in a
// rounded box, the numbers in navy, and the site's address in gold at the foot; everything
// between the title and the address centred, so nothing sits stranded. The year's stories and the
// travel videos draw with the same parts (the paper, heading, map, numbers and address).
import { COUNTRIES, COUNTRY_BY_CODE } from '@/utils/map/countries';
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import { UK_NATION_SHAPES } from '@/utils/map/ukNationShapes';
import { REGION_PARENT } from '@/utils/map/regionPlaces';
import { isAntarctic, isPole } from '@/utils/map/specialPlaces';
import { pastelNumberFor } from '@/utils/map/visitStatus';
import { cleanCountryColours } from '@/utils/map/mapDesign';
import { SHARE_CARD_ATLAS as A, SHARE_CARD_COLOURS as C } from '@/utils/constants/brandColours';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { forCanvas } from '@/utils/media/canvasUrl';
import { loadCountryMap } from '@/utils/map/countryMapGeo';
import { MAP_BOTTOM_NO_ANTARCTICA, MAP_BOTTOM_WITH_ANTARCTICA, MAP_TOP, MAP_WIDTH, WORLD_VIEW, cardMapView } from './cardMapView';
import { loadCropDetail } from './cropDetail';
import { loadMedalPicture, medalAspect } from '@/utils/achievements/medalArt';

export const CARD_WIDTH = 1080;
export const CARD_HEIGHT = 1350;

/**
 * The shapes a card comes in: a post (Instagram's feed, 4:5) or a story (Stories, Reels covers,
 * TikTok's photo posts and WhatsApp status, 9:16). A story keeps its words out of the top and
 * bottom 250 px (`clearTop`, `clearBottom`), where the apps put their buttons, the reply bar
 * and a link sticker; the frame and the paper run on through them.
 */
export const CARD_FORMATS = Object.freeze({
  post: Object.freeze({ id: 'post', width: CARD_WIDTH, height: CARD_HEIGHT, clearTop: 0, clearBottom: 0 }),
  story: Object.freeze({ id: 'story', width: 1080, height: 1920, clearTop: 250, clearBottom: 250 }),
});
export const cardFormat = (id) => CARD_FORMATS[id] ?? CARD_FORMATS.post;

// The biggest each line's lettering is drawn, in pixels (the kicker, the title, the site's
// address): what keeps a story's words out of its clear bands (cardLayout's tests)
export const KICKER_SIZE = 30;
export const TITLE_SIZE = 84;
export const SITE_SIZE = 36;

// The map's drawing is shared with the map poster (utils/poster/drawMapPoster.js); its edges
// live with the close-up views (cardMapView.js)
export { MAP_BOTTOM_NO_ANTARCTICA, MAP_BOTTOM_WITH_ANTARCTICA, MAP_TOP, MAP_WIDTH };
// A close-up map's height on the card, in pixels: at least a world map's, and no more than
// leaves room for the numbers and a line of names
const CLOSE_UP_MIN = 380;
const CLOSE_UP_MAX = 600;
// A badge's sticker stands taller than a world map's box, so the card has no empty band
// between it and the numbers
const BADGE_BOX_HEIGHT = 520;
// The site's strip at the foot
const STRIP_HEIGHT = 100;
// The share card's (19 Dec 2026): a medal's height where the map goes (its ribbon and disc, no
// empty band under it), the numbers' and their names' height, and the gap between the picture
// and the numbers
const CARD_MEDAL_HEIGHT = Object.freeze({ post: 610, story: 740 });
export const CARD_STATS_HEIGHT = 178;
const CARD_GAP = 50;

/**
 * Where a card's parts go for its shape (`format`: 'post' or 'story'), in pixels: the format's
 * size and clear bands, the kicker's and title's baselines, the map's top, a close-up's least
 * and most height, a badge's box, the foot of the room for the numbers and names
 * (`roomBottom`), and the site's strip (`stripTop`, `stripHeight`) with its baseline. A post is
 * as the card has always been; a story starts below its top band and ends its strip above the
 * bottom one, with more room for a close-up between.
 */
export function cardLayout(format = 'post') {
  const shape = cardFormat(format);
  const story = shape.id === 'story';
  const stripTop = shape.height - Math.max(150, shape.clearBottom + 110);
  const siteLineY = shape.height - (story ? shape.clearBottom + 24 : 72);
  return {
    ...shape,
    kickerY: story ? shape.clearTop + 80 : 124,
    titleY: story ? shape.clearTop + 170 : 214,
    // The share card's (drawShareCard's): the gold rule under the title, the site's address at
    // the foot, and the room between them (the map, the numbers and the names; the year's
    // stories and the travel videos' cards too)
    ruleY: story ? shape.clearTop + 206 : 250,
    siteLineY,
    contentTop: (story ? shape.clearTop + 206 : 250) + 48,
    contentBottom: siteLineY - 64,
    mapTop: story ? shape.clearTop + 218 : 262,
    closeUpMin: story ? 460 : CLOSE_UP_MIN,
    closeUpMax: story ? 780 : CLOSE_UP_MAX,
    badgeBoxHeight: story ? 640 : BADGE_BOX_HEIGHT,
    roomBottom: stripTop - 25,
    stripTop,
    stripHeight: STRIP_HEIGHT,
    siteY: stripTop + 64,
  };
}

const SHAPED = COUNTRIES.filter((c) => COUNTRY_SHAPES[c.code]);
const SHAPED_SPLIT_UK = [...SHAPED.filter((c) => c.code !== 'GB'), ...COUNTRIES.filter((c) => c.kind === 'NATION')];
const DOTTED = COUNTRIES.filter((c) => !COUNTRY_SHAPES[c.code] && !isPole(c.code) && c.kind !== 'NATION');
const shapesOf = (code) => COUNTRY_SHAPES[code] ?? UK_NATION_SHAPES[code] ?? [];

// Path2D objects are made once a session (the shapes never change)
const pathCache = new Map();
function pathsOf(code) {
  if (!pathCache.has(code)) pathCache.set(code, shapesOf(code).map((d) => new Path2D(d)));
  return pathCache.get(code);
}
// A small place's detailed outline (a close-up's: cropDetail.js), its Path2Ds made once per outline
const detailPathCache = new WeakMap();
function detailPathsOf(paths) {
  if (!detailPathCache.has(paths)) detailPathCache.set(paths, paths.map((d) => new Path2D(d)));
  return detailPathCache.get(paths);
}

export async function loadFonts() {
  if (typeof document === 'undefined' || !document.fonts?.load) return;
  try {
    await Promise.all([
      document.fonts.load('84px TravelFont'),
      document.fonts.load('600 34px Poppins'),
      document.fonts.load('500 30px Poppins'),
      // The share card's: the site's serif, bold, and its italic for the places' names
      document.fonts.load('700 80px Gelasio'),
      document.fonts.load('italic 400 28px Gelasio'),
    ]);
  } catch {
    // The card is still drawn, in the browser's own fonts
  }
}

export const font = (size, family = 'TravelFont', weight = '') => `${weight ? `${weight} ` : ''}${size}px ${family}`;

/** Draw `text` centred at `y` at the largest size from `max` down to `min` that fits `width`, else cut short. */
export function fittedText(ctx, text, { x, y, width, max, min, family, weight, step = 2 }) {
  let size = max;
  ctx.font = font(size, family, weight);
  while (size > min && ctx.measureText(text).width > width) {
    size -= step;
    ctx.font = font(size, family, weight);
  }
  let shown = text;
  while (shown.length > 1 && ctx.measureText(shown).width > width) shown = `${shown.slice(0, -2).trimEnd()}…`;
  ctx.fillText(shown, x, y);
  return size;
}

/**
 * A number's name (CARD_STATS_HEIGHT's room under the figure): on one line as big as fits from
 * `max` down to `min`, as fittedText; one too long at `min` ("Countries in Scandinavia", 22 Dec
 * 2026: cut short before) goes on two lines, split between its words where the longer line is
 * shortest, the pair centred on `y` at up to 4px over `min`, a line still too long cut with "…".
 * -> the size drawn
 */
export function fittedLabel(ctx, text, { x, y, width, max, min, family, weight }) {
  const words = String(text).split(' ').filter(Boolean);
  ctx.font = font(min, family, weight);
  if (words.length < 2 || ctx.measureText(text).width <= width) return fittedText(ctx, text, { x, y, width, max, min, family, weight });
  let best = null;
  for (let i = 1; i < words.length; i++) {
    const lines = [words.slice(0, i).join(' '), words.slice(i).join(' ')];
    const longest = Math.max(...lines.map((line) => ctx.measureText(line).width));
    if (!best || longest < best.longest) best = { lines, longest };
  }
  let size = Math.min(max, min + 4);
  ctx.font = font(size, family, weight);
  while (size > min && Math.max(...best.lines.map((line) => ctx.measureText(line).width)) > width) {
    size -= 2;
    ctx.font = font(size, family, weight);
  }
  const [first, second] = best.lines;
  fittedText(ctx, first, { x, y: y - size * 0.6, width, max: size, min: size, family, weight });
  fittedText(ctx, second, { x, y: y + size * 0.75, width, max: size, min: size, family, weight });
  return size;
}

/** The places' names, A to Z: countries, the UK's nations and special places (a region's country is listed already). */
export const namesOf = (codes) =>
  [...codes]
    .map((code) => COUNTRY_BY_CODE[code])
    .filter((place) => place && place.kind !== 'REGION')
    .map((place) => place.name)
    .sort((a, b) => a.localeCompare(b));

/**
 * The names as lines of at most `width`, joined by " · ", at most `maxLines`; the last says
 * "and N more" when they don't all fit.
 */
export function nameLines(ctx, names, width, maxLines) {
  const lines = [];
  let line = '';
  for (let i = 0; i < names.length; i++) {
    const next = line ? `${line} · ${names[i]}` : names[i];
    if (ctx.measureText(next).width <= width || !line) {
      line = next;
      continue;
    }
    lines.push(line);
    line = names[i];
    if (lines.length === maxLines) {
      // Out of room: the last line makes way for the count of the rest
      let last = lines.pop();
      let shownCount = lines.reduce((n, l) => n + l.split(' · ').length, 0) + last.split(' · ').length;
      const more = () => ` · and ${names.length - shownCount} more`;
      while (last.includes(' · ') && ctx.measureText(`${last}${more()}`).width > width) {
        last = last.slice(0, last.lastIndexOf(' · '));
        shownCount -= 1;
      }
      lines.push(`${last}${more()}`);
      return lines;
    }
  }
  if (line) lines.push(line);
  return lines;
}

/**
 * `text` as lines of at most `width` (whole words; a word wider than that on a line of its
 * own), at most `maxLines`, the last cut short with an ellipsis when the rest doesn't fit.
 */
export function textLines(ctx, text, width, maxLines) {
  const words = String(text || '').split(/\s+/).filter(Boolean);
  const lines = [];
  let line = '';
  for (const word of words) {
    const next = line ? `${line} ${word}` : word;
    if (!line || ctx.measureText(next).width <= width) {
      line = next;
      continue;
    }
    lines.push(line);
    line = word;
  }
  if (line) lines.push(line);
  if (lines.length <= maxLines) return lines;
  const shown = lines.slice(0, maxLines);
  let last = `${shown[maxLines - 1]}…`;
  while (last.includes(' ') && ctx.measureText(last).width > width) last = `${last.slice(0, last.lastIndexOf(' '))}…`;
  shown[maxLines - 1] = last;
  return shown;
}

/**
 * The colour a highlighted place wears: the design's (a region its country's), else its pastel
 * in `palette` (a poster's look has its own: Black and white's greys; 27 Nov 2026).
 */
function fillFor(code, colours, palette = C) {
  if (colours[code]) return colours[code];
  const parent = REGION_PARENT[code];
  if (parent && colours[parent]) return colours[parent];
  if (code === 'AQ') return palette.ice ?? C.ice;
  const visits = palette.visits ?? C.visits;
  return visits[pastelNumberFor(code) - 1] ?? visits[0];
}

/** `picture` drawn over `box` as CSS's `cover` does: filling it, centred, cut to its shape. */
function drawCover(ctx, picture, box) {
  const width = picture.naturalWidth || picture.width;
  const height = picture.naturalHeight || picture.height;
  if (!width || !height) return;
  const scale = Math.max(box.width / width, box.height / height);
  const drawnWidth = width * scale;
  const drawnHeight = height * scale;
  ctx.drawImage(picture, box.x + (box.width - drawnWidth) / 2, box.y + (box.height - drawnHeight) / 2, drawnWidth, drawnHeight);
}

/** A rectangle's path, its corners rounded by `r` (none at 0). */
export function roundedRectPath(ctx, x, y, width, height, r = 0) {
  const radius = Math.max(0, Math.min(r, width / 2, height / 2));
  ctx.beginPath();
  if (!radius) {
    ctx.rect(x, y, width, height);
    return;
  }
  ctx.moveTo(x + radius, y);
  ctx.lineTo(x + width - radius, y);
  ctx.quadraticCurveTo(x + width, y, x + width, y + radius);
  ctx.lineTo(x + width, y + height - radius);
  ctx.quadraticCurveTo(x + width, y + height, x + width - radius, y + height);
  ctx.lineTo(x + radius, y + height);
  ctx.quadraticCurveTo(x, y + height, x, y + height - radius);
  ctx.lineTo(x, y + radius);
  ctx.quadraticCurveTo(x, y, x + radius, y);
  ctx.closePath();
}

// A map's box as its clip, rounded by `radius`
function clipBox(ctx, box, radius) {
  roundedRectPath(ctx, box.x, box.y, box.width, box.height, radius);
  ctx.clip();
}

// The sea under a map's land: the palette's colour, or a painter of its own (the card's watercolour)
function paintSea(ctx, box, { palette, seaPainter }) {
  if (seaPainter) {
    seaPainter(ctx, box);
    return;
  }
  ctx.fillStyle = palette.sea;
  ctx.fillRect(box.x, box.y, box.width, box.height);
}

// A colour as #rrggbbaa: `hex` (#rrggbb) at `alpha` (0 to 1)
const withAlpha = (hex, alpha) =>
  `${hex}${Math.round(clamp(alpha, 0, 1) * 255)
    .toString(16)
    .padStart(2, '0')}`;

// The same random numbers for the same seed (mulberry32), so a card draws alike every time
function seededRandom(seed) {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = state;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// How many soft blots of colour the sea is washed with, and specks of the paper's grain
const WATER_WASHES = 40;
const WATER_GRAIN = 420;

/**
 * The card's sea, painted as a watercolour (19 Dec 2026, the user's wish: "have a blue water colour
 * background instead"): a pale first wash over the whole of `box`, soft blots of the deeper blues
 * over it, the paint pooled darker towards the edges, the paper's grain through it, and the line
 * it dried to along the edge. The same for the same box, every time (`seed`).
 */
export function paintWatercolour(ctx, box, { water = A.water, seed = 19 } = {}) {
  const random = seededRandom(seed * 7919 + Math.round(box.width) * 31 + Math.round(box.height));
  const { x, y, width, height } = box;
  ctx.fillStyle = water.base;
  ctx.fillRect(x, y, width, height);
  const reach = Math.max(width, height);
  for (let i = 0; i < WATER_WASHES; i++) {
    const colour = water.washes[i % water.washes.length];
    const cx = x + random() * width;
    const cy = y + random() * height;
    const r = (0.06 + random() * 0.22) * reach;
    const strength = 0.22 + random() * 0.26;
    const wash = ctx.createRadialGradient(cx, cy, r * 0.05, cx, cy, r);
    wash.addColorStop(0, withAlpha(colour, strength));
    wash.addColorStop(0.6, withAlpha(colour, strength * 0.55));
    // Every other blot dried with a darker rim, as a watercolour's blooms do
    if (i % 2) wash.addColorStop(0.9, withAlpha(colour, strength * 0.9));
    wash.addColorStop(1, withAlpha(colour, 0));
    ctx.fillStyle = wash;
    ctx.fillRect(x, y, width, height);
  }
  // The paint pooled darker towards the edges, as a wash dries
  ctx.save();
  ctx.translate(x + width / 2, y + height / 2);
  ctx.scale(1, height / width);
  const pooled = ctx.createRadialGradient(0, 0, width * 0.3, 0, 0, width * 0.72);
  pooled.addColorStop(0, withAlpha(water.edge, 0));
  pooled.addColorStop(1, withAlpha(water.edge, 0.42));
  ctx.fillStyle = pooled;
  ctx.fillRect(-width / 2, -width / 2, width, width);
  ctx.restore();
  // The paper's grain showing through
  for (let i = 0; i < WATER_GRAIN; i++) {
    ctx.globalAlpha = 0.08 + random() * 0.14;
    ctx.fillStyle = random() < 0.7 ? water.grain : water.edge;
    ctx.beginPath();
    ctx.arc(x + random() * width, y + random() * height, 0.6 + random() * 1.4, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
}

/**
 * The world map in `box` (its height follows the width). `palette` (sea, land, edges, ice,
 * frame) and the line widths and dot radius, in canvas pixels, default to the share card's;
 * the poster draws it bigger in its own colours. `view` (`[x, y, width, height]` in map units:
 * a card's close-up crop) fits that part of the world in the box, whose height then stays as
 * given, centred, the land round it showing. `seaPicture` (a loaded image: a poster's map
 * style's own sea, 27 Nov 2026) covers the sea, under the land. `detail` (`{ code: paths }`, a
 * close-up's small places: cropDetail.js) draws those places from their detailed outlines.
 * -> the map's height in pixels
 */
/**
 * Where drawMap puts the world in `box` (with `view`, a close-up's crop): `{ scale, x, y }`, a
 * point in map units at canvas pixels `x + mapX * scale`, `y + mapY * scale`. The travel videos
 * (job 8) place their stars and strings by it.
 */
export function mapTransform({ box, view = null }) {
  const scale = view ? Math.min(box.width / view[2], box.height / view[3]) : box.width / MAP_WIDTH;
  return view
    ? { scale, x: box.x + box.width / 2 - (view[0] + view[2] / 2) * scale, y: box.y + box.height / 2 - (view[1] + view[3] / 2) * scale }
    : { scale, x: box.x, y: box.y - MAP_TOP * scale };
}

export function drawMap(
  ctx,
  {
    box,
    highlight,
    splitUk,
    colours,
    withAntarctica,
    view = null,
    detail = null,
    palette = C,
    seaPicture = null,
    seaPainter = null,
    radius = 0,
    edgeWidth = 0.8,
    dotRadius = 5,
    frameWidth = 3,
  },
) {
  const bottom = withAntarctica ? MAP_BOTTOM_WITH_ANTARCTICA : MAP_BOTTOM_NO_ANTARCTICA;
  const { scale, x, y } = mapTransform({ box, view });
  ctx.save();
  clipBox(ctx, box, radius);
  paintSea(ctx, box, { palette, seaPainter });
  if (seaPicture) drawCover(ctx, seaPicture, box);

  ctx.translate(x, y);
  ctx.scale(scale, scale);
  ctx.lineJoin = 'round';
  ctx.lineWidth = edgeWidth / scale;
  for (const place of splitUk ? SHAPED_SPLIT_UK : SHAPED) {
    const antarctic = isAntarctic(place.code);
    if (antarctic && !withAntarctica) continue;
    const marked = highlight.has(place.code);
    ctx.fillStyle = marked ? fillFor(place.code, colours, palette) : antarctic ? palette.ice : palette.land;
    ctx.strokeStyle = antarctic ? palette.iceEdge : palette.landEdge;
    for (const path of detail?.[place.code] ? detailPathsOf(detail[place.code]) : pathsOf(place.code)) {
      ctx.fill(path);
      ctx.stroke(path);
    }
  }
  // The micro-states' dots, when marked (Monaco, Singapore)
  for (const place of DOTTED) {
    if (!highlight.has(place.code) || place.pinY > bottom) continue;
    ctx.beginPath();
    ctx.arc(place.pinX, place.pinY, dotRadius / scale, 0, Math.PI * 2);
    ctx.fillStyle = fillFor(place.code, colours, palette);
    ctx.fill();
    ctx.stroke();
  }
  ctx.restore();

  if (frameWidth > 0) {
    ctx.strokeStyle = palette.brown;
    ctx.lineWidth = frameWidth;
    ctx.strokeRect(box.x, box.y, box.width, box.height);
  }
  return view ? box.height : (bottom - MAP_TOP) * scale;
}

/**
 * Only these places (`codes`), coloured in as drawMap colours them, over a map it drew in the
 * same `box` and `view`, at `alpha` (a travel video's country fading in as it's reached; job 8).
 */
export function fillPlaces(ctx, { box, codes, colours = {}, view = null, alpha = 1, palette = C, edgeWidth = 0.8, dotRadius = 5 }) {
  const { scale, x, y } = mapTransform({ box, view });
  ctx.save();
  ctx.beginPath();
  ctx.rect(box.x, box.y, box.width, box.height);
  ctx.clip();
  ctx.globalAlpha = alpha;
  ctx.translate(x, y);
  ctx.scale(scale, scale);
  ctx.lineJoin = 'round';
  ctx.lineWidth = edgeWidth / scale;
  ctx.strokeStyle = palette.landEdge;
  for (const code of codes) {
    ctx.fillStyle = fillFor(code, colours, palette);
    const paths = pathsOf(code);
    for (const path of paths) {
      ctx.fill(path);
      ctx.stroke(path);
    }
    const dot = DOTTED.find((place) => place.code === code);
    if (!paths.length && dot) {
      ctx.beginPath();
      ctx.arc(dot.pinX, dot.pinY, dotRadius / scale, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
  }
  ctx.restore();
}

// A country map's areas as Path2D objects, made once per map a session
const countryPathCache = new WeakMap();
function countryPathsOf(geo) {
  if (!countryPathCache.has(geo)) countryPathCache.set(geo, geo.areas.map((area) => area.paths.map((d) => new Path2D(d))));
  return countryPathCache.get(geo);
}

/**
 * One country's own map (utils/map/countryMaps/, as a country's own map on the site draws it)
 * in `box`, its opening view (`geo.view`, the insets with it) fitted in the middle with a
 * little sea round it: every state or province in its pastel (`colour`, no two neighbours
 * alike), their borders, and each inset's dashed frame.
 */
export function drawCountryMap(ctx, { box, geo, palette = C, seaPainter = null, radius = 0, edgeWidth = 1.2, frameWidth = 3 }) {
  const [vx, vy, vw, vh] = geo.view;
  const scale = Math.min(box.width / (vw * 1.12), box.height / (vh * 1.12));
  ctx.save();
  clipBox(ctx, box, radius);
  paintSea(ctx, box, { palette, seaPainter });
  ctx.translate(box.x + box.width / 2 - (vx + vw / 2) * scale, box.y + box.height / 2 - (vy + vh / 2) * scale);
  ctx.scale(scale, scale);
  ctx.lineJoin = 'round';

  // The insets' frames, as a printed atlas has them
  ctx.strokeStyle = palette.brown;
  ctx.lineWidth = 2 / scale;
  ctx.setLineDash([8 / scale, 5 / scale]);
  for (const frame of geo.frames.slice(1)) {
    if (frame.box) ctx.strokeRect(frame.box[0], frame.box[1], frame.box[2], frame.box[3]);
  }
  ctx.setLineDash([]);

  ctx.lineWidth = edgeWidth / scale;
  ctx.strokeStyle = palette.landEdge;
  const paths = countryPathsOf(geo);
  geo.areas.forEach((area, i) => {
    ctx.fillStyle = palette.visits[(area.colour || 1) - 1] ?? palette.visits[0];
    for (const path of paths[i]) {
      ctx.fill(path);
      ctx.stroke(path);
    }
  });
  ctx.restore();

  if (frameWidth > 0) {
    ctx.strokeStyle = palette.brown;
    ctx.lineWidth = frameWidth;
    ctx.strokeRect(box.x, box.y, box.width, box.height);
  }
  return box.height;
}

/**
 * The map a card shows (`mapView`: 'world', or 'fit' for its places close up, cardMapView.js),
 * with a country's own map loaded when that's the close-up, and a crop's small places' detailed
 * outlines (cropDetail.js; 17 Dec 2026): `{ kind, view?, geo?, detail? }`. A country map that
 * can't be loaded (offline) gives the world.
 */
export async function cardMap(highlight, mapView, { splitUk = false } = {}) {
  const view = mapView === 'fit' ? cardMapView(highlight) : WORLD_VIEW;
  if (view.kind === 'crop') return { ...view, detail: await loadCropDetail(view.view, { splitUk }) };
  if (view.kind !== 'country') return view;
  try {
    return { ...view, geo: await loadCountryMap(view.code) };
  } catch {
    return WORLD_VIEW;
  }
}

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

/**
 * A country collection's medal (24 Nov 2026), standing in `box` where a card's map goes:
 * `picture` (loadMedalPicture, utils/achievements/medalArt.js: the site's own medal on its
 * ribbon, 19 Dec 2026) as tall as the box, in its middle. Nothing without one.
 */
export function drawMedal(ctx, { box, picture }) {
  if (!picture) return;
  const aspect = medalAspect({ ribbon: true });
  const height = Math.min(box.height, box.width / aspect);
  const width = height * aspect;
  ctx.drawImage(picture, box.x + (box.width - width) / 2, box.y + (box.height - height) / 2, width, height);
}

/**
 * A badge's luggage sticker (25 Nov 2026, the user's wish: share a badge when it's earned),
 * standing in `box` where a card's map goes, as the badge suitcase shows it (BadgeSticker):
 * a parchment disc in a double poster-red ring, slapped on at a slight tilt, its icon
 * (`badge.icon`: iconShape.js's viewBox and paths) and number (`badge.short`) in the deep
 * red, and the red tick of an earned badge at its top right.
 */
export function drawBadgeSticker(ctx, { box, badge }) {
  const S = C.sticker;
  const cx = box.x + box.width / 2;
  const cy = box.y + box.height / 2;
  const r = Math.min(box.height * 0.44, box.width * 0.34);
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate((-5 * Math.PI) / 180);
  // The disc, then the double ring: a thick outer band, a gap, a thin inner one
  ctx.fillStyle = S.face;
  ctx.beginPath();
  ctx.arc(0, 0, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = S.ring;
  ctx.lineWidth = r * 0.07;
  ctx.beginPath();
  ctx.arc(0, 0, r - r * 0.035, 0, Math.PI * 2);
  ctx.stroke();
  ctx.lineWidth = r * 0.035;
  ctx.beginPath();
  ctx.arc(0, 0, r * 0.84, 0, Math.PI * 2);
  ctx.stroke();

  // The icon, fitted in a square above the middle (in the middle when there's no number)
  const short = badge?.short ? String(badge.short) : '';
  const icon = badge?.icon;
  const side = r * (short ? 0.72 : 0.95);
  const iconMiddle = short ? -r * 0.18 : 0;
  if (icon) {
    const [vx, vy, vw, vh] = icon.viewBox;
    const scale = side / Math.max(vw, vh);
    ctx.save();
    ctx.translate(-(vw * scale) / 2 - vx * scale, iconMiddle - (vh * scale) / 2 - vy * scale);
    ctx.scale(scale, scale);
    ctx.fillStyle = S.ink;
    for (const d of icon.paths) ctx.fill(new Path2D(d));
    ctx.restore();
  }
  if (short) {
    ctx.fillStyle = S.ink;
    fittedText(ctx, short, { x: 0, y: r * 0.62, width: r * 1.1, max: Math.round(r * 0.36), min: 20, family: 'TravelFont' });
  }

  // The tick of an earned badge, on its disc at the top right
  const tx = r * 0.72;
  const ty = -r * 0.72;
  const tr = r * 0.2;
  ctx.fillStyle = S.tick;
  ctx.beginPath();
  ctx.arc(tx, ty, tr, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = S.tickInk;
  ctx.lineWidth = tr * 0.22;
  ctx.stroke();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.lineWidth = tr * 0.26;
  ctx.beginPath();
  ctx.moveTo(tx - tr * 0.45, ty + tr * 0.02);
  ctx.lineTo(tx - tr * 0.1, ty + tr * 0.38);
  ctx.lineTo(tx + tr * 0.48, ty - tr * 0.36);
  ctx.stroke();
  ctx.restore();
}

/** A new canvas the size of `layout` (cardLayout), and its 2D context. */
export function cardCanvas(layout) {
  const canvas = document.createElement('canvas');
  canvas.width = layout.width;
  canvas.height = layout.height;
  return { canvas, ctx: canvas.getContext('2d') };
}

/**
 * A card's map (`shownMap`: cardMap's) in a box from `top`, as wide as the card's room: the
 * world (Antarctica only when it's one of the places), or a close-up as tall as its places'
 * shape asks, between `layout`'s limits. -> the map's height in pixels
 */
export function drawCardMap(ctx, { layout, top, shownMap, marked, splitUk = false, colours = {}, look = null }) {
  const withAntarctica = marked.has('AQ') || marked.has('XS');
  const box = cardMapBox({ layout, top, shownMap, marked });
  if (shownMap.kind === 'country') return drawCountryMap(ctx, { box, geo: shownMap.geo, ...look });
  const crop = shownMap.kind === 'crop';
  return drawMap(ctx, { box, highlight: marked, splitUk, colours, withAntarctica, view: crop ? shownMap.view : null, detail: crop ? shownMap.detail : null, ...look });
}

/**
 * Where a card's map goes (drawCardMap), from `top`, as wide as the card's room: the world's
 * height for its width, or a close-up's as its places' shape asks, between `layout`'s limits.
 */
export function cardMapBox({ layout, top, shownMap, marked }) {
  const withAntarctica = marked.has('AQ') || marked.has('XS');
  const box = { x: 70, y: top, width: layout.width - 140, height: 0 };
  box.height = ((withAntarctica ? MAP_BOTTOM_WITH_ANTARCTICA : MAP_BOTTOM_NO_ANTARCTICA) - MAP_TOP) * (box.width / MAP_WIDTH);
  if (shownMap.kind === 'crop') box.height = clamp((box.width * shownMap.view[3]) / shownMap.view[2], layout.closeUpMin, layout.closeUpMax);
  if (shownMap.kind === 'country') box.height = clamp((box.width * shownMap.geo.view[3]) / shownMap.geo.view[2], layout.closeUpMin, layout.closeUpMax);
  return box;
}

// The share card's map (19 Dec 2026): the watercolour sea in a box with rounded corners, no
// frame, the land a shade lighter than the paper with fine slate edges, the insets' frames gold
const CARD_MAP_RADIUS = 28;
const CARD_MAP_PALETTE = Object.freeze({ ...C, land: A.land, landEdge: A.landEdge, ice: A.ice, iceEdge: A.iceEdge, brown: A.gold });
export const CARD_MAP_LOOK = Object.freeze({ palette: CARD_MAP_PALETTE, seaPainter: (ctx, box) => paintWatercolour(ctx, box), radius: CARD_MAP_RADIUS, frameWidth: 0 });

/**
 * The share card's paper (19 Dec 2026, the user's redesign): the site's cream, a little warmer
 * towards its edges as old paper, in a fine gold double edge with rounded corners, as the site's
 * cards have (no poster-red frame).
 */
export function drawCardPaper(ctx, layout) {
  const { width, height } = layout;
  ctx.fillStyle = A.paper;
  ctx.fillRect(0, 0, width, height);
  ctx.save();
  ctx.translate(width / 2, height / 2);
  ctx.scale(1, height / width);
  const shade = ctx.createRadialGradient(0, 0, width * 0.3, 0, 0, width * 0.8);
  shade.addColorStop(0, withAlpha(A.paperShade, 0));
  shade.addColorStop(1, A.paperShade);
  ctx.fillStyle = shade;
  ctx.fillRect(-width, -width, width * 2, width * 2);
  ctx.restore();
  ctx.strokeStyle = A.gold;
  ctx.lineWidth = 3;
  roundedRectPath(ctx, 34, 34, width - 68, height - 68, 44);
  ctx.stroke();
  ctx.lineWidth = 1.5;
  roundedRectPath(ctx, 46, 46, width - 92, height - 92, 34);
  ctx.stroke();
}

/** The share card's kicker (spaced gold capitals), its title in navy, and a short gold rule under it. */
export function drawCardHeading(ctx, layout, kicker, title) {
  const middle = layout.width / 2;
  if (kicker) {
    ctx.fillStyle = A.goldInk;
    if ('letterSpacing' in ctx) ctx.letterSpacing = '6px';
    fittedText(ctx, String(kicker).toUpperCase(), { x: middle, y: layout.kickerY, width: layout.width - 200, max: 28, min: 18, family: 'Gelasio', weight: '700' });
    if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
  }
  ctx.fillStyle = A.navy;
  fittedText(ctx, title, { x: middle, y: layout.titleY, width: layout.width - 180, max: 80, min: 40, family: 'Gelasio', weight: '700' });
  ctx.fillStyle = A.gold;
  ctx.fillRect(middle - 70, layout.ruleY, 140, 3);
}

/**
 * Up to three numbers evenly across the card from `top` (CARD_STATS_HEIGHT tall), each big in
 * navy with its name in spaced capitals under it, a fine gold line between each: the share card's,
 * and the year's stories' and the travel videos' cards. `max`: the figures' largest size. Gelasio's
 * figures are old style (3, 4, 5, 7 and 9 dip below the line), so the name sits clear of a dip.
 */
export function drawCardStats(ctx, { layout, top, stats, max = 116 }) {
  const column = (layout.width - 160) / Math.max(1, stats.length);
  stats.forEach((stat, i) => {
    const x = 80 + column * i + column / 2;
    if (i) {
      ctx.fillStyle = A.gold;
      ctx.fillRect(80 + column * i - 1, top + 18, 2, CARD_STATS_HEIGHT - 30);
    }
    const value = typeof stat.value === 'number' ? stat.value.toLocaleString('en-GB') : String(stat.value);
    ctx.fillStyle = A.navy;
    fittedText(ctx, value, { x, y: top + 100, width: column - 40, max, min: 48, family: 'Gelasio', weight: '700' });
    ctx.fillStyle = A.muted;
    if ('letterSpacing' in ctx) ctx.letterSpacing = '3px';
    fittedLabel(ctx, String(stat.label).toUpperCase(), { x, y: top + 156, width: column - 30, max: 24, min: 16, family: 'Gelasio', weight: '700' });
    if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
  });
}

/** The site's address at the share card's foot: spaced gold lettering, nothing round it. */
export function drawCardSite(ctx, layout) {
  ctx.fillStyle = A.goldInk;
  if ('letterSpacing' in ctx) ctx.letterSpacing = '3px';
  fittedText(ctx, DISPLAY_BUSINESS_URL, { x: layout.width / 2, y: layout.siteLineY, width: layout.width - 200, max: 32, min: 22, family: 'Gelasio', weight: '700' });
  if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
}

/**
 * A photo for a card (`url`: its display copy), fetched afresh with CORS as the postcards' are
 * (a cached copy an <img> took without CORS would taint the canvas), or null when it can't be.
 */
export async function loadCardPhoto(url) {
  if (!url || typeof createImageBitmap !== 'function') return null;
  try {
    const { photoAsBlob } = await import('@/utils/postcards/uploadPostcardPicture');
    // A public file (a One Shot's photo) under its canvas mark, as the postcards fetch theirs
    return await createImageBitmap(await photoAsBlob(forCanvas(url)));
  } catch {
    return null;
  }
}

// How dark a photo print's shadow is
const PRINT_SHADOW_ALPHA = 0.28;
// The room under a print for its credit's line
const PHOTO_CREDIT_ROOM = 44;

/**
 * A photo as a print where the map goes: in a white border with a soft shadow, cropped to fill
 * its box as CSS's `cover` does, `height` tall (a close-up's most height, unless the card has
 * less room). -> its height in pixels
 */
export function drawCardPhoto(ctx, { layout, top, picture, height: printHeight = layout.closeUpMax }) {
  const box = { x: 90, y: top, width: layout.width - 180, height: printHeight };
  const border = 18;
  const frame = [box.x - border, box.y - border, box.width + border * 2, box.height + border * 2];
  // The shadow, faint (the colours are plain hex), then the border over it at full strength
  ctx.save();
  ctx.globalAlpha = PRINT_SHADOW_ALPHA;
  ctx.shadowColor = C.printShadow;
  ctx.shadowBlur = 24;
  ctx.shadowOffsetY = 8;
  ctx.fillStyle = C.print;
  ctx.fillRect(...frame);
  ctx.restore();
  ctx.fillStyle = C.print;
  ctx.fillRect(...frame);
  const width = picture.naturalWidth || picture.width;
  const height = picture.naturalHeight || picture.height;
  const scale = Math.max(box.width / width, box.height / height);
  ctx.save();
  ctx.beginPath();
  ctx.rect(box.x, box.y, box.width, box.height);
  ctx.clip();
  ctx.drawImage(picture, box.x + (box.width - width * scale) / 2, box.y + (box.height - height * scale) / 2, width * scale, height * scale);
  ctx.restore();
  return box.height + border;
}

/** A canvas as a PNG blob. */
export function canvasPng(canvas) {
  return new Promise((resolve, reject) =>
    canvas.toBlob((blob) => (blob ? resolve(blob) : reject(new Error('The picture couldn’t be made.'))), 'image/png'),
  );
}

/**
 * The card as a PNG blob. `title` (the map's name, or "2026 in travel"), `kicker` (a small
 * line above it), `highlight` (place codes to colour in), `stats` ([{ value, label }], at
 * most three, drawn big under the map), `splitUk` (the UK as its four nations, as the map
 * shows it), `colours` (a map design's country colours, or null). `medal` (bronze, silver or
 * gold: a country collection's card) draws that medal where the map goes, and `badge`
 * (`{ icon, short }`: a badge's card) its sticker. `note` (a sentence: what a badge is for) is
 * drawn under the numbers on a card with no places to name. `mapView`: 'world' (the whole
 * world), or 'fit' (the places close up: a country's own map, or the world cropped round
 * them; the world when they're spread far apart). `format`: 'post' (1080 × 1350) or 'story'
 * (1080 × 1920, its words clear of the top and bottom bands: cardLayout). `photo` (a photo's
 * display copy: a bucket list item ticked off) is drawn as a print where the map goes, the
 * places still named under it; the map when it can't be fetched. `photoCredit` ("Photo: <author>,
 * <licence>": a Life's One Shot's Commons photo, whose licence asks for it, 19 Dec 2026) is drawn
 * small under the print, only when the photo is.
 */
export async function drawShareCard({
  title,
  kicker = '',
  highlight = [],
  stats = [],
  splitUk = false,
  colours = null,
  medal = null,
  badge = null,
  note = '',
  mapView = 'world',
  format = 'post',
  photo = null,
  photoCredit = '',
}) {
  const layout = cardLayout(format);
  const [, shownMap, picture, medalPicture] = await Promise.all([
    loadFonts(),
    medal || badge ? WORLD_VIEW : cardMap(highlight, mapView, { splitUk }),
    photo && !medal && !badge ? loadCardPhoto(photo) : null,
    medal ? loadMedalPicture(medal) : null,
  ]);
  const { canvas, ctx } = cardCanvas(layout);
  const marked = new Set(highlight);
  const ownColours = cleanCountryColours(colours);
  const width = layout.width;

  drawCardPaper(ctx, layout);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  const middle = width / 2;
  drawCardHeading(ctx, layout, kicker, title);

  // What goes where the map goes: a medal, a badge's sticker, a photo, or the map (a close-up as
  // tall as its places' shape asks, within limits), and how tall it is
  const withAntarctica = marked.has('AQ') || marked.has('XS');
  const story = layout.id === 'story';
  let photoHeight = layout.closeUpMax;
  let pictureHeight;
  if (medal) pictureHeight = story ? CARD_MEDAL_HEIGHT.story : CARD_MEDAL_HEIGHT.post;
  else if (badge) pictureHeight = layout.badgeBoxHeight;
  else if (picture) pictureHeight = photoHeight + 36 + (photoCredit ? PHOTO_CREDIT_ROOM : 0);
  else pictureHeight = cardMapBox({ layout, top: 0, shownMap, marked }).height;

  // Up to three big numbers, then the places' names (or a badge's note): the picture, the numbers
  // and the names together in the middle of the room between the title's rule and the site
  const shown = stats.slice(0, 3);
  const roomTop = layout.contentTop;
  const room = layout.contentBottom - roomTop;
  const statsHeight = shown.length ? CARD_STATS_HEIGHT : 0;
  ctx.font = font(28, 'Gelasio', 'italic 400');
  const names = namesOf(marked);
  const roomForLines = Math.max(1, Math.floor((room - pictureHeight - CARD_GAP - statsHeight - 24) / 40));
  const lines = names.length
    ? nameLines(ctx, names, width - 200, roomForLines)
    : note
      ? textLines(ctx, note, width - 200, Math.min(3, roomForLines))
      : [];
  const linesHeight = lines.length ? 24 + lines.length * 40 : 0;
  const below = statsHeight || linesHeight;
  let blockHeight = pictureHeight + (below ? CARD_GAP : 0) + statsHeight + linesHeight;
  // A print at its full height, its credit, the numbers and a line of names are more than a
  // post has room for (22 Dec 2026: a One Shot's place was written over the site's address):
  // the print gives up what's over
  if (picture && blockHeight > room) {
    photoHeight -= blockHeight - room;
    pictureHeight -= blockHeight - room;
    blockHeight = room;
  }
  // The room left over shared evenly: over the picture, between it and the numbers, and under
  // them (a story's tall room otherwise left wide bands round a block in its middle)
  const spare = Math.max(0, room - blockHeight);
  const gap = below ? spare / 3 : spare / 2;
  const top = roomTop + gap;

  if (medal || badge) {
    const box = { x: 70, y: top, width: width - 140, height: pictureHeight };
    if (medal) drawMedal(ctx, { box, picture: medalPicture });
    else drawBadgeSticker(ctx, { box, badge });
  } else if (picture) {
    drawCardPhoto(ctx, { layout, top: top + 18, picture, height: photoHeight });
    if (photoCredit) {
      ctx.fillStyle = A.muted;
      fittedText(ctx, photoCredit, { x: middle, y: top + photoHeight + 36 + PHOTO_CREDIT_ROOM - 8, width: width - 180, max: 22, min: 16, family: 'Gelasio', weight: '400' });
    }
  } else {
    drawCardMap(ctx, { layout, top, shownMap, marked, splitUk, colours: ownColours, look: CARD_MAP_LOOK });
  }

  const statsTop = top + pictureHeight + CARD_GAP + (below ? gap : 0);
  drawCardStats(ctx, { layout, top: statsTop, stats: shown, max: withAntarctica ? 100 : 116 });

  ctx.fillStyle = A.muted;
  ctx.font = font(28, 'Gelasio', 'italic 400');
  const linesTop = statsTop + statsHeight + 24;
  lines.forEach((text, i) => ctx.fillText(text, middle, linesTop + 28 + i * 40));

  drawCardSite(ctx, layout);
  return canvasPng(canvas);
}
