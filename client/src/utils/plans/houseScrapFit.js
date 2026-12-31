// How our scrapbook advert fills a box of any size (components/plans/HouseScrapFill.jsx; 31 Dec
// 2026, the user's wish: every advert fits "any size the advert will appear in"). The layout and
// lettering's scale come from utils/plans/houseFit.js `fillFrame`, as every filling advert's do;
// these are the scrapbook page's own: the parts it leaves out while its words don't fit, the
// smallest its models may be, and where its models are stuck on.

// The parts each layout leaves out, in turn, while the words don't fit: the points first, the
// kicker's label, the typed facts, then what it is (and with it the note card). The hook and the
// button always stay. A strip has no points and no room for its facts beside the note's words: they go first.
export const SCRAP_DROPS = Object.freeze({
  column: Object.freeze(['points', 'kicker', 'facts', 'info']),
  row: Object.freeze(['points', 'kicker', 'facts', 'info']),
  strip: Object.freeze(['facts', 'kicker', 'info']),
  slim: Object.freeze(['kicker', 'info']),
});

// How many of those parts go before the models when there's too little room for them: the
// stickers are the scrapbook's look, worth more than its points, less than its information
export const PICTURE_OVER = Object.freeze({ column: 1, row: 1, strip: 0, slim: 0 });

/** Whether `part` shows in `layout` after `level` parts have been left out. */
export function scrapShows(layout, level, part) {
  const drops = SCRAP_DROPS[layout] ?? [];
  const at = drops.indexOf(part);
  return at < 0 || at >= level;
}

/** The smallest the models may be drawn (their tallest one's height, CSS pixels) at `scale`: in a slim one, a list photo's. */
export const scrapPictureMin = (scale, layout = null) => (layout === 'slim' ? 44 : Math.max(56, Math.round(96 * scale)));

// The two either side as tall as this of the middle one, and tucked this far under it (in the
// middle one's heights), as the scrapbook's cover sticks its three on
const SIDE = 0.62;
const TUCK = 0.14;

/**
 * Where each model goes in their group, as the scrapbook's cover sticks them on
 * (ScrapbookCover.jsx): the first in the middle, the biggest and in front, the second on its left
 * and the third on its right, smaller and tucked under it. `models` are `{ src, aspect }` (width
 * over height). -> `{ aspect, places }`, the group's width over its height and each one's left
 * and width as shares of the group's width.
 */
export function modelPlaces(models) {
  const [main, left, right] = models;
  const parts = [];
  let x = 0;
  if (left) {
    parts.push({ model: left, x, width: left.aspect * SIDE, height: SIDE, front: false });
    x += left.aspect * SIDE - TUCK;
  }
  parts.push({ model: main, x, width: main.aspect, height: 1, front: true });
  x += main.aspect;
  if (right) {
    x -= TUCK;
    parts.push({ model: right, x, width: right.aspect * SIDE, height: SIDE, front: false });
    x += right.aspect * SIDE;
  }
  return { aspect: x, places: parts.map((part) => ({ ...part, x: part.x / x, width: part.width / x })) };
}
