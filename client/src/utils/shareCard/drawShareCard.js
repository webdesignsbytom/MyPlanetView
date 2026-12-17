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
import { COUNTRIES, COUNTRY_BY_CODE } from '@/utils/map/countries';
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import { UK_NATION_SHAPES } from '@/utils/map/ukNationShapes';
import { REGION_PARENT } from '@/utils/map/regionPlaces';
import { isAntarctic, isPole } from '@/utils/map/specialPlaces';
import { pastelNumberFor } from '@/utils/map/visitStatus';
import { cleanCountryColours } from '@/utils/map/mapDesign';
import { SHARE_CARD_COLOURS as C } from '@/utils/constants/brandColours';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { loadCountryMap } from '@/utils/map/countryMapGeo';
import { MAP_BOTTOM_NO_ANTARCTICA, MAP_BOTTOM_WITH_ANTARCTICA, MAP_TOP, MAP_WIDTH, WORLD_VIEW, cardMapView } from './cardMapView';
import { loadCropDetail } from './cropDetail';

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
  return {
    ...shape,
    kickerY: story ? shape.clearTop + 80 : 124,
    titleY: story ? shape.clearTop + 170 : 214,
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
  { box, highlight, splitUk, colours, withAntarctica, view = null, detail = null, palette = C, seaPicture = null, edgeWidth = 0.8, dotRadius = 5, frameWidth = 3 },
) {
  const bottom = withAntarctica ? MAP_BOTTOM_WITH_ANTARCTICA : MAP_BOTTOM_NO_ANTARCTICA;
  const { scale, x, y } = mapTransform({ box, view });
  ctx.save();
  ctx.beginPath();
  ctx.rect(box.x, box.y, box.width, box.height);
  ctx.clip();
  ctx.fillStyle = palette.sea;
  ctx.fillRect(box.x, box.y, box.width, box.height);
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

  ctx.strokeStyle = palette.brown;
  ctx.lineWidth = frameWidth;
  ctx.strokeRect(box.x, box.y, box.width, box.height);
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
export function drawCountryMap(ctx, { box, geo, palette = C, edgeWidth = 1.2, frameWidth = 3 }) {
  const [vx, vy, vw, vh] = geo.view;
  const scale = Math.min(box.width / (vw * 1.12), box.height / (vh * 1.12));
  ctx.save();
  ctx.beginPath();
  ctx.rect(box.x, box.y, box.width, box.height);
  ctx.clip();
  ctx.fillStyle = palette.sea;
  ctx.fillRect(box.x, box.y, box.width, box.height);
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

  ctx.strokeStyle = palette.brown;
  ctx.lineWidth = frameWidth;
  ctx.strokeRect(box.x, box.y, box.width, box.height);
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

// A five-pointed star's corners round (cx, cy), the outer ones `r` out
function starPath(ctx, cx, cy, r) {
  ctx.beginPath();
  for (let i = 0; i < 10; i++) {
    const angle = -Math.PI / 2 + (i * Math.PI) / 5;
    const radius = i % 2 ? r * 0.42 : r;
    const x = cx + Math.cos(angle) * radius;
    const y = cy + Math.sin(angle) * radius;
    if (i) ctx.lineTo(x, y);
    else ctx.moveTo(x, y);
  }
  ctx.closePath();
}

/**
 * A country collection's medal (24 Nov 2026), standing in `box` where a card's map goes: a
 * ribbon of two red straps from the top, then the disc in its metal (`tier`: bronze, silver
 * or gold), with its rim, an inner ring, a star and the metal's name.
 */
export function drawMedal(ctx, { box, tier }) {
  const metal = C.medals[tier] || C.medals.gold;
  const cx = box.x + box.width / 2;
  const r = Math.min(box.height * 0.42, box.width * 0.32);
  const cy = box.y + box.height - r - 12;
  const top = box.y;
  const strap = r * 0.42;
  // The straps, crossing to the disc's top
  [
    [cx - r * 0.95, cx - r * 0.95 + strap, cx + r * 0.25, cx + r * 0.25 - strap, C.ribbon[0]],
    [cx + r * 0.95, cx + r * 0.95 - strap, cx - r * 0.25, cx - r * 0.25 + strap, C.ribbon[1]],
  ].forEach(([x1, x2, x3, x4, colour]) => {
    ctx.fillStyle = colour;
    ctx.beginPath();
    ctx.moveTo(x1, top);
    ctx.lineTo(x2, top);
    ctx.lineTo(x3, cy - r * 0.55);
    ctx.lineTo(x4, cy - r * 0.55);
    ctx.closePath();
    ctx.fill();
  });
  // The disc, its rim and an inner ring
  ctx.fillStyle = metal.face;
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = metal.rim;
  ctx.lineWidth = r * 0.09;
  ctx.stroke();
  ctx.lineWidth = r * 0.025;
  ctx.beginPath();
  ctx.arc(cx, cy, r * 0.8, 0, Math.PI * 2);
  ctx.stroke();
  // The star, and the metal's name under it
  ctx.fillStyle = metal.rim;
  starPath(ctx, cx, cy - r * 0.14, r * 0.38);
  ctx.fill();
  fittedText(ctx, String(tier).toUpperCase(), { x: cx, y: cy + r * 0.56, width: r * 1.2, max: Math.round(r * 0.3), min: 18, family: 'TravelFont' });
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

/** The poster frame, the paper on it and its dashed line, over the whole card. */
export function drawCardFrame(ctx, layout) {
  const { width, height } = layout;
  ctx.fillStyle = C.frame;
  ctx.fillRect(0, 0, width, height);
  ctx.fillStyle = C.paper;
  ctx.fillRect(32, 32, width - 64, height - 64);
  ctx.strokeStyle = C.brown;
  ctx.lineWidth = 3;
  ctx.setLineDash([12, 8]);
  ctx.strokeRect(50, 50, width - 100, height - 100);
  ctx.setLineDash([]);
}

/** The small line over the title, spaced capitals (centred: the card's `textAlign`). */
export function drawKicker(ctx, layout, text) {
  if (!text) return;
  ctx.fillStyle = C.brown;
  if ('letterSpacing' in ctx) ctx.letterSpacing = '6px';
  fittedText(ctx, String(text).toUpperCase(), { x: layout.width / 2, y: layout.kickerY, width: layout.width - 180, max: KICKER_SIZE, min: 20, family: 'Poppins', weight: '600' });
  if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
}

/** The card's title, big. */
export function drawTitle(ctx, layout, text) {
  ctx.fillStyle = C.title;
  fittedText(ctx, text, { x: layout.width / 2, y: layout.titleY, width: layout.width - 160, max: TITLE_SIZE, min: 44, family: 'TravelFont' });
}

/** The site's address in its strip at the foot. */
export function drawSiteStrip(ctx, layout) {
  const { width, stripTop, stripHeight } = layout;
  ctx.fillStyle = C.strip;
  ctx.fillRect(50, stripTop, width - 100, stripHeight);
  ctx.fillStyle = C.brown;
  ctx.fillRect(50, stripTop, width - 100, 3);
  ctx.fillStyle = C.ink;
  fittedText(ctx, DISPLAY_BUSINESS_URL, { x: width / 2, y: layout.siteY, width: width - 180, max: SITE_SIZE, min: 24, family: 'Poppins', weight: '600' });
}

/**
 * A card's map (`shownMap`: cardMap's) in a box from `top`, as wide as the card's room: the
 * world (Antarctica only when it's one of the places), or a close-up as tall as its places'
 * shape asks, between `layout`'s limits. -> the map's height in pixels
 */
export function drawCardMap(ctx, { layout, top, shownMap, marked, splitUk = false, colours = {} }) {
  const withAntarctica = marked.has('AQ') || marked.has('XS');
  const box = { x: 70, y: top, width: layout.width - 140, height: 0 };
  box.height = ((withAntarctica ? MAP_BOTTOM_WITH_ANTARCTICA : MAP_BOTTOM_NO_ANTARCTICA) - MAP_TOP) * (box.width / MAP_WIDTH);
  if (shownMap.kind === 'crop') box.height = clamp((box.width * shownMap.view[3]) / shownMap.view[2], layout.closeUpMin, layout.closeUpMax);
  if (shownMap.kind === 'country') {
    box.height = clamp((box.width * shownMap.geo.view[3]) / shownMap.geo.view[2], layout.closeUpMin, layout.closeUpMax);
    return drawCountryMap(ctx, { box, geo: shownMap.geo });
  }
  const crop = shownMap.kind === 'crop';
  return drawMap(ctx, { box, highlight: marked, splitUk, colours, withAntarctica, view: crop ? shownMap.view : null, detail: crop ? shownMap.detail : null });
}

/**
 * A photo for a card (`url`: its display copy), fetched afresh with CORS as the postcards' are
 * (a cached copy an <img> took without CORS would taint the canvas), or null when it can't be.
 */
export async function loadCardPhoto(url) {
  if (!url || typeof createImageBitmap !== 'function') return null;
  try {
    const { photoAsBlob } = await import('@/utils/postcards/uploadPostcardPicture');
    return await createImageBitmap(await photoAsBlob(url));
  } catch {
    return null;
  }
}

// How dark a photo print's shadow is
const PRINT_SHADOW_ALPHA = 0.28;

/**
 * A photo as a print where the map goes: in a white border with a soft shadow, cropped to fill
 * its box as CSS's `cover` does, a close-up's most height tall. -> its height in pixels
 */
export function drawCardPhoto(ctx, { layout, top, picture }) {
  const box = { x: 90, y: top, width: layout.width - 180, height: layout.closeUpMax };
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
 * places still named under it; the map when it can't be fetched.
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
}) {
  const layout = cardLayout(format);
  const [, shownMap, picture] = await Promise.all([
    loadFonts(),
    medal || badge ? WORLD_VIEW : cardMap(highlight, mapView, { splitUk }),
    photo && !medal && !badge ? loadCardPhoto(photo) : null,
  ]);
  const { canvas, ctx } = cardCanvas(layout);
  const marked = new Set(highlight);
  const ownColours = cleanCountryColours(colours);
  const width = layout.width;

  drawCardFrame(ctx, layout);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  const middle = width / 2;
  drawKicker(ctx, layout, kicker);
  drawTitle(ctx, layout, title);

  // The map, Antarctica only when it's one of the places; a close-up as tall as its places'
  // shape asks, within limits; or a medal or a badge's sticker in a box of their own
  const withAntarctica = marked.has('AQ') || marked.has('XS');
  let mapHeight;
  if (medal || badge) {
    const box = { x: 70, y: layout.mapTop, width: width - 140, height: 0 };
    box.height = badge ? layout.badgeBoxHeight : ((withAntarctica ? MAP_BOTTOM_WITH_ANTARCTICA : MAP_BOTTOM_NO_ANTARCTICA) - MAP_TOP) * (box.width / MAP_WIDTH);
    if (medal) drawMedal(ctx, { box, tier: medal });
    else drawBadgeSticker(ctx, { box, badge });
    mapHeight = box.height;
  } else if (picture) {
    mapHeight = drawCardPhoto(ctx, { layout, top: layout.mapTop + 18, picture }) + 18;
  } else {
    mapHeight = drawCardMap(ctx, { layout, top: layout.mapTop, shownMap, marked, splitUk, colours: ownColours });
  }

  // Up to three big numbers, evenly across, then the places' names: together, centred in
  // the room between the map and the foot
  const shown = stats.slice(0, 3);
  const roomTop = layout.mapTop + mapHeight + 30;
  const roomBottom = layout.roomBottom;
  const statsHeight = shown.length ? 190 : 0;
  ctx.font = font(28, 'Poppins', '500');
  const names = namesOf(marked);
  const roomForLines = Math.max(1, Math.floor((roomBottom - roomTop - statsHeight - 20) / 40));
  const lines = names.length
    ? nameLines(ctx, names, width - 180, roomForLines)
    : note
      ? textLines(ctx, note, width - 180, Math.min(3, roomForLines))
      : [];
  const blockHeight = statsHeight + (lines.length ? 20 + lines.length * 40 : 0);
  const blockTop = roomTop + Math.max(0, (roomBottom - roomTop - blockHeight) / 2);

  const column = (width - 140) / Math.max(1, shown.length);
  shown.forEach((stat, i) => {
    const x = 70 + column * i + column / 2;
    const value = typeof stat.value === 'number' ? stat.value.toLocaleString('en-GB') : String(stat.value);
    ctx.fillStyle = C.title;
    fittedText(ctx, value, { x, y: blockTop + 110, width: column - 30, max: withAntarctica ? 110 : 130, min: 50, family: 'TravelFont' });
    ctx.fillStyle = C.ink;
    fittedText(ctx, stat.label, { x, y: blockTop + 165, width: column - 20, max: 34, min: 22, family: 'Poppins', weight: '600' });
  });

  ctx.fillStyle = C.brown;
  ctx.font = font(28, 'Poppins', '500');
  lines.forEach((text, i) => ctx.fillText(text, middle, blockTop + statsHeight + 20 + 28 + i * 40));

  // The site, at the foot
  drawSiteStrip(ctx, layout);
  return canvasPng(canvas);
}
