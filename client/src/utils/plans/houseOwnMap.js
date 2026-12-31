// "Make a map like this of your own", our advert drawn as the map itself, filling any box
// (components/plans/HouseOwnMapFill.jsx; 31 Dec 2026, the user's wish: each set of adverts in its
// own look): the example map it draws, where the map sits in the room the words leave it, and the
// parts it leaves out where they don't fit.

// The map's box in map units (utils/map/projection.js), from Greenland's north to Cape Horn: the
// home page's world pictures' (scripts/generate-home-world.mjs VIEW_BOX), which the advert draws
export const OWN_MAP_VIEW = Object.freeze({ x: 0, y: 10, width: 2000, height: 840 });
export const OWN_MAP_ASPECT = OWN_MAP_VIEW.width / OWN_MAP_VIEW.height;

// The example map's countries been to: the home page's coloured ones (scripts/
// generate-home-world.mjs HOME_VISITED), in the seven groups its pictures colour (world-visit-N.svg
// takes --map-visit-N; the sixth has none), each with its pin (utils/map/countries.js pinX, pinY; a
// test keeps them in step), where the map puts its star
export const OWN_MAP_VISITED = Object.freeze([
  Object.freeze({ code: 'EG', x: 1150.3, y: 331.8 }),
  Object.freeze({ code: 'AU', x: 1724.7, y: 665.4 }),
  Object.freeze({ code: 'PE', x: 566.5, y: 560.7 }),
  Object.freeze({ code: 'FR', x: 998.1, y: 203.5 }),
  Object.freeze({ code: 'IN', x: 1426.6, y: 355 }),
  Object.freeze({ code: 'MA', x: 940.1, y: 310.3 }),
  Object.freeze({ code: 'JP', x: 1714.4, y: 270.7 }),
  Object.freeze({ code: 'SR', x: 669.7, y: 475.4 }),
  Object.freeze({ code: 'IT', x: 1049.3, y: 223.3 }),
  Object.freeze({ code: 'CL', x: 606.5, y: 717.1 }),
  Object.freeze({ code: 'MM', x: 1522.7, y: 367.1 }),
  Object.freeze({ code: 'DO', x: 593.2, y: 380.6 }),
  Object.freeze({ code: 'NI', x: 507.9, y: 419.3 }),
  Object.freeze({ code: 'TH', x: 1553, y: 405.5 }),
  Object.freeze({ code: 'GH', x: 979.4, y: 450.9 }),
  Object.freeze({ code: 'CR', x: 511.3, y: 437.8 }),
  Object.freeze({ code: 'AO', x: 1084.9, y: 580.7 }),
]);
/** The groups the home page's pictures colour, by their colour's number (--map-visit-N). */
export const OWN_MAP_GROUPS = Object.freeze([1, 2, 3, 4, 5, 7]);

// Travel photos kept on it: three of the advert photos (assets/houseCards/photos/), each beside
// its own country, out on the sea (map units), tilted a little as photos dropped on a desk: Mont
// Saint-Michel off France, Aït Benhaddou off Morocco, the pyramids of Giza by Egypt
export const OWN_MAP_PHOTOS = Object.freeze([
  Object.freeze({ id: '250', code: 'FR', x: 905, y: 168, tilt: -6 }),
  Object.freeze({ id: '504', code: 'MA', x: 862, y: 318, tilt: 4 }),
  Object.freeze({ id: '818', code: 'EG', x: 1222, y: 392, tilt: -3 }),
]);

/**
 * Where the map sits for a room (`{ left, top, width, height }`, in the advert's own pixels): its
 * box, `{ left, top, width, height }`, in the same pixels. Always the whole world, as big as the
 * room takes it, at most `widest` across (an upright box's map may run from edge to edge of the
 * box, past the room's padding), in the room's middle.
 */
export function ownMapPlace(room, widest = room.width) {
  const width = Math.max(0, Math.min(room.height * OWN_MAP_ASPECT, widest));
  const height = width / OWN_MAP_ASPECT;
  return {
    left: Math.round(room.left + (room.width - width) / 2),
    top: Math.round(room.top + (room.height - height) / 2),
    width: Math.round(width),
    height: Math.round(height),
  };
}

/** A point on the map (map units) as fractions of its box, for a mark's place on it. */
export const ownMapSpot = ({ x, y }) => ({ x: (x - OWN_MAP_VIEW.x) / OWN_MAP_VIEW.width, y: (y - OWN_MAP_VIEW.y) / OWN_MAP_VIEW.height });

/** The visited stars' size on a map drawn `width` pixels across (about the map page's at world view), or 0 where they'd be too small to read. */
export function ownMapStarSize(width) {
  return width >= 400 ? Math.round(Math.min(18, Math.max(8, width * 0.014))) : 0;
}

/** A photo's width on a map drawn `width` pixels across, or 0 where it'd be too small to see. */
export function ownMapPhotoWidth(width) {
  const size = Math.min(96, width * 0.075);
  return size >= 40 ? Math.round(size) : 0;
}

/**
 * The parts each layout leaves out, in turn, while the words don't fit, or while the map's room
 * would be too small to see: the home page's lines of what the site does first, then the small
 * title over the hook, then the line of what it is. The hook and the button always stay, and the
 * map, the advert's ground.
 */
export const OWN_MAP_DROPS = Object.freeze({
  column: Object.freeze(['points', 'kicker', 'info']),
  row: Object.freeze(['points', 'kicker', 'info']),
  strip: Object.freeze(['kicker', 'info']),
  slim: Object.freeze(['kicker', 'info']),
});

/** Whether `part` shows in `layout` after `level` parts have been left out. */
export function ownMapShows(layout, level, part) {
  const at = (OWN_MAP_DROPS[layout] ?? []).indexOf(part);
  return at < 0 || at >= level;
}

/** The smallest the map may be drawn, its height in CSS pixels, at `scale`, before parts are left out for its room: in a slim one, as tall as its row takes it. */
export const ownMapRoomMin = (scale, layout = null) => (layout === 'slim' ? 36 : Math.max(56, Math.round(90 * scale)));

/**
 * The sea under the advert, a CSS background for its ground: the map page's sea round the map,
 * deepening away from it where the words are (its mid blue past the map's edge, its deep blue at
 * the box's far edge), as an atlas's ocean does away from the coasts, so the words written on it
 * read. `place` is the map's box; `layout` sets where the words lie from it: over and under it in
 * a column, under it in a row, beside it in a strip or a slim one.
 */
export function ownMapSea(place, layout) {
  const px = (value) => `${Math.round(value)}px`;
  if (layout === 'strip' || layout === 'slim') {
    const edge = place.left + place.width;
    return `linear-gradient(to right, var(--map-sea) ${px(edge - place.width * 0.3)}, var(--map-sea-mid) ${px(edge + place.height * 0.15)}, var(--map-sea-deep))`;
  }
  const foot = place.top + place.height;
  const under = `var(--map-sea) ${px(foot - place.height * 0.35)}, var(--map-sea-mid) ${px(foot + place.height * 0.2)}, var(--map-sea-deep)`;
  if (layout === 'row') return `linear-gradient(to bottom, ${under})`;
  return `linear-gradient(to bottom, var(--map-sea-deep), var(--map-sea-mid) ${px(place.top - place.height * 0.2)}, var(--map-sea) ${px(place.top + place.height * 0.35)}, ${under})`;
}
