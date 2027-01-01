// Who reads dates the American way (26 Dec 2026, the user's wish: "show the date and time in the
// american format just for americans"): month first, 12/26/2026, and the 12-hour clock, 9:30 AM.
// That's a browser whose time zone is in the United States: the IANA zones of the 50 states, with
// their older names. Only the time zone decides, never the language: en-US is many browsers'
// language the world over. Everyone else, and the pre-render, reads 26 Dec 2026 and 09:30.

const US_ZONES = new Set([
  'America/New_York', 'America/Detroit', 'America/Kentucky/Louisville', 'America/Kentucky/Monticello',
  'America/Indiana/Indianapolis', 'America/Indiana/Vincennes', 'America/Indiana/Winamac', 'America/Indiana/Marengo',
  'America/Indiana/Petersburg', 'America/Indiana/Vevay', 'America/Chicago', 'America/Indiana/Tell_City',
  'America/Indiana/Knox', 'America/Menominee', 'America/North_Dakota/Center', 'America/North_Dakota/New_Salem',
  'America/North_Dakota/Beulah', 'America/Denver', 'America/Boise', 'America/Phoenix', 'America/Los_Angeles',
  'America/Anchorage', 'America/Juneau', 'America/Sitka', 'America/Metlakatla', 'America/Yakutat', 'America/Nome',
  'America/Adak', 'Pacific/Honolulu',
  // Older names for the same zones
  'America/Fort_Wayne', 'America/Indianapolis', 'America/Knox_IN', 'America/Louisville', 'America/Atka',
  'America/Shiprock', 'Navajo', 'EST5EDT', 'CST6CDT', 'MST7MDT', 'PST8PDT',
]);

/** Is this IANA time zone one of the United States'? ('US/Eastern' and the other US/ names too.) */
export const isUsTimeZone = (zone) => typeof zone === 'string' && (US_ZONES.has(zone) || zone.startsWith('US/'));

let usDates = null;

/** Does this browser read American dates? Asked once; false with no browser (the pre-render). */
export function usesUsDates() {
  if (usDates === null) {
    let zone = null;
    try {
      zone = typeof window === 'undefined' ? null : Intl.DateTimeFormat().resolvedOptions().timeZone;
    } catch {
      zone = null;
    }
    usDates = isUsTimeZone(zone);
  }
  return usDates;
}
