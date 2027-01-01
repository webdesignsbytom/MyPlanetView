// The Strings panel's picture (19 Dec 2026, the user's design: "a image of a map with a few
// strings across it inside the panel on the left hand side", and "it doesnt need to be a image
// of my strings it just needs to be a good looking image of a few countries joined by strings"):
// a fixed few places down Europe and Africa tied in a chain, framed in the picture's own shape.
// Pure, so it's tested without drawing.
import { MAP_WIDTH } from './projection';
import { pinOf } from './mapStrings';
import { clamp } from '../functions/numbers.js';

// The places joined, and the strings between them: a journey from Iceland to the Cape, with a
// turn to Morocco, tall enough to fill a column beside the panel's controls
const PAIRS = [
  ['IS', 'GB'],
  ['GB', 'FR'],
  ['FR', 'ES'],
  ['ES', 'MA'],
  ['FR', 'IT'],
  ['IT', 'GR'],
  ['GR', 'EG'],
  ['EG', 'KE'],
  ['KE', 'ZA'],
];
/** The picture's strings, `[{ id, from, to }]` (MapStrings draws them in a kind's colours). */
export const PICTURE_STRINGS = Object.freeze(PAIRS.map(([from, to]) => Object.freeze({ id: `picture-${from}-${to}`, from, to })));
/** The places they join, each once, lit in the picture. */
export const PICTURE_PLACES = Object.freeze([...new Set(PAIRS.flat())]);

// The world from Greenland's north to Cape Horn (the share dialog's picture's)
const WORLD = Object.freeze({ x: 0, y: 10, width: MAP_WIDTH, height: 840 });
// Room round the pins, as a share of their spread, and the closest the picture goes, in map units
export const PICTURE_PAD = 0.15;
export const PICTURE_MIN_SPAN = Object.freeze({ width: 360, height: 200 });

const round = (n) => Math.round(n * 10) / 10;

// Along one side: `size` kept inside the world's `from`…`from + room` where it fits, else
// centred on it (a picture wider than the world has sea at its sides)
function placeAlong(centre, size, from, room) {
  if (size >= room) return from + (room - size) / 2;
  return clamp(centre - size / 2, from, from + room - size);
}

/**
 * The picture's box in map units, `{ x, y, width, height }`: every pin (`[{ x, y }]`) in view
 * with room round them (PICTURE_PAD, at least PICTURE_MIN_SPAN), then widened or heightened to
 * the picture's `aspect` (its width over its height), kept on the world. Never taller than the
 * world, which would show sea above the Arctic and below Cape Horn: such a picture fills its
 * height round where the pins are on average, any further out running off its sides. No pins,
 * the world's middle.
 */
export function stringsPictureBox(pins, aspect) {
  const shape = Number.isFinite(aspect) && aspect > 0 ? aspect : WORLD.width / WORLD.height;
  let centre = { x: WORLD.x + WORLD.width / 2, y: WORLD.y + WORLD.height / 2 };
  let width = WORLD.width;
  let height = WORLD.height;
  if (pins?.length) {
    const xs = pins.map((p) => p.x);
    const ys = pins.map((p) => p.y);
    const [left, right, top, bottom] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
    width = Math.max((right - left) * (1 + 2 * PICTURE_PAD), PICTURE_MIN_SPAN.width);
    height = Math.max((bottom - top) * (1 + 2 * PICTURE_PAD), PICTURE_MIN_SPAN.height);
    centre = { x: (left + right) / 2, y: (top + bottom) / 2 };
  }
  if (width / height < shape) width = height * shape;
  else height = width / shape;
  if (height > WORLD.height) {
    height = WORLD.height;
    width = height * shape;
    centre = { x: pins?.length ? pins.reduce((sum, p) => sum + p.x, 0) / pins.length : centre.x, y: WORLD.y + WORLD.height / 2 };
  }
  return {
    x: round(placeAlong(centre.x, width, WORLD.x, WORLD.width)),
    y: round(placeAlong(centre.y, height, WORLD.y, WORLD.height)),
    width: round(width),
    height: round(height),
  };
}

/** The picture's pins, for its box. */
export const picturePins = () => PICTURE_PLACES.map(pinOf);

/** A box as an SVG viewBox. */
export const viewBoxOf = (box) => `${box.x} ${box.y} ${box.width} ${box.height}`;
