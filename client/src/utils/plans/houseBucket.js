// How the bucket list's advert (components/plans/HouseBucketFill.jsx) fills its box (docs/adverts/
// PLACEMENTS.md sections 3 and 4; 31 Dec 2026, the user's wishes: each set of adverts in its own
// look, "i cant have every set the same", and every advert fitting "any size the advert will appear
// in"). The box picks the layout as every filled advert's does (utils/plans/houseFit.js `fillFrame`):
// a column, a row, a strip or one list item (slim). The sample list is its picture: up to
// BUCKET_LIST_ROWS rows, fewer while they don't fit, none when even the fewest don't.

// The parts each layout leaves out, in turn, while the words don't fit: the postmark (a column's,
// whose corner squeezes the title), the points, the kicker, then the line of what it is. The hook,
// the button and (but for a slim one) the list's rows as long as they fit stay. A slim one, one
// list item, leaves out its "Someday" stamp first.
export const BUCKET_DROPS = Object.freeze({
  column: Object.freeze(['postmark', 'points', 'kicker', 'info']),
  row: Object.freeze(['points', 'kicker', 'info']),
  strip: Object.freeze(['kicker', 'info']),
  slim: Object.freeze(['stamp', 'kicker', 'info']),
});

/** Whether `part` shows in `layout` after `level` parts have been left out. */
export function bucketShows(layout, level, part) {
  const drops = BUCKET_DROPS[layout] ?? [];
  const at = drops.indexOf(part);
  return at < 0 || at >= level;
}

// The sample list's rows: at most this many (a row's, whose list is bigger, BUCKET_LIST_ROWS_WIDE),
// one fewer while they don't fit down to two, so a list reads as a list (one done, one to do); then
// parts are left out to keep two (BUCKET_LIST_OVER), then one row, then none
export const BUCKET_LIST_ROWS = 3;
export const BUCKET_LIST_ROWS_WIDE = 4;
export const bucketListRows = (layout) => (layout === 'row' ? BUCKET_LIST_ROWS_WIDE : BUCKET_LIST_ROWS);

// How many parts a layout leaves out to keep the list's two rows before it shows one: the list is
// the advert's picture, worth more than the points and the kicker, not the line of what it is
// (BUCKET_DROPS' order)
export const BUCKET_LIST_OVER = Object.freeze({ column: 3, row: 2, strip: 1, slim: 0 });

/**
 * What to do when the list's `rows` don't fit at `level` in `layout`: `'row'` one row fewer, `'part'`
 * leave out the next part, `'list'` leave out the list.
 */
export function bucketListShrink(layout, rows, level) {
  if (rows > 2) return 'row';
  if (level < BUCKET_LIST_OVER[layout]) return 'part';
  return rows > 1 ? 'row' : 'list';
}

/** The narrowest the list may be, in CSS pixels at `scale` (narrower, a row's words run to three lines). */
export const bucketListMinWidth = (scale) => Math.max(180, Math.round(260 * scale));

/**
 * The "Travel bucket list" postmark's width in CSS pixels for a box `width` wide at `scale` in
 * `layout`, or 0 where it has no room: a column's top corner from 400 wide (narrower, the title
 * beside it squeezed to a word a line), a row's over its list; none in a strip or a slim one.
 */
export function bucketPostmarkWidth(layout, width, scale) {
  if (layout === 'column') return width >= 400 ? Math.round(Math.min(width * 0.28, 190 * scale)) : 0;
  if (layout === 'row') return Math.round(Math.min(width * 0.2, 210 * scale));
  return 0;
}
