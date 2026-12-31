// The photo spread adverts (components/plans/HouseSpreadFill.jsx; 31 Dec 2026, the user, of the
// map and trip adverts: "i hate these so much. try some new versions", showing the home page's top:
// "this screenshot i took looks amazing and would be a better ad"): the home page's photo spread
// (components/home/HomeHero.jsx), a map on a deckle-edged print with travel photos over its corners
// and stamps all round, beside the words.

// The spread's shape, the home page's (width over height)
export const SPREAD_ASPECT = 5 / 4;

// The parts each layout leaves out, in turn, while the words don't fit: the tickets first, then the
// line of what it is, the kicker and the swash. The hook and the button always stay.
export const SPREAD_DROPS = Object.freeze({
  column: Object.freeze(['tickets', 'info', 'kicker', 'swash']),
  row: Object.freeze(['tickets', 'info', 'kicker', 'swash']),
  strip: Object.freeze(['tickets', 'info', 'kicker', 'swash']),
  slim: Object.freeze(['tickets', 'info', 'kicker', 'swash']),
});

/** Whether `part` shows in `layout` after `level` parts have been left out (a strip never has the tickets, a slim one only the hook). */
export function spreadShows(layout, level, part) {
  if (layout === 'slim' && part !== 'hook') return false;
  if (layout === 'strip' && part === 'tickets') return false;
  const drops = SPREAD_DROPS[layout] ?? [];
  const at = drops.indexOf(part);
  return at < 0 || at >= level;
}

// The room the spread leaves round it for its stamps, which reach past its edges (a twentieth of it
// each side across, a twentieth top and bottom), as a part of the room
const SPREAD_MARGIN_X = 0.92;
const SPREAD_MARGIN_Y = 0.9;

/** The spread's size in its room (`width` × `height`, CSS pixels): as big as fits with its stamps' margin, in its shape; null with no room. */
export function spreadSize(width, height) {
  if (!(width > 0 && height > 0)) return null;
  const across = Math.min(width * SPREAD_MARGIN_X, height * SPREAD_MARGIN_Y * SPREAD_ASPECT);
  return { width: Math.round(across), height: Math.round(across / SPREAD_ASPECT) };
}

/** The smallest the spread may be across, in CSS pixels, at `scale`, before the words give up a part for it. */
export const spreadMinWidth = (scale, layout) => (layout === 'slim' ? 64 : Math.max(150, Math.round(240 * scale)));

/** A deckle print's white edge on a spread `width` pixels across: the home page's 14 pixels on its 640, never under 3. */
export const spreadEdge = (width) => Math.max(3, Math.round((width * 14) / 640));
