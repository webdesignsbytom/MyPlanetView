// The box our own advert takes in a photo gallery (docs/adverts/PLACEMENTS.md section 3, "How each
// is worked out"; the user's sizes, 29 Dec 2026). Always whole rows of photos, so it ends where a
// row ends, and never the whole gallery ("i dont like the ads blocking out the entire gallery"):
// - a country's (`country`): the full row, two rows of photos tall, three in a narrow panel (a
//   tablet held upright: "add another row");
// - a trip's (`trip`): half the row, four rows tall, photos beside it ("make it 4 rows"); three of
//   four photos on a tablet held upright ("this can be one col wider");
// - the photo album's (`album`): half the row, as many rows as the album shows, at most a trip's
//   height; the full row, four rows (about square), where it's three photos across;
// - on a phone: the full row, the rows nearest half the screen (a trip's one more);
// - on a phone on its side: the full row as tall as the part of the gallery you can see (a Strip
//   advert, "big enough to fit on screen"); the album none ("no advert on sideways phone gallery if
//   it really wont fit").
// A phone is a screen under 768 wide or 500 tall (the CSS's `phone:`), on its side under 500 tall.

export const HOUSE_SLOT_KINDS = Object.freeze(['country', 'trip', 'album']);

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
