// The close stamp's look (components/common/CloseStamp.jsx), shared by the buttons that sit
// beside it or among the map's stamps, so they read as one set (8 Dec 2026, the user's wish:
// the country ticket's "Open country", then a country map's "World map" and "Add a pin"): a
// round-ended button in a double ring of the stamp's colour, its fill and shadow. In the atlas
// look the tokens make it the navy fill with a gold ring and lettering; in the poster look,
// parchment in a red ring. Sizes are each button's own: a border of 3px (28px tall) or 4px (40px).

// The shape, the ring and how it answers a press
export const STAMP_SHAPE = 'rounded-full border-double border-poster-red shadow-paper transition hover:brightness-105 active:scale-95';

// Its fill and ink
export const STAMP_INK = 'bg-poster-paper text-poster-red';

// Pressed in (a button that's on, as "Add a pin" while it waits for the press): the ring's
// colour fills it, lettered in the ink made for it (a raw token: the theme has no colour of it)
export const STAMP_INK_PRESSED = 'bg-poster-red text-(--poster-red-ink)';

// A stamp with words: an icon and a label side by side, in the buttons' bold serif
export const STAMP_PILL = `grid grid-flow-col place-items-center gap-2 font-travel font-bold ${STAMP_SHAPE}`;
