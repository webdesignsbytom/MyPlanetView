// How the passport advert (components/plans/HousePassportFill.jsx) fills a box of any size, drawn
// as a page of the passport book (31 Dec 2026, the user's wishes: every advert fits "any size the
// advert will appear in", and each set has its own look). The box's layout and scale are the
// ticket adverts' (utils/plans/houseFit.js `fillFrame`); what's here is the passport's own: the
// parts it leaves out, and how its stamps fill the room they're given.
import { stampLook } from '@/utils/passport/passportBook';
import { STAMP_GEOMETRY } from '@/utils/passport/stampShapes';
import { fillFrame } from './houseFit';

// The narrowest box drawn as an open spread, two pages either side of the fold (narrower, the
// pages would be too narrow for the words: one page, on its side)
export const SPREAD_MIN = 560;

/**
 * How the passport fills a box `width` × `height`: fillFrame's layout and scale, and its own shape:
 * - 'page': one page of the book (a column: phones, upright tablets, the small cards), as the book
 *   on a phone: its running head, the words, the stamps, the points, the button, its number;
 * - 'spread': the book open (a row), the words and button on the left-hand page, the stamps on the right;
 * - 'strip': the book open (a phone on its side), the words on the left, the stamps and button on the right;
 * - 'slim': the book open as one list item, no running head: the entry stamp and the hook on the
 *   left, what it is and the button on the right;
 * - 'leaf': one page on its side (a row or strip too narrow to open): the words and button, the stamps beside them;
 * - 'slimLeaf': one page as a list item too narrow to open: the entry stamp, the words, the button.
 * Null before the box is measured.
 */
export function passportFrame(width, height) {
  const frame = fillFrame(width, height);
  if (!frame) return null;
  const open = width >= SPREAD_MIN;
  const shape = frame.layout === 'column' ? 'page' : frame.layout === 'slim' ? (open ? 'slim' : 'slimLeaf') : !open ? 'leaf' : frame.layout === 'strip' ? 'strip' : 'spread';
  return { ...frame, shape };
}

// The parts each shape's faces leave out, in turn, while their words don't fit, least needed first
// (the hook and the button always stay): `words` the face with the hook, `side` an open book's
// other page where it has words or the button. The points first, then the status line ("Free on
// every plan"), the page number, the stamps, the line of what it is, and last the running head.
// The stamps also go when they'd be smaller than a stamp can be read (passportPictureMin).
export const PASSPORT_DROPS = Object.freeze({
  page: Object.freeze({ words: Object.freeze(['points', 'foot', 'note', 'picture', 'info', 'head']) }),
  leaf: Object.freeze({ words: Object.freeze(['points', 'note', 'foot', 'picture', 'info', 'head']) }),
  spread: Object.freeze({ words: Object.freeze(['points', 'note', 'foot', 'info']) }),
  strip: Object.freeze({ words: Object.freeze(['note', 'foot', 'info']), side: Object.freeze(['picture']) }),
  slim: Object.freeze({ words: Object.freeze(['note', 'picture']), side: Object.freeze(['info']) }),
  slimLeaf: Object.freeze({ words: Object.freeze(['note', 'info', 'picture']) }),
});

/** The smallest the stamps' room may be, in CSS pixels, at `scale`: an entry stamp still read; in a list item's row, less. */
export const passportPictureMin = (scale, layout = null) => (layout === 'slim' ? 44 : Math.max(64, Math.round(100 * scale)));

// The entry stamp's drawing (components/passport/EntryStamp.jsx), in its own units
const ENTRY = Object.freeze({ width: 280, height: 150 });
// A landmark's stamp drawn this much smaller than the entry stamp, unit for unit (the visa page's: 0.7)
const LANDMARK_SCALE = 0.7;
// The room between two stamps, in the entry stamp's units
const GAP = 14;
// A landmark stamp narrower than this (CSS pixels) can't be read: the entry stamp alone instead
const LANDMARK_MIN = 46;
// The most the stamps are drawn up, an entry stamp's unit to a CSS pixel
const MOST = 1.5;

/** The box a `width` × `height` drawing takes turned `degrees`. */
function turned(width, height, degrees) {
  const angle = (Math.abs(degrees) * Math.PI) / 180;
  return { width: width * Math.cos(angle) + height * Math.sin(angle), height: width * Math.sin(angle) + height * Math.cos(angle) };
}

// The ways the stamps are set out, as rows of the stamps' places (0 the entry stamp, then each
// landmark's): the entry stamp over the landmarks' row; over two, then one (a tall room); all in
// one row (a long, low one); the entry stamp alone
const ARRANGEMENTS = Object.freeze({
  stack: [[0], [1, 2, 3]],
  tall: [[0], [1, 2], [3]],
  row: [[0, 1, 2, 3]],
  entry: [[0]],
});

/** Each stamp's own size, unturned, and the box it takes turned, in the entry stamp's units. */
function stampSizes(countryCode, stamps) {
  const entryTilt = stampLook(`entry-${countryCode}`).tilt;
  const sizes = [{ kind: 'entry', key: `entry-${countryCode}`, width: ENTRY.width, height: ENTRY.height, ...boxOf(ENTRY.width, ENTRY.height, entryTilt) }];
  for (const stamp of stamps) {
    const { shape, tilt } = stampLook(stamp.landmarkId);
    const g = STAMP_GEOMETRY[shape];
    const width = g.width * LANDMARK_SCALE;
    const height = g.height * LANDMARK_SCALE;
    sizes.push({ kind: 'landmark', key: stamp.landmarkId, stamp, width, height, ...boxOf(width, height, tilt) });
  }
  return sizes;
}
const boxOf = (width, height, tilt) => {
  const box = turned(width, height, tilt);
  return { boxWidth: box.width, boxHeight: box.height };
};

/** The rows of `arrangement` set out: the whole's size and each stamp's middle, in the entry stamp's units. */
function setOut(rows, sizes) {
  const lines = rows.map((row) => {
    const items = row.map((at) => sizes[at]).filter(Boolean);
    return { items, width: items.reduce((sum, item) => sum + item.boxWidth, 0) + GAP * Math.max(0, items.length - 1), height: Math.max(0, ...items.map((item) => item.boxHeight)) };
  });
  const width = Math.max(...lines.map((line) => line.width));
  const height = lines.reduce((sum, line) => sum + line.height, 0) + GAP * (lines.length - 1);
  const placed = [];
  let top = 0;
  for (const line of lines) {
    let left = (width - line.width) / 2;
    for (const item of line.items) {
      placed.push({ ...item, middleX: left + item.boxWidth / 2, middleY: top + line.height / 2 });
      left += item.boxWidth + GAP;
    }
    top += line.height + GAP;
  }
  return { width, height, placed };
}

/**
 * The passport's stamps set out to fill a room `width` × `height` (CSS pixels), as big as it
 * takes: Japan's entry stamp (`countryCode`) and its landmarks' (`stamps`, LandmarkStamp's), each
 * turned as the book turns it (its id decides), the turned boxes kept inside the room. The way
 * that draws them biggest (the entry stamp over the landmarks, over two then one, or all in a
 * row); the entry stamp alone where the landmarks would be too small to read, or `entryOnly`.
 * -> `{ arrangement, width, height, stamps: [{ kind, key, stamp?, left, top, width }] }` (each
 * stamp's unturned box, in CSS pixels, from the whole's top left), or null with no room.
 */
export function passportStampsFit(width, height, countryCode, stamps = [], { entryOnly = false } = {}) {
  if (!(width > 0 && height > 0)) return null;
  const sizes = stampSizes(countryCode, stamps);
  const ways = entryOnly || !stamps.length ? ['entry'] : ['stack', 'tall', 'row'];
  let best = null;
  for (const way of ways) {
    const laid = setOut(ARRANGEMENTS[way], sizes);
    const unit = Math.min(MOST, width / laid.width, height / laid.height);
    if (!best || unit > best.unit) best = { way, laid, unit };
  }
  const smallest = Math.min(...sizes.slice(1).map((size) => size.width));
  if (best.way !== 'entry' && smallest * best.unit < LANDMARK_MIN) {
    const laid = setOut(ARRANGEMENTS.entry, sizes);
    best = { way: 'entry', laid, unit: Math.min(MOST, width / laid.width, height / laid.height) };
  }
  // A hair under the room, so a turned stamp's corner never pokes past it by a rounding
  const unit = best.unit * 0.98;
  const round = (value) => Math.round(value * unit * 10) / 10;
  return {
    arrangement: best.way,
    width: round(best.laid.width),
    height: round(best.laid.height),
    stamps: best.laid.placed.map((item) => ({
      kind: item.kind,
      key: item.key,
      stamp: item.stamp,
      left: round(item.middleX - item.width / 2),
      top: round(item.middleY - item.height / 2),
      width: round(item.width),
    })),
  };
}
