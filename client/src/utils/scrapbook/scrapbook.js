// The scrapbook's cards (15 Dec 2026, the user's wishes, with six photos of real
// scrapbooks: "fine quality card pages", "more personal and designed a bit more fun. with some
// random art work, stuck in images, well laid out infomation areas"): which card each sight's
// page is, and what's drawn and stuck on it, picked from its landmark's id so a page looks the
// same at every visit. Pure; the art is components/scrapbook/art/, the looks styles/scrapbook.css.
// Utils
import { hashOf } from '@/utils/passport/passportBook';

/**
 * The cards: kraft with polaroids and a clipped note card, black card written on in white pen,
 * ivory with photo corners and a luggage tag, and a vintage postcard collage with roses.
 */
export const SCRAPBOOK_PAPERS = Object.freeze(['kraft', 'chalk', 'corners', 'postcard']);

// Washi tape, in its colours and patterns (styles/scrapbook.css .scrap-tape)
export const TAPE_TONES = Object.freeze(['mint', 'blush', 'mustard', 'sky', 'lilac']);
export const TAPE_PATTERNS = Object.freeze(['stripes', 'dots', 'grid', 'plain', 'gingham']);

// The pen doodles each card may have: one in a corner of the card, one by the model
const DOODLES = Object.freeze({
  kraft: { corner: ['sprig', 'branch', 'sun'], model: ['plane', 'sparkles', 'balloon'] },
  chalk: { corner: ['butterfly', 'sparkles', 'heart'], model: ['plane', 'sparkles', 'sun'] },
  corners: { corner: ['balloon', 'compass', 'camera', 'mountains'], model: ['sparkles', 'plane'] },
  postcard: { corner: ['compass', 'plane', 'butterfly'], model: ['sparkles', 'heart'] },
});

// The stickers by the place and dates (dot stickers, a gold star, hearts, a paper flower)
const STICKERS = Object.freeze({
  kraft: ['dots', 'star', 'flower'],
  chalk: ['hearts', 'star', 'dots'],
  corners: ['flower', 'star', 'dots'],
  postcard: ['hearts', 'flower', 'star'],
});

const pick = (id, key, list) => list[hashOf(`${key}:${id}`) % list.length];

/** A tilt for a piece stuck on a page, between −`most` and `most` degrees, the same every visit. */
export const artTilt = (id, key, most = 3) => ((hashOf(`tilt:${key}:${id}`) % 201) / 100 - 1) * most;

/**
 * What a sight's card has drawn and stuck on it: `corner` and `model`, its two doodles; `tape`
 * and `tape2`, two strips of washi tape (`{ tone, pattern }`); `sticker`, the stickers by its
 * dates; `dots`, the dot stickers' colours.
 */
export function scrapArt(id, paper) {
  const doodles = DOODLES[paper] || DOODLES.kraft;
  const tone = pick(id, 'tape', TAPE_TONES);
  const tone2 = TAPE_TONES[(TAPE_TONES.indexOf(tone) + 1 + (hashOf(`tape2:${id}`) % (TAPE_TONES.length - 1))) % TAPE_TONES.length];
  return {
    corner: pick(id, 'corner', doodles.corner),
    model: pick(id, 'model', doodles.model),
    tape: { tone, pattern: pick(id, 'pattern', TAPE_PATTERNS) },
    tape2: { tone: tone2, pattern: pick(id, 'pattern2', TAPE_PATTERNS) },
    sticker: pick(id, 'sticker', STICKERS[paper] || STICKERS.kraft),
    dots: [0, 1, 2].map((i) => TAPE_TONES[(hashOf(`dot:${i}:${id}`) % TAPE_TONES.length)]),
  };
}

// The little things round a page's edges, each book its own (25 Dec 2026, the user's wish: "all the
// pages need more of this fluff. not moving anything just adding more little things that look
// pretty around the pages"): pen doodles drawn on the paper and stickers stuck on it, and how many
// more go in its empty places. The rose collage's as the user passed it ("Book 1: Rose collage is
// perfect dont change it"); the others then had "probably 20% too many" and "too random", so each
// keeps to one theme, fewer of them: the journal's nature and travel, the black album's night
// sky, the keepsake's old maps and tickets.
const FLUFF = Object.freeze({
  kraft: {
    pen: ['sprig', 'branch', 'daisy', 'sun', 'cloud', 'birds', 'plane', 'route', 'swirl', 'butterfly', 'mountains'],
    stickers: ['flower', 'leafy', 'star', 'sunny'],
    fillers: 5,
  },
  chalk: {
    pen: ['moon', 'stars', 'sparkles', 'swirl', 'heart', 'butterfly', 'birds', 'cloud', 'route', 'plane'],
    stickers: ['star', 'crescent', 'hearts'],
    fillers: 5,
  },
  corners: {
    pen: ['compass', 'globe', 'ticket', 'camera', 'mountains', 'waves', 'sprig', 'route', 'balloon', 'envelope', 'pin', 'plane', 'birds'],
    stickers: ['star', 'leafy', 'flower'],
    fillers: 5,
  },
  postcard: {
    pen: ['heart', 'butterfly', 'swirl', 'birds', 'daisy', 'plane', 'waves', 'route', 'stars', 'balloon', 'shell', 'umbrella', 'sailboat', 'pin', 'envelope', 'key'],
    stickers: ['hearts', 'flower', 'bow', 'rainbow', 'puff', 'cherries', 'lemon', 'sunny', 'star', 'crescent'],
    fillers: 8,
  },
});

/** Where they go round a page (its margins: along the top, down the outer edge, along the bottom), and what goes in each. */
export const FLUFF_SPOTS = Object.freeze([
  ['top-a', 'pen'],
  ['top-b', 'sticker'],
  ['top-c', 'pen'],
  ['end-a', 'pen'],
  ['end-b', 'sticker'],
  ['bottom-a', 'pen'],
  ['bottom-b', 'sticker'],
  ['bottom-c', 'pen'],
]);

// A list in an order of its own for each page
const shuffled = (id, key, list) =>
  list
    .map((name) => [hashOf(`${key}:${name}:${id}`), name])
    .sort((a, b) => a[0] - b[0])
    .map(([, name]) => name);

// A page's pens and stickers, each list in an order of its own, none of `skip`
function fluffKit(id, paper, skip) {
  const kit = FLUFF[paper] || FLUFF.kraft;
  return {
    pens: shuffled(id, 'fluff-pen', kit.pen.filter((name) => !skip.includes(name))),
    stickers: shuffled(id, 'fluff-sticker', kit.stickers.filter((name) => !skip.includes(name))),
    fillers: kit.fillers,
  };
}

/**
 * What's drawn and stuck round a page's edges: a `{ spot, kind, name, tilt }` for each of
 * FLUFF_SPOTS, `name` a doodle (components/scrapbook/art/doodleArt.js), none twice on a page and
 * none of `skip` (what the page has drawn on it already), the same every visit.
 */
export function pageFluff(id, paper, skip = []) {
  const { pens, stickers } = fluffKit(id, paper, skip);
  let pen = 0;
  let sticker = 0;
  return FLUFF_SPOTS.map(([spot, kind]) => ({
    spot,
    kind,
    name: kind === 'pen' ? pens[pen++ % pens.length] : stickers[sticker++ % stickers.length],
    tilt: artTilt(id, `fluff-${spot}`, 14),
  }));
}

// What goes in the empty places inside a page, in the order they're tried
const FILLER_KINDS = Object.freeze(['pen', 'sticker', 'pen', 'pen', 'sticker', 'pen', 'sticker', 'pen']);

/**
 * What's drawn and stuck in a page's empty places, once they're found (utils/scrapbook/fluffPlaces.js):
 * a `{ kind, name, tilt }` each, as many as its book has (FLUFF), carrying on from pageFluff's lists
 * so nothing is on a page twice (fewer when a list runs out).
 */
export function fluffFillers(id, paper, skip = []) {
  const { pens, stickers, fillers } = fluffKit(id, paper, skip);
  let pen = FLUFF_SPOTS.filter(([, kind]) => kind === 'pen').length;
  let sticker = FLUFF_SPOTS.length - pen;
  return FILLER_KINDS.slice(0, fillers).map((kind, i) => ({
    kind,
    name: kind === 'pen' ? pens[pen++] : stickers[sticker++],
    tilt: artTilt(id, `filler-${i}`, 16),
  })).filter(({ name }) => name);
}
