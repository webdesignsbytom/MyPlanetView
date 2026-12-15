// Roughly how wide a place's name is on the map, in ems (shares of its font size), so
// CountryNameLabels can fit it inside its country. An estimate by script, never measured in the
// page, so the labels are the same on every render and in the tests.

// A Latin letter, a space or a sign: Gelasio medium, measured over every place's name in
// Chromium (4 Dec 2026; 0.55 in Poppins before). An English name is its length times this.
export const CHAR_WIDTH = 0.51;

// The own names' other scripts (13 Dec 2026, the user's wish: names in their own language and
// script), drawn in the device's own type as Gelasio has none of them:
// a Chinese character, a kana or a Hangul syllable is a square
const SQUARE = /[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Hangul}]/u;
// joined letters (Arabic, Hebrew, Syriac, Thaana) run narrower than Latin
const JOINED = /[\p{Script=Arabic}\p{Script=Hebrew}\p{Script=Syriac}\p{Script=Thaana}]/u;
// vowel signs, viramas, accents and joiners sit on another letter, with no width of their own
const NO_WIDTH = /[\p{M}\p{Cf}]/u;
const LATIN_OR_COMMON = /[\p{Script=Latin}\p{Script=Common}]/u;
const SQUARE_WIDTH = 1;
const JOINED_WIDTH = 0.48;
// Any other script (Cyrillic, Greek, Armenian, Georgian, the Indian and South-East Asian ones,
// Ethiopic, Tibetan) a little wider than Latin
const OTHER_WIDTH = 0.6;

/**
 * One character's width in ems when it isn't Latin, a space or a sign: its script's (0 for a
 * vowel sign or a joiner); null for a Latin one, whose width is the face's own (the passport's
 * stamps measure their capitals with it: utils/passport/stampScripts.js).
 */
export function otherScriptEms(char) {
  if (NO_WIDTH.test(char)) return 0;
  if (LATIN_OR_COMMON.test(char)) return null;
  if (SQUARE.test(char)) return SQUARE_WIDTH;
  if (JOINED.test(char)) return JOINED_WIDTH;
  return OTHER_WIDTH;
}

export function nameWidthEms(name) {
  let ems = 0;
  for (const char of name) ems += otherScriptEms(char) ?? CHAR_WIDTH;
  return ems;
}
