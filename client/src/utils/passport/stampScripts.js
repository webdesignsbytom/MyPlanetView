// A country's own name on a rubber stamp (16 Dec 2026, the user's wish: "a little of the
// countries alphabet characters" on the stamps, "to make them look a bit more authentic", as
// Japan's say "JAPAN • 日本国"): set in capitals as a stamp's words are, measured by its script,
// and never letter-spaced where its letters join. No names here, so the map's loading screen
// (in the site's first code) can use it: its stamps carry their own names
// (components/common/passportStampArt.jsx), the passport's come from stampOwnName.js.
import { otherScriptEms } from '@/utils/map/labelWidth';

// Letters that join (Arabic, Thaana), or hang from one line (Devanagari, Bengali, Tibetan):
// letter spacing would pull them apart
const JOINED_LETTERS =
  /[\p{Script=Arabic}\p{Script=Syriac}\p{Script=Thaana}\p{Script=Mongolian}\p{Script=Nko}\p{Script=Devanagari}\p{Script=Bengali}\p{Script=Gurmukhi}\p{Script=Tibetan}]/u;

/** Whether a name's letters join or hang from one line, so it's set with no letter spacing. */
export const lettersJoin = (text) => JOINED_LETTERS.test(String(text));

// How much bigger than the stamp's capitals a script is set, so it reads as big beside them:
// Arabic's letters are small for their size, Thai's and Devanagari's hang from a low line;
// Chinese, Japanese and Korean fill their square already, Burmese draws tall already (its
// marks reach the line above), and Greek and Cyrillic capitals are as big as Latin ones
const SCRIPT_SCALES = [
  [/[\p{Script=Arabic}\p{Script=Syriac}\p{Script=Thaana}]/u, 1.35],
  [
    /[\p{Script=Hebrew}\p{Script=Thai}\p{Script=Lao}\p{Script=Khmer}\p{Script=Devanagari}\p{Script=Bengali}\p{Script=Gurmukhi}\p{Script=Gujarati}\p{Script=Oriya}\p{Script=Tamil}\p{Script=Telugu}\p{Script=Kannada}\p{Script=Malayalam}\p{Script=Sinhala}\p{Script=Tibetan}]/u,
    1.25,
  ],
  [/[\p{Script=Ethiopic}\p{Script=Georgian}\p{Script=Armenian}\p{Script=Tifinagh}]/u, 1.15],
];

/** How much bigger than the stamp's capitals an own name is set (1 for Latin, Greek, Cyrillic and Chinese). */
export function scriptScale(text) {
  for (const [script, scale] of SCRIPT_SCALES) if (script.test(String(text))) return scale;
  return 1;
}

// Letters that aren't Latin: a face with only Latin (the travel face, Gelasio) leaves them to
// the device's own type, which is thin beside a bold stamp unless asked for bold
const NOT_LATIN = /[^\p{Script=Latin}\p{Script=Common}\p{Script=Inherited}]/u;

/** Whether a name has letters a Latin face doesn't draw (ΕΛΛΑΔΑ, 日本, مصر), so the device's type draws them. */
export const notLatin = (text) => NOT_LATIN.test(String(text));

// Alphabets set in spaced capitals as the stamps' Latin words are; other scripts (日本, ไทย)
// take a little of the spacing, joined ones none
const NOT_AN_ALPHABET = /[^\p{Script=Latin}\p{Script=Greek}\p{Script=Cyrillic}\p{Script=Armenian}\p{Script=Georgian}\p{Script=Common}\p{Script=Inherited}]/u;
const LITTLE_SPACING = 0.3;

/** The letter spacing an own name takes on a line spaced `spacing`: all of it (SVERIGE, ΕΛΛΑΔΑ), a little (日本), or none (مصر). */
export function ownSpacing(name, spacing) {
  if (lettersJoin(name)) return 0;
  return NOT_AN_ALPHABET.test(String(name)) ? +(spacing * LITTLE_SPACING).toFixed(2) : spacing;
}

/**
 * A name in a stamp's capitals, as its own language writes them: ΕΛΛΑΔΑ (Greek capitals drop
 * their accents), TÜRKİYE (Turkish's dotted İ); a script with no capitals stays as it is (日本).
 */
export function stampCapitals(name, lang) {
  try {
    return String(name).toLocaleUpperCase(lang || undefined);
  } catch {
    return String(name).toUpperCase();
  }
}

/**
 * How wide a line of a stamp is at `size`: its Latin letters, figures, spaces and signs at
 * `latin(char)` ems each (the face's own, measured), any other script's at its own width
 * (labelWidth.js: 日 a square, Arabic narrower), and `spacing` between the letters, none where
 * they join.
 */
export function stampTextWidth(text, { size, spacing = 0, latin = () => 0.64 }) {
  let ems = 0;
  let letters = 0;
  for (const char of String(text)) {
    const other = otherScriptEms(char);
    if (other === 0) continue;
    ems += other ?? latin(char);
    letters += 1;
  }
  return ems * size + (lettersJoin(text) ? 0 : spacing * Math.max(0, letters - 1));
}

/** An own name's width at `size`, set at its script's scale (scriptScale): as stampTextWidth. */
export const ownNameWidth = (name, options) => stampTextWidth(name, { ...options, size: options.size * scriptScale(name) });

// Between a stamp's words and the own name, as on Japan's stamps
export const OWN_NAME_DOT = ' • ';
