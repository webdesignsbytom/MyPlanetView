// What the three travel videos draw alike (job 8): their frame, easing, the star pressed on a
// place, a string drawn along its curve, the corner mark, a picture filling a box, and the end
// card with the totals and the site's address. Every frame is 1080 × 1920, its words clear of a
// story's top and bottom bands (the share card's story layout), where TikTok, Reels and Shorts
// put their buttons and captions.
import { SHARE_CARD_COLOURS as C, TRAVEL_VIDEO_COLOURS as V } from '@/utils/constants/brandColours';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { cardLayout, drawCardFrame, drawKicker, drawSiteStrip, drawTitle, fittedText, font } from '@/utils/shareCard/drawShareCard';

/** A video frame's layout: the share card's story (1080 × 1920, its clear bands). */
export const VIDEO_LAYOUT = cardLayout('story');

/** Easing: fast then settling (0 to 1). */
export const easeOut = (p) => 1 - (1 - p) ** 3;
/** Easing that overshoots a little and settles back, as a stamp pressed down. */
export const easeOutBack = (p) => {
  const c = 1.7;
  return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2;
};

/** A five-pointed star round (cx, cy), its points `r` out. */
export function starPath(ctx, cx, cy, r) {
  ctx.beginPath();
  for (let i = 0; i < 10; i++) {
    const angle = -Math.PI / 2 + (i * Math.PI) / 5;
    const radius = i % 2 ? r * 0.45 : r;
    const x = cx + Math.cos(angle) * radius;
    const y = cy + Math.sin(angle) * radius;
    if (i) ctx.lineTo(x, y);
    else ctx.moveTo(x, y);
  }
  ctx.closePath();
}

// How long a star takes to be pressed on, and its ring to spread
export const STAR_PRESS_SECONDS = 0.35;
const RING_SECONDS = 0.4;

/**
 * The gold star pressed on a place `p` (0 to 1) of the way: coming down from above, big and
 * faint, landing at its size with a little bounce, then a ring spreading from it.
 */
export function drawPressedStar(ctx, { x, y, r, p, after = 0 }) {
  if (p <= 0) return;
  const size = r * (1 + 1.6 * (1 - easeOutBack(Math.min(1, p))));
  ctx.save();
  ctx.globalAlpha = Math.min(1, p * 2.5);
  starPath(ctx, x, y, size);
  ctx.fillStyle = V.star;
  ctx.fill();
  ctx.lineJoin = 'round';
  ctx.lineWidth = Math.max(2, r * 0.18);
  ctx.strokeStyle = V.starEdge;
  ctx.stroke();
  starPath(ctx, x - size * 0.12, y - size * 0.14, size * 0.35);
  ctx.fillStyle = V.starShine;
  ctx.fill();
  // The ring, once it has landed
  if (p >= 1 && after < RING_SECONDS) {
    const q = after / RING_SECONDS;
    ctx.globalAlpha = 1 - q;
    ctx.beginPath();
    ctx.arc(x, y, r * (1.2 + 1.8 * easeOut(q)), 0, Math.PI * 2);
    ctx.lineWidth = 3;
    ctx.strokeStyle = V.star;
    ctx.stroke();
  }
  ctx.restore();
}

/**
 * A string hanging from `a` to `b` (canvas points), as the map hangs them (a curve below the
 * straight line, sagging 12% of its length, at most `maxSag`), drawn `p` of the way along.
 */
export function drawStringPart(ctx, { a, b, p, colour = V.string, width = 4, maxSag = 60 }) {
  if (p <= 0) return;
  const sag = Math.min(Math.hypot(b.x - a.x, b.y - a.y) * 0.12, maxSag);
  const c = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 + sag };
  const t = Math.min(1, p);
  // The curve cut at t (de Casteljau): its first part's control point and end
  const c1 = { x: a.x + (c.x - a.x) * t, y: a.y + (c.y - a.y) * t };
  const c2 = { x: c.x + (b.x - c.x) * t, y: c.y + (b.y - c.y) * t };
  const end = { x: c1.x + (c2.x - c1.x) * t, y: c1.y + (c2.y - c1.y) * t };
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(a.x, a.y);
  ctx.quadraticCurveTo(c1.x, c1.y, end.x, end.y);
  ctx.lineCap = 'round';
  ctx.lineWidth = width;
  ctx.strokeStyle = colour;
  ctx.stroke();
  ctx.restore();
}

/**
 * `picture` filling `box` as CSS's `cover` does, `zoom` times bigger (1 or more) and moved
 * `panX`, `panY` (−1 to 1) of the room the zoom leaves: a photo's slow pan and zoom.
 */
export function drawPictureCover(ctx, picture, box, { zoom = 1, panX = 0, panY = 0 } = {}) {
  const width = picture?.naturalWidth || picture?.width;
  const height = picture?.naturalHeight || picture?.height;
  if (!width || !height) return false;
  const scale = Math.max(box.width / width, box.height / height) * zoom;
  const drawnWidth = width * scale;
  const drawnHeight = height * scale;
  const x = box.x + (box.width - drawnWidth) / 2 + ((drawnWidth - box.width) / 2) * panX;
  const y = box.y + (box.height - drawnHeight) / 2 + ((drawnHeight - box.height) / 2) * panY;
  ctx.drawImage(picture, x, y, drawnWidth, drawnHeight);
  return true;
}

/**
 * The site's small mark in a corner (every plan's videos carry it): its address at the top left,
 * below the apps' top band, light with a shadow over a photo (`onPhoto`), else in the card's ink.
 */
export function drawCornerMark(ctx, { onPhoto = false, layout = VIDEO_LAYOUT } = {}) {
  ctx.save();
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';
  ctx.font = font(30, 'Poppins', '600');
  if (onPhoto) {
    ctx.shadowColor = V.shadow;
    ctx.shadowBlur = 8;
    ctx.fillStyle = V.light;
  } else {
    ctx.fillStyle = C.brown;
  }
  ctx.fillText(DISPLAY_BUSINESS_URL, 84, layout.clearTop + 60);
  ctx.restore();
}

/**
 * The end card every video ends on: the poster frame and paper, a kicker, a title, up to two big
 * numbers with their words, a line under them, and the site's address in its strip, with "Map your
 * own travels at" over it. `p` (0 to 1) fades it in over what was there.
 */
export function drawEndCard(ctx, { kicker, title, numbers = [], line = '', p = 1, layout = VIDEO_LAYOUT }) {
  ctx.save();
  ctx.globalAlpha = p;
  drawCardFrame(ctx, layout);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  drawKicker(ctx, layout, kicker);
  drawTitle(ctx, layout, title);
  const middle = layout.width / 2;
  const shown = numbers.slice(0, 2);
  shown.forEach((number, i) => {
    const y = 760 + i * 330;
    ctx.fillStyle = C.title;
    const value = typeof number.value === 'number' ? number.value.toLocaleString('en-GB') : String(number.value);
    fittedText(ctx, value, { x: middle, y, width: layout.width - 200, max: 230, min: 90, family: 'TravelFont' });
    ctx.fillStyle = C.ink;
    fittedText(ctx, number.label, { x: middle, y: y + 80, width: layout.width - 200, max: 52, min: 28, family: 'Poppins', weight: '600' });
  });
  if (line) {
    ctx.fillStyle = C.brown;
    fittedText(ctx, line, { x: middle, y: 760 + shown.length * 330 - 40, width: layout.width - 200, max: 40, min: 24, family: 'Poppins', weight: '500' });
  }
  ctx.fillStyle = C.brown;
  fittedText(ctx, 'Map your own travels at', { x: middle, y: layout.stripTop - 40, width: layout.width - 200, max: 40, min: 24, family: 'Poppins', weight: '500' });
  drawSiteStrip(ctx, layout);
  ctx.restore();
}

/** The word for a count: "country" for one, else "countries". */
export const word = (n, one, many) => (n === 1 ? one : many);
