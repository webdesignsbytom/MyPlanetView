// The looks back at a year of travel (8 Dec 2026, the user's wish: "New year pop up. Review of
// your last years travel and stats. With a optional slide show. Same thing for users
// birthdays... both will need a toggle for on and off"): when each pops up on the map, by the
// viewer's own day ("YYYY-MM-DD", seasonStyles.js localDay), and what it covers. The map opens
// "Your year in travel" (YearRecapDialog) for it, once a year each (the map settings
// `newYearReviewShown` and `birthdayReviewShown`), while its switch is on (`showNewYearReview`,
// `showBirthdayReview`). Pure.
import { DAY_MS } from '../functions/time.js';

// The birthday's look back shows on the day and the six after it, so a birthday spent away from
// the map isn't missed
export const BIRTHDAY_DAYS = 7;
// One look back a visit (sessionStorage), on whichever map opens with one first
export const LOOK_BACK_SHOWN_KEY = 'mpv:lookBackShown';

const DAY = /^\d{4}-\d{2}-\d{2}$/;
const pad = (n) => String(n).padStart(2, '0');
const partsOf = (day) => day.split('-').map(Number);
const dayNumber = (day) => {
  const [y, m, d] = partsOf(day);
  return Date.UTC(y, m - 1, d) / DAY_MS;
};
const isLeap = (year) => (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;

/** In January, the year just ended (the New Year's look back covers it), else null. */
export function newYearReviewYear(day) {
  if (typeof day !== 'string' || !DAY.test(day)) return null;
  const [year, month] = partsOf(day);
  return month === 1 ? year - 1 : null;
}

/** A birthday in `year` as a day: one on 29 February is kept on the 28th in other years. */
export function birthdayIn(year, birthDate) {
  const [, month, date] = partsOf(birthDate);
  return `${year}-${pad(month)}-${pad(month === 2 && date === 29 && !isLeap(year) ? 28 : date)}`;
}

/**
 * The birthday look back due on `day` for someone born on `birthDate` ("YYYY-MM-DD", their
 * traveller's on the map): their birthday is that day or one of the BIRTHDAY_DAYS − 1 before.
 * -> `{ year, age, from, to }` (the birthday's year, the age turned, the last birthday and this
 * one: the year since, `to` not included), else null (none due, or no first birthday yet).
 */
export function birthdayReviewFor(birthDate, day) {
  const born = typeof birthDate === 'string' ? birthDate.slice(0, 10) : '';
  if (!DAY.test(born) || typeof day !== 'string' || !DAY.test(day)) return null;
  const today = dayNumber(day);
  const [bornYear] = partsOf(born);
  const [thisYear] = partsOf(day);
  // This year's birthday, or last year's when the week after it runs into January
  for (const year of [thisYear, thisYear - 1]) {
    const on = birthdayIn(year, born);
    const since = today - dayNumber(on);
    if (since < 0 || since >= BIRTHDAY_DAYS) continue;
    const age = year - bornYear;
    if (age < 1) return null;
    return { year, age, from: age === 1 ? born : birthdayIn(year - 1, born), to: on };
  }
  return null;
}

/** The viewer's own traveller on a map (linked to their account), or null. */
export const ownTraveller = (map, userId) => (userId && map?.travellers?.find((t) => t.userId === userId)) || null;

/**
 * The look back the map opens with today, if any: the New Year's first (in January), then the
 * birthday's. `settings` are the viewer's map settings; `traveller` theirs on the map (its
 * `birthDate` and `name`). -> `{ kind: 'newYear', year, shownYear }` or `{ kind: 'birthday',
 * from, to, age, name, shownYear }` (`shownYear`: what the setting keeps once it shows), else null.
 */
export function lookBackDue({ day, settings, traveller = null }) {
  const lastYear = newYearReviewYear(day);
  if (lastYear !== null && settings.showNewYearReview !== false && settings.newYearReviewShown !== lastYear + 1) {
    return { kind: 'newYear', year: lastYear, shownYear: lastYear + 1 };
  }
  const birthday = settings.showBirthdayReview !== false ? birthdayReviewFor(traveller?.birthDate, day) : null;
  if (birthday && settings.birthdayReviewShown !== birthday.year) {
    return { kind: 'birthday', from: birthday.from, to: birthday.to, age: birthday.age, name: traveller.name || null, shownYear: birthday.year };
  }
  return null;
}

/** The setting that keeps a look back to once a year. */
export const shownSettingFor = (lookBack) => (lookBack.kind === 'newYear' ? 'newYearReviewShown' : 'birthdayReviewShown');
