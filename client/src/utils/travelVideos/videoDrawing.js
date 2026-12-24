// What the three travel videos draw alike (job 8): their frame, easing, a picture filling a box
// with a slow pan and zoom, and the frames each draws once and keeps. Every frame is 1080 × 1920,
// the share card's story layout. Since 24 Dec 2026 their frames are the share cards' ticket
// (utils/pictures/ticketPictures.js), its words clear of a story's top and bottom bands, where
// TikTok, Reels and Shorts put their buttons and captions.
import { cardLayout } from '@/utils/shareCard/drawShareCard';

/** A video frame's layout: the share card's story (1080 × 1920, its clear bands). */
export const VIDEO_LAYOUT = cardLayout('story');

/** Easing: fast then settling (0 to 1). */
export const easeOut = (p) => 1 - (1 - p) ** 3;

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

/** The word for a count: "country" for one, else "countries". */
export const word = (n, one, many) => (n === 1 ? one : many);

/** How a photo slide moves, `p` (0 to 1) of the way: zooming in or out by turns, drifting one way or the other. */
export function panAndZoom(index, p) {
  const inward = index % 2 === 0;
  return {
    zoom: inward ? 1.04 + 0.1 * p : 1.14 - 0.1 * p,
    panX: (index % 4 < 2 ? 1 : -1) * (p * 2 - 1) * 0.6,
    panY: (index % 3 === 0 ? -1 : 1) * (p * 2 - 1) * 0.3,
  };
}

/**
 * Frames drawn once and kept while they're wanted, the `limit` latest (a video's frames are full
 * size: never every one of them): `frame(key)` draws its picture with `make(key)` the first time.
 */
export function frameStore(make, limit = 3) {
  const kept = new Map();
  return (key) => {
    if (kept.has(key)) {
      const canvas = kept.get(key);
      kept.delete(key);
      kept.set(key, canvas);
      return canvas;
    }
    const canvas = make(key);
    kept.set(key, canvas);
    if (kept.size > limit) kept.delete(kept.keys().next().value);
    return canvas;
  };
}
