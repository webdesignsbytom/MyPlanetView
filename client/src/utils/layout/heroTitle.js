// A page's hero title sized so no word is ever split across lines (20 Dec 2026, the user's report:
// "CHALLENGES" broke as "CHALLENGE / S" on a phone; "cant have 1 letter breaking onto a new line in
// any heroes on pages"): at each width its usual size, or less, so its widest word fits the line
// whole. As the country guides' titles (utils/countries/guideTitle.js), from the text alone, so the
// pre-rendered page and the browser draw the same size (no measuring, no jump as the page loads).

// Gelasio bold's letters, each in ems of the font size (measured in Chrome, 20 Dec 2026: ten of
// each set at 1000px). A letter not here counts as a wide capital, so a word heavy in them still fits.
const LETTER_EMS = {
  A: 0.758, B: 0.757, C: 0.715, D: 0.834, E: 0.721, F: 0.671, G: 0.807, H: 0.913, I: 0.446, J: 0.595, K: 0.817, L: 0.686, M: 1.023,
  N: 0.839, O: 0.82, P: 0.701, Q: 0.82, R: 0.797, S: 0.649, T: 0.684, U: 0.833, V: 0.762, W: 1.126, X: 0.809, Y: 0.732, Z: 0.689,
  a: 0.596, b: 0.646, c: 0.531, d: 0.663, e: 0.572, f: 0.393, g: 0.577, h: 0.68, i: 0.354, j: 0.346, k: 0.632, l: 0.344, m: 1.016,
  n: 0.69, o: 0.636, p: 0.658, q: 0.648, r: 0.52, s: 0.513, t: 0.397, u: 0.677, v: 0.567, w: 0.863, x: 0.588, y: 0.562, z: 0.525,
  0: 0.701, 1: 0.49, 2: 0.626, 3: 0.625, 4: 0.649, 5: 0.599, 6: 0.648, 7: 0.554, 8: 0.676, 9: 0.648,
  '&': 0.799, '’': 0.269, "'": 0.269, '-': 0.379, '?': 0.548, '!': 0.376, '.': 0.328, ',': 0.328, ':': 0.367, '…': 0.98, ' ': 0.25,
};
const UNKNOWN_EMS = 0.9;
// A little room over the measured widths: a browser's own rounding, another face while Gelasio loads
const SPARE = 1.04;

// A letter's width: its own, else its base letter's (é as e), else a wide capital's
function letterEms(char) {
  if (LETTER_EMS[char] !== undefined) return LETTER_EMS[char];
  const base = char.normalize('NFD').replace(/\p{M}/gu, '');
  return LETTER_EMS[base] ?? UNKNOWN_EMS;
}

// How wide some text is in ems: its letters, and `tracking` (letter spacing, in ems) after each
const textEms = (text, tracking) => [...text].reduce((sum, char) => sum + letterEms(char) + tracking, 0);

// The pieces a line can't break inside: words, cut after each hyphen
const words = (text) =>
  text
    .split(/\s+/)
    .flatMap((word) => word.split(/(?<=[-‐])/u))
    .filter(Boolean);

/**
 * How wide a title's widest word is in ems of its font size (`capitals`: drawn in capitals, as
 * PageHero's; `tracking` its letter spacing in ems), or with `whole` the whole title on one line.
 */
export function titleEms(title, { capitals = false, tracking = 0, whole = false } = {}) {
  const text = capitals ? String(title ?? '').toUpperCase() : String(title ?? '');
  if (whole) return textEms(text.trim(), tracking);
  return Math.max(0, ...words(text).map((word) => textEms(word, tracking)));
}

// The line a hero title has at each width, in CSS: the screen less the page's padding (SitePage's
// column: 1rem a side, 2rem from sm, never wider than 104rem) and the words' own inset below lg
// (ground-inset: 1.5rem and a pixel a side, 2.5rem and a pixel from sm). Each takes 1.5rem more, for
// a desktop browser's scrollbar, which 100vw counts. `page`: across the page (PageHero's, and
// PrintsHero's with the words in the middle); `column`: PrintsHero's words beside its prints from lg,
// 0.85 of the two columns' 2fr once its left padding (3rem) and the gap (3rem) are taken out;
// `middle`: PrintsHero's words between its prints from lg (printsAt 'sides', Vs mode's), the middle
// column's 1.15 of 3.15fr once the two gaps (5rem at most) are taken out.
const LINES = {
  page: {
    xs: '100vw - 6.5rem - 2px',
    sm: '100vw - 10.5rem - 2px',
    lg: 'min(100vw - 1.5rem, 104rem) - 4rem',
    xl: 'min(100vw - 1.5rem, 104rem) - 4rem',
  },
  column: {
    xs: '100vw - 6.5rem - 2px',
    sm: '100vw - 10.5rem - 2px',
    lg: '(min(100vw - 1.5rem, 104rem) - 10rem) * 0.425',
    xl: '(min(100vw - 1.5rem, 104rem) - 10rem) * 0.425',
  },
  middle: {
    xs: '100vw - 6.5rem - 2px',
    sm: '100vw - 10.5rem - 2px',
    lg: '(min(100vw - 1.5rem, 104rem) - 9rem) * 0.36',
    xl: '(min(100vw - 1.5rem, 104rem) - 9rem) * 0.36',
  },
};

export const HERO_TITLE_BANDS = ['xs', 'sm', 'lg', 'xl'];

/** The classes that draw a title at its fitted size, band by band (heroTitleSizes' properties). */
export const HERO_TITLE_SIZE_CLASS =
  'text-[length:var(--hero-title-xs)] sm:text-[length:var(--hero-title-sm)] lg:text-[length:var(--hero-title-lg)] xl:text-[length:var(--hero-title-xl)]';

/**
 * A hero title's size at each width, as CSS custom properties for its style (`--hero-title-xs`
 * to `--hero-title-xl`, drawn by HERO_TITLE_SIZE_CLASS): its usual size there (`sizes`, rem by
 * band), or less, so its widest word fits the line (`line`: 'page' or 'column') whole. `capitals`
 * and `tracking` as it's drawn; `wholeFrom` a band from which it's kept on one line (sm:whitespace-
 * nowrap), so from there the whole title must fit; `floor` the smallest it's ever drawn, in rem
 * (a title of someone's own, which may hold a word too long for any phone: past it, it wraps).
 * Whole CSS values with the numbers written in, as the guides' (Chrome kept a stale size when a
 * `var()` it divided by changed in place).
 */
export function heroTitleSizes(title, { sizes, line = 'page', capitals = false, tracking = 0, wholeFrom = null, floor = null }) {
  const lines = LINES[line] || LINES.page;
  const wordFit = Number((Math.max(1, titleEms(title, { capitals, tracking })) * SPARE).toFixed(2));
  const wholeFit = Number((Math.max(1, titleEms(title, { capitals, tracking, whole: true })) * SPARE).toFixed(2));
  const wholeAt = wholeFrom ? HERO_TITLE_BANDS.indexOf(wholeFrom) : -1;
  return Object.fromEntries(
    HERO_TITLE_BANDS.map((band, at) => {
      const ems = wholeAt >= 0 && at >= wholeAt ? wholeFit : wordFit;
      const fitted = `min(${sizes[band]}rem, calc((${lines[band]}) / ${ems}))`;
      return [`--hero-title-${band}`, floor ? `max(${floor}rem, ${fitted})` : fitted];
    }),
  );
}
