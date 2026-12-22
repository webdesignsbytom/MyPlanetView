// Which picture of the Earth the home page's globe loads (audit 2, 22 Dec 2026): it used to be
// one 4096 × 2048 JPEG of 2.1 MB on every device, phones on mobile data included. Now a WebP
// copy as wide as the globe needs: its width wraps once round the globe, so it needs about the
// globe's circumference in canvas pixels, and the smaller copy is enough while each of its
// pixels covers at most 1.5 of the canvas's. Both are powers of two, as utils/home/planet.js
// needs. The hand-coloured 4096 × 2048 source is WorkTop/Design Files/MyPlanetView/home-globe/earth.jpg.
import earth1024 from '@/assets/home/earth-1024.webp';
import earth2048 from '@/assets/home/earth-2048.webp';

export const GLOBE_TEXTURES = [
  { width: 1024, src: earth1024 },
  { width: 2048, src: earth2048 },
];

// How far a texture pixel may be stretched before the bigger copy is worth its download
const MAX_STRETCH = 1.5;

/**
 * The globe's radius in canvas pixels for a stage `width` × `height` (CSS pixels) on a screen of
 * `pixelRatio`: the sums utils/home/planet.js draws with.
 */
export function globeRadius({ width, height, pixelRatio = 1 }) {
  const ratio = Math.min(pixelRatio || 1, 1.45, 1250 / Math.max(1, width));
  return Math.min(height * ratio * 0.47, width * ratio * 0.62);
}

/** The texture for a stage of that size: the smallest copy sharp enough, else the largest. */
export function globeTextureFor(stage) {
  const circumference = 2 * Math.PI * globeRadius(stage);
  const fits = GLOBE_TEXTURES.find((texture) => circumference / texture.width <= MAX_STRETCH);
  return (fits ?? GLOBE_TEXTURES[GLOBE_TEXTURES.length - 1]).src;
}
