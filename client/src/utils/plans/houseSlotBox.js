// The box our own advert takes in a photo gallery (docs/adverts/PLACEMENTS.md section 3, "How each
// is worked out"; the user's sizes, 29 Dec 2026). Always whole rows of photos, so it ends where a
// row ends, and never the whole gallery ("i dont like the ads blocking out the entire gallery"):
// - a country's (`country`): the full row, two rows of photos tall, three in a narrow panel (a
//   tablet held upright: "add another row");
// - a trip's (`trip`): half the row, four rows tall, photos beside it ("make it 4 rows"); three of
//   four photos on a tablet held upright ("this can be one col wider");
// - the photo album's (`album`): half the row, as many rows as the album shows, at most a trip's
//   height; the full row, four rows (about square), where it's three photos across;
// - the photo album as a list (`list`): one list item, the list's full width and one row tall, on
//   every screen ("one as wide and tall as a list item", the user, 30 Dec 2026; a slim advert);
// - on a phone: the full row, the rows nearest half the screen (a trip's one more);
// - on a phone on its side: the full row as tall as the part of the gallery you can see (a Strip
//   advert, "big enough to fit on screen"); the album none ("no advert on sideways phone gallery if
//   it really wont fit").
// - the album's country and trip cards (`cards`): two cards wide, one tall ("lets have it 2 wide");
//   on a phone, or where the cards are one column (a tablet held upright), one wide, two tall ("i
//   like 2 rows"); none on a phone on its side.
// A phone is a screen under 768 wide or 500 tall (the CSS's `phone:`), on its side under 500 tall.

export const HOUSE_SLOT_KINDS = Object.freeze(['country', 'trip', 'album', 'list', 'cards']);

// The album's cards: an advert every this many cards after the first (the user, 29 Dec 2026)
export const CARD_ADVERT_EVERY = 12;

/**
 * Where the album's `count` country or trip cards, `cols` across, have our advert (`span` cards
 * wide): at the end of the second row, then every CARD_ADVERT_EVERY cards (the user, 29 Dec 2026),
 * as far as there are cards. A Map from how many cards come before a slot to its number.
 */
export function cardSlotsAfter({ count, cols, span }) {
  const after = new Map();
  if (!(cols > 0) || !(span > 0)) return after;
  for (let at = 2 * cols - span, slot = 0; at <= count; at += CARD_ADVERT_EVERY, slot += 1) after.set(at, slot);
  return after;
}

/**
 * Where a gallery puts its advert slots so each starts a row: one is due after every `every` photos
 * and goes at the end of the row that photo is in (`cols` across), or at the end of its part of the
 * gallery (`sizes`: the photos under each heading, in order; a part's end ends its last row). Its
 * row can't end otherwise where the rows aren't a multiple of `every` (the album's, as many columns
 * as fit) or a heading cuts in. The next is due `every` photos after a slot, not counting the photos
 * beside it (`besideOf(slot, index)`: how many fit beside the slot placed after photo `index`, where
 * our advert takes part of the row; the user, 29 Dec 2026, so adverts never come one under another),
 * nor across a heading, whose photos start a list of their own. A Map from a photo's place along
 * the whole gallery to the slots after it (their numbers, from 0); empty without `every`.
 */
export function slotsAtRowEnds({ sizes, every, cols = 0, besideOf = null }) {
  const after = new Map();
  if (!every) return after;
  let index = 0;
  let slot = 0;
  let counted = 0;
  let due = [];
  for (const size of sizes) {
    let skip = 0;
    for (let at = 0; at < size; at += 1, index += 1) {
      if (skip > 0) skip -= 1;
      else counted += 1;
      if (counted === every) {
        due.push(slot);
        slot += 1;
        counted = 0;
      }
      const rowEnd = !cols || (at + 1) % cols === 0 || at === size - 1;
      if (due.length && rowEnd) {
        after.set(index, due);
        skip = Math.max(0, (besideOf && besideOf(due[due.length - 1], index)) || 0);
        counted = 0;
        due = [];
      }
    }
  }
  return after;
}

/** How many photos fit beside our advert in `box` (houseSlotBox's, with the grid's `cols`): none where it takes the whole row. */
export const photosBeside = (box) => (box && !box.full && box.cols > box.span ? (box.cols - box.span) * box.rows : 0);

// A trip's box on a computer (four rows of its photos), the album's tallest
const TRIP_BOX_HEIGHT = 681;
// Room kept above and below a box sized to the screen
const SCREEN_ROOM = 16;

/**
 * The box for a gallery `kind` whose grid has `cols` columns, a row every `pitch` pixels (a photo's
 * height and the gap) and `gap` between rows, `listWidth` wide, on a `viewport` (`{ width, height }`),
 * `visibleHeight` of the gallery showing: `{ span, full, rows, height }` (columns, whether that's
 * the whole row, rows and pixels), or
 * null where it shows none (or before the grid can be measured).
 */
export function houseSlotBox({ kind, cols, pitch, gap = 0, listWidth = 0, viewport, visibleHeight = 0 }) {
  if (!HOUSE_SLOT_KINDS.includes(kind) || !(cols > 0) || !(pitch > 0) || !viewport) return null;
  const sideways = viewport.height < 500;
  const phone = viewport.width < 768 || sideways;
  const tall = (rows) => ({ rows, height: Math.round(rows * pitch - gap) });
  const box = (span, size) => ({ span, full: span >= cols, ...size });

  if (kind === 'list') return box(cols, tall(1));
  if (kind === 'cards') {
    if (sideways) return null;
    return phone || cols < 2 ? box(1, tall(2)) : box(2, tall(1));
  }
  if (sideways) {
    if (kind === 'album') return null;
    return box(cols, { rows: 1, height: Math.max(160, Math.floor(visibleHeight - SCREEN_ROOM)) });
  }
  if (phone) {
    const half = Math.max(1, Math.round(((viewport.height - 110) / 2 + gap) / pitch));
    return box(cols, tall(kind === 'trip' ? half + 1 : half));
  }
  if (kind === 'country') return box(cols, tall(listWidth < 400 ? 3 : 2));
  if (kind === 'trip') return box(cols === 4 ? 3 : Math.max(1, Math.floor(cols / 2)), tall(4));
  if (cols <= 3) return box(cols, tall(4));
  const shown = Math.floor((visibleHeight - SCREEN_ROOM + gap) / pitch);
  const most = Math.floor((TRIP_BOX_HEIGHT + gap) / pitch);
  return box(Math.floor(cols / 2), tall(Math.max(2, Math.min(shown, most))));
}
