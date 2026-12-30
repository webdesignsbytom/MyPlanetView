// How our own advert fills a box of any size (docs/adverts/PLACEMENTS.md sections 3 and 4; 29 Dec
// 2026, the user's wish: "the first part of every design. is that they need to be able to fit in
// any size the advert will appear in"). The box decides the layout, from its shape:
// - 'strip': at least twice as wide as tall (every box on a phone on its side): the picture, the
//   words and a stub with the button in one row;
// - 'row': wider than tall (a computer's and a sideways tablet's galleries, viewers, slideshow,
//   year in travel; the album's cards on a computer): the words and button on the left, the
//   picture on the right, the stub's numbers along the foot;
// - 'column': everything else (phones and upright tablets, the trip's tall gallery box, the small
//   cards): the words at the top, the picture taking the room left, the button, the stub's numbers;
// - 'slim': one list item (the photo album as a list; the user, 30 Dec 2026: "one as wide and tall as
//   a list item"), a box at most SLIM_MAX_HEIGHT tall and three times as wide: drawn like the list's
//   rows, the picture in a stub on the left, the words, the stub's numbers, the button in a stub.
// Its lettering scales with the box (`scale`, the CSS's --fill-s, 1 at the layout's own size), never
// below what reads. When the words still don't fit, the advert leaves parts out, least needed first
// (FILL_DROPS); the picture, which takes only the room left, goes when it would be smaller than a stamp.

export const FILL_LAYOUTS = Object.freeze(['column', 'row', 'strip', 'slim']);

// The size each layout is drawn at with --fill-s 1
const BASE = Object.freeze({ column: [560, 760], row: [980, 560], strip: [860, 300], slim: [1000, 90] });
// The tallest box drawn as one list item (the list's rows: 90 on a computer, 122 on a tablet held upright)
export const SLIM_MAX_HEIGHT = 150;
export const FILL_MIN_SCALE = 0.62;
export const FILL_MAX_SCALE = 1.6;

/** The layout and scale for a box `width` × `height` (CSS pixels), or null before it's measured. */
export function fillFrame(width, height) {
  if (!(width > 0 && height > 0)) return null;
  const ratio = width / height;
  const layout = height <= SLIM_MAX_HEIGHT && ratio >= 3 ? 'slim' : ratio >= 2 ? 'strip' : ratio >= 1.3 ? 'row' : 'column';
  const [baseWidth, baseHeight] = BASE[layout];
  const scale = Math.min(FILL_MAX_SCALE, Math.max(FILL_MIN_SCALE, Math.min(width / baseWidth, height / baseHeight)));
  return { layout, scale: Math.round(scale * 100) / 100 };
}

// The parts each layout leaves out, in turn, while the words don't fit: the points first, the
// kicker, the barcode's row, the line of what it is, then the stub's numbers. The hook and the
// button always stay. (The stub's numbers stack, one under another, before they go for want of width.)
export const FILL_DROPS = Object.freeze({
  column: Object.freeze(['points', 'kicker', 'corner', 'info', 'stats']),
  row: Object.freeze(['points', 'kicker', 'corner', 'info', 'stats']),
  strip: Object.freeze(['kicker', 'stats', 'info']),
  slim: Object.freeze(['kicker', 'stats', 'info']),
});

/** Whether `part` shows in `layout` after `level` parts have been left out. */
export function fillShows(layout, level, part) {
  const drops = FILL_DROPS[layout] ?? [];
  const at = drops.indexOf(part);
  return at < 0 || at >= level;
}

/** The smallest the picture may be, in CSS pixels, at `scale`: a stamp's size; in a slim one's stub, a list photo's. */
export const fillPictureMin = (scale, layout = null) => (layout === 'slim' ? 56 : Math.max(72, Math.round(110 * scale)));
