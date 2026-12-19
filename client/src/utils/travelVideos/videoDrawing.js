// What the three travel videos draw alike (job 8): their frame, easing, the star pressed on a
// place, a string drawn along its curve, the corner mark, a picture filling a box, and the end
// card with the totals and the site's address. Every frame is 1080 × 1920, its words clear of a
// story's top and bottom bands (the share card's story layout), where TikTok, Reels and Shorts
// put their buttons and captions. Their cards are the share card's new look (19 Dec 2026, the
// user's wish: "update them all"): cream paper in a fine gold edge, the kicker in gold capitals,
// the title in navy Gelasio over a gold rule, the site's address in gold at the foot.
import { SHARE_CARD_ATLAS as A, TRAVEL_VIDEO_COLOURS as V } from '@/utils/constants/brandColours';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { cardLayout, drawCardHeading, drawCardPaper, drawCardSite, fittedText, font } from '@/utils/shareCard/drawShareCard';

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
 * below the apps' top band, light with a shadow over a photo (`onPhoto`), else in the card's gold.
 */
export function drawCornerMark(ctx, { onPhoto = false, layout = VIDEO_LAYOUT } = {}) {
  ctx.save();
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';
  ctx.font = font(30, 'Gelasio', '700');
  if ('letterSpacing' in ctx) ctx.letterSpacing = '2px';
  if (onPhoto) {
    ctx.shadowColor = V.shadow;
    ctx.shadowBlur = 8;
    ctx.fillStyle = V.light;
  } else {
    ctx.fillStyle = A.goldInk;
  }
  ctx.fillText(DISPLAY_BUSINESS_URL, 84, layout.clearTop + 60);
  if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
  ctx.restore();
}

/** "Map your own travels at", in italics over the site's address at a card's foot. */
export function drawInvite(ctx, layout = VIDEO_LAYOUT) {
  ctx.fillStyle = A.muted;
  fittedText(ctx, 'Map your own travels at', { x: layout.width / 2, y: layout.siteLineY - 62, width: layout.width - 200, max: 36, min: 22, family: 'Gelasio', weight: 'italic 400' });
}

// An end card's number: the figure's height with its name under it (clear of the figures that
// dip below the line: Gelasio's are old style), and the gap between two
const NUMBER_HEIGHT = 320;
const NUMBER_GAP = 60;

/**
 * The end card every video ends on, in the share card's look: its paper, a kicker, a title, up to
 * two big numbers one under the other with their names in capitals and a gold rule between, a
 * line under them, all in the middle of the room, and "Map your own travels at" over the site's
 * address. `p` (0 to 1) fades it in over what was there.
 */
export function drawEndCard(ctx, { kicker, title, numbers = [], line = '', p = 1, layout = VIDEO_LAYOUT }) {
  ctx.save();
  ctx.globalAlpha = p;
  drawCardPaper(ctx, layout);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  drawCardHeading(ctx, layout, kicker, title);
  const middle = layout.width / 2;
  const shown = numbers.slice(0, 2);
  const height = shown.length * NUMBER_HEIGHT + Math.max(0, shown.length - 1) * NUMBER_GAP + (line ? 90 : 0);
  const roomBottom = layout.siteLineY - 140;
  let y = layout.contentTop + Math.max(0, (roomBottom - layout.contentTop - height) / 2);
  shown.forEach((number, i) => {
    if (i) {
      ctx.fillStyle = A.gold;
      ctx.fillRect(middle - 70, y - NUMBER_GAP / 2 - 1, 140, 3);
    }
    ctx.fillStyle = A.navy;
    const value = typeof number.value === 'number' ? number.value.toLocaleString('en-GB') : String(number.value);
    fittedText(ctx, value, { x: middle, y: y + 200, width: layout.width - 200, max: 220, min: 90, family: 'Gelasio', weight: '700' });
    ctx.fillStyle = A.muted;
    if ('letterSpacing' in ctx) ctx.letterSpacing = '5px';
    fittedText(ctx, String(number.label).toUpperCase(), { x: middle, y: y + 300, width: layout.width - 200, max: 40, min: 22, family: 'Gelasio', weight: '700' });
    if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
    y += NUMBER_HEIGHT + NUMBER_GAP;
  });
  if (line) {
    ctx.fillStyle = A.goldInk;
    // About 80 under the last number's name (the loop moved `y` a number and a gap past it)
    fittedText(ctx, line, { x: middle, y: shown.length ? y - 2 : y + 60, width: layout.width - 200, max: 40, min: 24, family: 'Gelasio', weight: 'italic 400' });
  }
  drawInvite(ctx, layout);
  drawCardSite(ctx, layout);
  ctx.restore();
}

/** The word for a count: "country" for one, else "countries". */
export const word = (n, one, many) => (n === 1 ? one : many);
