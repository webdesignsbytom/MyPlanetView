// The own name a place's stamps carry beside their English words (16 Dec 2026, the user's
// wish: "JAPAN • 日本" as Japan's real stamps have it): the passport's entry and landmark stamps,
// the flight log's airports and the travel video's passport. It reads the own names'
// list (countryLocalNames.js), so it's only in the chunks that draw those; the map's loading
// screen carries its stamps' names itself (passportStampArt.jsx, compared by a test).
import { ownName } from '@/utils/map/countryLocalNames';
import { countryName } from '@/utils/map/countries';
import { stampCapitals } from './stampScripts';

// A name's letters without their accents, in capitals: on a stamp "MÉXICO" says nothing "MEXICO" doesn't
const bare = (text) =>
  String(text)
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .toUpperCase();

/**
 * The own name a stamp of the place `code` carries: `{ lang, name }`, its first (main) own name
 * in the stamp's capitals (日本, ΕΛΛΑΔΑ, DEUTSCHLAND), with its language tag so the device draws
 * it in the right type. Null where the place has none (Antarctica, the poles), where it's the
 * English name but for its accents (México, Perú, România), or where the stamp's own words
 * (`words`) already say it (REPUBBLICA ITALIANA), so no stamp says a name twice.
 */
export function stampOwnName(code, words = []) {
  const own = code ? ownName(code) : null;
  if (!own) return null;
  const plain = bare(own.name);
  if ([countryName(code), ...words].some((said) => said && bare(said).includes(plain))) return null;
  return { lang: own.lang, name: stampCapitals(own.name, own.lang) };
}
