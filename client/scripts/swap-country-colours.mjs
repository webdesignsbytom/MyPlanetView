// Puts one of the World map's country colour sets (scripts/countryColourSets.mjs) on the site:
// the seven colours and the borders in src/styles/index.css (their first, light-mode lines), the
// same in the share card's SHARE_CARD_COLOURS (src/utils/constants/brandColours.js), and the
// set's countries' numbers in COUNTRY_COLOUR (src/utils/map/countryStyle.js).
// Usage (from client/): node scripts/swap-country-colours.mjs classic|promo
//   (no name: says which set the site wears)
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { COUNTRY_COLOUR_SETS, countryColourSetIn } from './countryColourSets.mjs';

const HEX = '#[0-9a-fA-F]{6}';

/** index.css with the set's colours and borders on the first --map-visit-N and --map-land-edge. */
export function wearSetInCss(css, set) {
  let out = css.replace(new RegExp(`(--map-land-edge: )${HEX};`), `$1${set.edge};`);
  set.visits.forEach((hex, i) => {
    out = out.replace(new RegExp(`(--map-visit-${i + 1}: )${HEX};`), `$1${hex};`);
  });
  return out;
}

/** countryStyle.js with the set's countries' numbers in COUNTRY_COLOUR (and nowhere else). */
export function wearSetInStyle(js, set) {
  return js.replace(/^export const COUNTRY_COLOUR = \{.*\};$/m, (line) =>
    Object.entries(set.groups).reduce((acc, [code, n]) => acc.replace(new RegExp(`([{ ])${code}: \\d(?=[,} ])`), `$1${code}: ${n}`), line),
  );
}

/** brandColours.js with the set's colours and borders in SHARE_CARD_COLOURS (and nowhere else). */
export function wearSetInBrand(js, set) {
  const start = js.indexOf('export const SHARE_CARD_COLOURS');
  const end = js.indexOf('export const', start + 1);
  const card = js
    .slice(start, end)
    .replace(new RegExp(`(landEdge: ')${HEX}'`), `$1${set.edge}'`)
    .replace(/(visits: Object\.freeze\(\[)[^\]]*\]/, `$1${set.visits.map((hex) => `'${hex}'`).join(', ')}]`);
  return js.slice(0, start) + card + js.slice(end);
}

const FILES = {
  css: new URL('../src/styles/index.css', import.meta.url),
  style: new URL('../src/utils/map/countryStyle.js', import.meta.url),
  brand: new URL('../src/utils/constants/brandColours.js', import.meta.url),
};

if (process.argv[1] && fileURLToPath(import.meta.url) === fs.realpathSync(process.argv[1])) {
  const name = process.argv[2];
  const { COUNTRY_COLOUR } = await import(FILES.style.href);
  if (!name) {
    console.log(`The site wears: ${countryColourSetIn(COUNTRY_COLOUR) ?? 'neither set'}`);
  } else if (!COUNTRY_COLOUR_SETS[name]) {
    console.error(`No set "${name}": ${Object.keys(COUNTRY_COLOUR_SETS).join(' or ')}`);
    process.exit(1);
  } else {
    const set = COUNTRY_COLOUR_SETS[name];
    const wear = { css: wearSetInCss, style: wearSetInStyle, brand: wearSetInBrand };
    for (const [key, file] of Object.entries(FILES)) fs.writeFileSync(file, wear[key](fs.readFileSync(file, 'utf8'), set));
    console.log(`The site wears "${name}" now`);
  }
}
