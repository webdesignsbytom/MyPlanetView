import React from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Utils
import { countryName } from '@/utils/map/countries';
import { stampDate, stampLook } from '@/utils/passport/passportBook';
import { stampOwnName } from '@/utils/passport/stampOwnName';
import { lettersJoin, scriptScale, stampTextWidth } from '@/utils/passport/stampScripts';

const WIDTH = 280;
const NAME_ROOM = 236;
// The name's band, between the two rules
const BAND_TOP = 40;
const BAND_BOTTOM = 96;
// Gelasio's capitals, with the stamp's spacing, per em
const CAP_WIDTH = 0.74;
// With the own name under it, the name a little smaller, so both fit the band
const NAME_MAX = 28;
const NAME_MAX_WITH_OWN = 22;
const OWN_MAX = 16;
const OWN_SPACING = 0.08;
const LINE_GAP = 10;
// The foot line's size (the day's), at most
const FOOT_MAX = 15;

// A country lived in is a residence stamp; one visited, or only stamped, an entry stamp
const HEADING = { LIVED: 'RESIDENT', VISITED: 'ADMITTED' };

/**
 * Where the name and its own name go in the band: the two lines as one block in its middle
 * (a capital stands about 0.7 of its size above the line; an own name's marks reach about 0.75
 * of its size above it, Burmese's and Dhivehi's too, and hang about 0.15 below). The own name is
 * set at its script's scale (scriptScale: Arabic bigger than its size suggests), but no wider
 * than the name's room.
 */
function entryStampLines(name, own) {
  const nameSize = Math.min(own ? NAME_MAX_WITH_OWN : NAME_MAX, NAME_ROOM / (name.length * CAP_WIDTH));
  const middle = (BAND_TOP + BAND_BOTTOM) / 2;
  if (!own) return { nameSize, nameY: middle + nameSize / 3 };
  const scale = scriptScale(own.name);
  const perSize = stampTextWidth(own.name, { size: 1, spacing: lettersJoin(own.name) ? 0 : OWN_SPACING, latin: () => CAP_WIDTH - OWN_SPACING });
  const ownSize = +Math.min(OWN_MAX * scale, NAME_ROOM / perSize).toFixed(2);
  const height = nameSize * 0.7 + LINE_GAP + ownSize * 0.9;
  const nameY = middle - height / 2 + nameSize * 0.7;
  return { nameSize, nameY, ownSize, ownY: nameY + LINE_GAP + ownSize * 0.75 };
}

/**
 * A visa page's entry stamp: a ruled rectangle with the country's name and the date it was
 * entered (its earliest photo, else the first visit's date), tilted and inked as the
 * country's code decides. Under the name, the country's own name for itself, in its own
 * script (日本, ΕΛΛΑΔΑ, DEUTSCHLAND; 16 Dec 2026, the user's wish), where it isn't the English
 * one. Decorative: the page says the same in words. The names and the date are marked
 * data-stamp-keep: a stamp printed worn never loses a bit of a place's name or a date (24 Dec
 * 2026, the user's word).
 *
 * A country guide's (components/countries/CountryStamp.jsx; 19 Dec 2026, the user's wish: "a
 * proper stamp design like the one you get for visiting a country") gives `foot`, its greeting in
 * place of the day, shrunk to fit the stamp, and `inkClass`, an ink for the page's ground in place
 * of the passport's.
 */
function EntryStamp({ countryCode, status, enteredOn, foot = null, inkClass = null }) {
  const { tilt, ink } = stampLook(`entry-${countryCode}`);
  const name = countryName(countryCode).toUpperCase();
  const own = stampOwnName(countryCode);
  const lines = entryStampLines(name, own);
  const date = foot || stampDate(enteredOn);
  const footSize = foot ? +Math.min(FOOT_MAX, NAME_ROOM / (foot.length * CAP_WIDTH)).toFixed(2) : FOOT_MAX;
  return (
    <svg
      viewBox={`0 0 ${WIDTH} 150`}
      aria-hidden='true'
      focusable='false'
      className={`block h-auto w-full max-w-xs overflow-visible ${inkClass || ink}`}
      style={{ transform: `rotate(${tilt}deg)` }}
    >
      <g fill='none' stroke='currentColor' className='opacity-90'>
        <rect x='4' y='4' width='272' height='142' rx='8' strokeWidth='4' />
        <rect x='12' y='12' width='256' height='126' rx='4' strokeWidth='1.2' />
        <path d={`M24 ${BAND_TOP} H256 M24 ${BAND_BOTTOM} H256`} strokeWidth='1.2' />
      </g>
      <g fill='currentColor' textAnchor='middle' className='font-main font-semibold opacity-90' letterSpacing='0.08em'>
        <text x={WIDTH / 2} y='32' fontSize='10'>
          {CompanyName.toUpperCase()} · {HEADING[status] || 'ENTRY'}
        </text>
        <text x={WIDTH / 2} y={lines.nameY} fontSize={lines.nameSize} className='font-bold' data-stamp-keep='place'>
          {name}
        </text>
        {own ? (
          <text
            x={WIDTH / 2}
            y={lines.ownY}
            fontSize={lines.ownSize}
            lang={own.lang}
            letterSpacing={lettersJoin(own.name) ? 0 : `${OWN_SPACING}em`}
            data-own-name=''
            data-stamp-keep='place'
          >
            {own.name}
          </text>
        ) : null}
        <text x={WIDTH / 2} y='124' fontSize={footSize} {...(foot ? { 'data-stamp-foot': '' } : { 'data-stamp-keep': 'date' })}>
          {date || 'DATE NOT KNOWN'}
        </text>
      </g>
    </svg>
  );
}

export default EntryStamp;
