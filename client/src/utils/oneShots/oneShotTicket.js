import { formatMomentDate } from '@/utils/moments/momentDates';
import { countryName } from '@/utils/map/countries';

// The longest place name the stamp's top arc holds; a longer one is stamped with its code
export const STAMP_PLACE_MAX = 11;
const MONTHS = Object.freeze(['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']);

/**
 * A tick of Life's One Shots written out as a ticket, in its dialog (22 Dec 2026, the user's pick
 * from the design lab, "Stamped ticket"):
 * - `day`: the route's day, `big` over `small` ("13 Sept" over "2016", "June" over "2019", "2016"
 *   alone), null with no date;
 * - `place`: its code over its name ("TZ" over "Tanzania"), null with no place;
 * - `stamp`: the gold stamp's words, the place over its top in capitals (its code when the name is
 *   longer than the arc holds) and the day under it ("13 SEP 2016", "JUN 2019", "2016"), each ''
 *   when the tick hasn't it;
 * - `number`: the ticket's number under its barcode ("TZ·2016"), '' with neither.
 */
export function oneShotTicket(tick) {
  const seenOn = tick?.seenOn ? String(tick.seenOn).slice(0, 10) : '';
  const precision = tick?.datePrecision || 'DAY';
  const code = tick?.countryCode || '';
  const name = code ? countryName(code) : '';
  const year = seenOn.slice(0, 4);
  const month = MONTHS[Number(seenOn.slice(5, 7)) - 1] || '';

  let day = null;
  let stampDay = '';
  if (seenOn && precision === 'YEAR') {
    day = { big: year, small: '' };
    stampDay = year;
  } else if (seenOn) {
    const words = formatMomentDate({ happenedOn: seenOn, datePrecision: precision });
    const cut = words.lastIndexOf(' ');
    day = cut > 0 ? { big: words.slice(0, cut), small: words.slice(cut + 1) } : { big: words, small: '' };
    stampDay = precision === 'MONTH' ? `${month} ${year}` : `${Number(seenOn.slice(8, 10))} ${month} ${year}`;
  }

  return {
    day,
    place: code ? { code, name } : null,
    stamp: { top: name.length > STAMP_PLACE_MAX ? code : name.toUpperCase(), bottom: stampDay.trim() },
    number: [code, year].filter(Boolean).join('·'),
  };
}
