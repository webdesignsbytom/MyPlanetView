// The words at the foot of a country guide's entry stamp (components/countries/CountryStamp.jsx;
// 19 Dec 2026, the user's wish: "a proper stamp design like the one you get for visiting a
// country", the passport's EntryStamp). The passport prints the day there; a guide has no day, so
// it prints the guide's greeting in the country's own words (its content's `stamp`: "Olá",
// "Angola", "Bem-vindo"), without the place's name, which the stamp already carries in its band
// ("OLÁ · BEM-VINDO"). A name split over two lines ("Bosna i", "Hercegovina") goes too. With
// nothing left, "WELCOME". Pure.
import { countryName } from '@/utils/map/countries';
import { LOCAL_NAMES } from '@/utils/map/countryLocalNames';

export const GUIDE_STAMP_WELCOME = 'WELCOME';

// A name as compared: no accents or marks, lower case, words alone ("Hola, che" -> "hola che")
const plain = (text) =>
  String(text || '')
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, ' ')
    .trim();

/** The guide stamp's foot line: the greeting's words in capitals, joined by a dot. */
export function guideStampFoot(code, lines = [], englishName = countryName(code)) {
  const names = new Set([englishName, ...(LOCAL_NAMES[code] || []).map(([, name]) => name)].map(plain).filter(Boolean));
  const kept = [];
  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i];
    if (names.has(plain(line))) continue;
    // A name over two lines
    if (i + 1 < lines.length && names.has(plain(`${line} ${lines[i + 1]}`))) {
      i += 1;
      continue;
    }
    kept.push(line);
  }
  const words = kept.map((line) => line.trim().replace(/[!¡¿?.,]+$/u, '').replace(/^[¡¿]+/u, '')).filter(Boolean);
  return words.length ? words.join(' · ').toUpperCase() : GUIDE_STAMP_WELCOME;
}
