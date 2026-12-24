// The scrapbook page's scrapbook (15 Dec 2026, the user's wishes, with six photos of real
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

/**
 * Each sight's card in the order shown, `{ paper, flip }`: picked from its landmark's id, never
 * the same card as the page above it; `flip` mirrors the card's layout, so the same card can
 * come round the other way.
 */
export function scrapbookPapers(sights) {
  const out = [];
  for (const sight of sights) {
    const hash = hashOf(`paper:${sight.landmarkId}`);
    let paper = SCRAPBOOK_PAPERS[hash % SCRAPBOOK_PAPERS.length];
    const above = out[out.length - 1]?.paper;
    if (paper === above) paper = SCRAPBOOK_PAPERS[(SCRAPBOOK_PAPERS.indexOf(paper) + 1 + ((hash >>> 8) % (SCRAPBOOK_PAPERS.length - 1))) % SCRAPBOOK_PAPERS.length];
    out.push({ paper, flip: Boolean((hash >>> 4) % 2) });
  }
  return out;
}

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
