// How wide a country guide's title's longest word is, in ems of its capitals (13 Dec 2026), so
// the title is drawn small enough for every word to fit its line whole, at every width (the
// user's wish: "dont split any word mid word"): DEUTSCHLAND at 3rem on a 412-pixel phone, and
// even FRANCE in a tablet's narrow column beside the poster, were split mid-word.
//
// An estimate from the text alone, so the pre-rendered page and the browser draw the same size
// (no measuring, no jump as the page loads). Capitals of the Latin, Greek and Cyrillic alphabets
// average about 0.69em in Gelasio (measured, 13 Dec 2026: SWITZERLAN 0.6875); CAPITAL_EMS is a
// little more, so a word heavy in M and W still fits. A line can break after a hyphen, and
// between Chinese, Japanese or Korean characters, so each of those pieces counts on its own.

const CAPITAL_EMS = 0.75;
const BREAKS_ANYWHERE = /[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Hangul}]/u;
const NARROW = /[\p{Script=Arabic}\p{Script=Hebrew}\p{Script=Syriac}\p{Script=Thaana}]/u;
const NO_WIDTH = /[\p{M}\p{Cf}]/u;

const charEms = (char) => (NO_WIDTH.test(char) ? 0 : NARROW.test(char) ? 0.5 : BREAKS_ANYWHERE.test(char) ? 1 : CAPITAL_EMS);

// The pieces a line can't break inside: words, cut after each hyphen, and each CJK character
const pieces = (text) =>
  String(text || '')
    .split(/\s+/)
    .flatMap((word) => word.split(/(?<=[-‐])/u))
    .flatMap((piece) => (BREAKS_ANYWHERE.test(piece) ? [...piece] : [piece]))
    .filter(Boolean);

/** The widest piece of these words that a line can't break, in ems of the title's capitals. */
export function widestWordEms(...texts) {
  let widest = 0;
  for (const piece of texts.flatMap(pieces)) {
    const ems = [...piece].reduce((sum, char) => sum + charEms(char), 0);
    widest = Math.max(widest, ems);
  }
  return widest;
}

// The title's line at each width (CountryPageHeader, the guides' top in the bucket list's look
// since 19 Dec 2026, in SitePage's column, max-w-[104rem]): the screen less the page's padding
// (1rem a side, 2rem from sm) and the words' own inset below lg (ground-inset, 1.5rem and a pixel
// a side, 2.5rem and a pixel from sm; 19 Dec 2026); from lg the words' column, half of what's left
// once the column's left padding (3rem) and the gap to the prints (3rem) are taken out. Each takes
// about 1.5rem more, for a desktop browser's scrollbar, which 100vw counts.
const TITLE_LINES = {
  xs: { size: 3, line: '100vw - 6.5rem - 2px' },
  sm: { size: 4, line: '100vw - 10.5rem - 2px' },
  md: { size: 4.5, line: '100vw - 10.5rem - 2px' },
  lg: { size: 4.5, line: '(min(100vw - 1.5rem, 104rem) - 10rem) / 2' },
};

/**
 * The title's size at each width, as CSS custom properties for its style (`--title-xs` to
 * `--title-lg`; 13 Dec 2026, the user's wish: "dont split any word mid word"): its usual size, or
 * less, so its widest word fits the line whole. Whole CSS values with the number written in:
 * Chrome kept the first size it worked out when a `var()` it divided by changed in place.
 */
export function guideTitleSizes(...texts) {
  const ems = Number(Math.max(1, widestWordEms(...texts)).toFixed(2));
  return Object.fromEntries(Object.entries(TITLE_LINES).map(([band, { size, line }]) => [`--title-${band}`, `min(${size}rem, calc((${line}) / ${ems}))`]));
}
