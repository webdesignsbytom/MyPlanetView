import React, { useId } from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Utils
import { countryName } from '@/utils/map/countries';
import { stampDate, stampLook } from '@/utils/passport/passportBook';
import { stampOwnName } from '@/utils/passport/stampOwnName';
import { lettersJoin, scriptScale, stampTextWidth } from '@/utils/passport/stampScripts';
import { wornSeed } from '@/utils/passport/wornInk';
// The worn print
import { WornPart } from '@/components/common/WornInk';

const WIDTH = 280;
// The words' look
const WORDS = { fill: 'currentColor', textAnchor: 'middle', className: 'font-main font-semibold opacity-90', letterSpacing: '0.08em' };
// The stamps page's pixels to one of the drawing's units (224 px across for its 280), for its
// worn print
const WORN_SCALE = 0.8;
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

// A laurel sprig either side of the country's name (24 Dec 2026, the user's wishes: "need some
// symbols on the rectangular stamps ... we have done planes and anchors and i dont want boats or
// stars", then "try the laurel sprigs", tried on the stamps page, then "make them the standard
// across the site"; `laurels` false leaves them off). The left one
// is drawn round its middle: its stem bowed out like a bracket, five pairs of leaves pointing up
// it, smaller towards the tip, and one at the tip; the right one is its mirror. Drawn at three
// quarters of the size first tried, out by the rules' ends (the user's word: "make them
// smaller"). Between them the name has less room, so a long one is set smaller.
const LAUREL_SIZE = 0.75;
const LAUREL_NAME_ROOM = 160;
const LAUREL_AT = { left: `translate(39 68) scale(${LAUREL_SIZE})`, right: `translate(241 68) scale(${-LAUREL_SIZE} ${LAUREL_SIZE})` };
const LEAF = 'M0 0Q5.5 -2.3 11 0Q5.5 2.3 0 0Z';
const LAUREL = (() => {
  const [from, bow, to] = [
    [5, 21],
    [-13, 0],
    [5, -21],
  ];
  const at = (t) => [0, 1].map((k) => (1 - t) ** 2 * from[k] + 2 * (1 - t) * t * bow[k] + t ** 2 * to[k]);
  const heading = (t) => {
    const [dx, dy] = [0, 1].map((k) => 2 * (1 - t) * (bow[k] - from[k]) + 2 * t * (to[k] - bow[k]));
    return (Math.atan2(dy, dx) * 180) / Math.PI;
  };
  const leaf = (t, turn) => {
    const [x, y] = at(t);
    return `translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${(heading(t) + turn).toFixed(1)}) scale(${(1 - 0.25 * t).toFixed(3)})`;
  };
  const pairs = [0.14, 0.32, 0.5, 0.68, 0.86].flatMap((t) => [leaf(t, -38), leaf(t, 38)]);
  return { stem: `M${from.join(' ')}Q${bow.join(' ')} ${to.join(' ')}`, leaves: [...pairs, leaf(1, 0)] };
})();

function LaurelSprig({ side }) {
  return (
    <g transform={LAUREL_AT[side]} data-stamp-laurel={side}>
      <path d={LAUREL.stem} fill='none' stroke='currentColor' strokeWidth='1.8' strokeLinecap='round' />
      {LAUREL.leaves.map((leaf) => (
        <path key={leaf} d={LEAF} transform={leaf} fill='currentColor' />
      ))}
    </g>
  );
}

/**
 * Where the name and its own name go in the band: the two lines as one block in its middle
 * (a capital stands about 0.7 of its size above the line; an own name's marks reach about 0.75
 * of its size above it, Burmese's and Dhivehi's too, and hang about 0.15 below). The own name is
 * set at its script's scale (scriptScale: Arabic bigger than its size suggests), but no wider
 * than the name's room.
 */
function entryStampLines(name, own, room = NAME_ROOM) {
  const nameSize = Math.min(own ? NAME_MAX_WITH_OWN : NAME_MAX, room / (name.length * CAP_WIDTH));
  const middle = (BAND_TOP + BAND_BOTTOM) / 2;
  if (!own) return { nameSize, nameY: middle + nameSize / 3 };
  const scale = scriptScale(own.name);
  const perSize = stampTextWidth(own.name, { size: 1, spacing: lettersJoin(own.name) ? 0 : OWN_SPACING, latin: () => CAP_WIDTH - OWN_SPACING });
  const ownSize = +Math.min(OWN_MAX * scale, room / perSize).toFixed(2);
  const height = nameSize * 0.7 + LINE_GAP + ownSize * 0.9;
  const nameY = middle - height / 2 + nameSize * 0.7;
  return { nameSize, nameY, ownSize, ownY: nameY + LINE_GAP + ownSize * 0.75 };
}

/**
 * A visa page's entry stamp: a ruled rectangle with the country's name and the date it was
 * entered (its earliest photo, else the first visit's date), tilted and inked as the
 * country's code decides. Under the name, the country's own name for itself, in its own
 * script (日本, ΕΛΛΑΔΑ, DEUTSCHLAND; 16 Dec 2026, the user's wish), where it isn't the English
 * one. Decorative: the page says the same in words. Printed worn (components/common/WornInk.jsx;
 * 24 Dec 2026, the user's wish; `worn` false prints it clean), but never the names or the date,
 * marked data-stamp-keep and drawn outside the worn part (the user's word: "never effect the name
 * of the places or the dates on the stamps"); a guide's greeting is worn.
 *
 * A country guide's (components/countries/CountryStamp.jsx; 19 Dec 2026, the user's wish: "a
 * proper stamp design like the one you get for visiting a country") gives `foot`, its greeting in
 * place of the day, shrunk to fit the stamp, and `inkClass`, an ink for the page's ground in place
 * of the passport's. A laurel sprig either side of the name (LaurelSprig); `laurels` false leaves
 * them off.
 */
function EntryStamp({ countryCode, status, enteredOn, foot = null, inkClass = null, worn = true, laurels = true }) {
  const id = useId();
  const { tilt, ink } = stampLook(`entry-${countryCode}`);
  const name = countryName(countryCode).toUpperCase();
  const own = stampOwnName(countryCode);
  const lines = entryStampLines(name, own, laurels ? LAUREL_NAME_ROOM : NAME_ROOM);
  const date = foot || stampDate(enteredOn);
  const footSize = foot ? +Math.min(FOOT_MAX, NAME_ROOM / (foot.length * CAP_WIDTH)).toFixed(2) : FOOT_MAX;
  // The foot: the day (kept whole), or a guide's greeting (worn)
  const footLine = (
    <text x={WIDTH / 2} y='124' fontSize={footSize} {...(foot ? { 'data-stamp-foot': '' } : { 'data-stamp-keep': 'date' })}>
      {date || 'DATE NOT KNOWN'}
    </text>
  );
  return (
    <svg
      viewBox={`0 0 ${WIDTH} 150`}
      aria-hidden='true'
      focusable='false'
      className={`block h-auto w-full max-w-xs overflow-visible ${inkClass || ink}`}
      style={{ transform: `rotate(${tilt}deg)` }}
    >
      <WornPart id={`${id}-worn`} seed={wornSeed(`entry-${countryCode}`)} scale={WORN_SCALE} worn={worn}>
        <g fill='none' stroke='currentColor' className='opacity-90'>
          <rect x='4' y='4' width='272' height='142' rx='8' strokeWidth='4' />
          <rect x='12' y='12' width='256' height='126' rx='4' strokeWidth='1.2' />
          <path d={`M24 ${BAND_TOP} H256 M24 ${BAND_BOTTOM} H256`} strokeWidth='1.2' />
        </g>
        {laurels ? (
          <g className='opacity-90'>
            <LaurelSprig side='left' />
            <LaurelSprig side='right' />
          </g>
        ) : null}
        <g {...WORDS}>
          <text x={WIDTH / 2} y='32' fontSize='10'>
            {CompanyName.toUpperCase()} · {HEADING[status] || 'ENTRY'}
          </text>
          {foot ? footLine : null}
        </g>
      </WornPart>
      {/* The names and the date, never worn */}
      <g {...WORDS}>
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
        {foot ? null : footLine}
      </g>
    </svg>
  );
}

export default EntryStamp;
