import { describe, expect, it } from 'vitest';

import { addDays, DATE_ONLY, dayStartOf, daysBetween, daysSpanned, formatDay, formatDayTime, formatTime, isDay, parseDay, toDateOnly } from '../src/utils/dates.js';
import { pluralCount, plural, pluralWord } from '../src/utils/plural.js';
import { DAY_MS, HOUR_MS, MINUTE_MS } from '../src/utils/time.js';

describe('time constants', () => {
  it('are a minute, an hour and a day in ms', () => {
    expect([MINUTE_MS, HOUR_MS, DAY_MS]).toEqual([60_000, 3_600_000, 86_400_000]);
  });
});

describe('day maths', () => {
  it('reads and writes days in UTC', () => {
    expect(DATE_ONLY.test('2026-11-14')).toBe(true);
    expect(parseDay('2026-11-14')).toBe(Date.UTC(2026, 10, 14));
    expect(toDateOnly(new Date('2026-11-14T23:30:00Z'))).toBe('2026-11-14');
    expect([toDateOnly(null), toDateOnly(undefined), toDateOnly('')]).toEqual([null, null, null]);
    expect(dayStartOf('2026-11-14T23:59:00Z')).toBe(Date.UTC(2026, 10, 14));
  });

  it('knows a real calendar day', () => {
    expect(isDay('2028-02-29')).toBe(true);
    expect(isDay('2026-02-29')).toBe(false);
    expect(isDay('2026-13-01')).toBe(false);
    expect(isDay('2026-11-14T00:00:00Z')).toBe(false);
    expect(isDay(undefined)).toBe(false);
  });

  it('counts and moves days', () => {
    expect(daysBetween('2026-11-14', '2026-11-16')).toBe(2);
    expect(daysSpanned('2026-12-30', '2027-01-02')).toBe(4);
    expect(addDays('2026-12-31', 1)).toBe('2027-01-01');
    expect(addDays('2026-03-01', -1)).toBe('2026-02-28');
  });
});

describe('words for dates', () => {
  it('writes the British way by default, as the emails do', () => {
    expect(formatDay('2026-11-14')).toBe('14 Nov 2026');
    expect(formatDay(new Date('2026-11-14T12:00:00Z'), { month: 'long' })).toBe('14 November 2026');
    expect(formatDay('2026-11-17', { weekday: 'long', month: 'long', year: false })).toBe('Tuesday 17 November');
    expect(formatTime('2026-11-14T09:05:00Z')).toBe('09:05');
    expect(formatDayTime(new Date('2026-11-26T08:00:00Z'))).toBe('26 Nov 2026, 08:00');
    expect(formatDay(null)).toBe('');
  });

  it('writes the American way when asked', () => {
    expect(formatDay('2026-11-14', { us: true })).toBe('11/14/2026');
    expect(formatDay('2026-11-14', { us: true, shortYear: true })).toBe('11/14/26');
    expect(formatDayTime('2026-11-26T20:00:00Z', { us: true })).toBe('11/26/2026, 8:00 PM');
  });
});

describe('plural helpers', () => {
  it('pick the word and write the count', () => {
    expect(pluralWord(1, 'map')).toBe('map');
    expect(pluralWord(2, 'is', 'are')).toBe('are');
    expect(plural(3, 'deleted map')).toBe('3 deleted maps');
    expect(plural(1, 'person', 'people')).toBe('1 person');
    expect(pluralCount(1234, 'photo')).toBe('1,234 photos');
    expect(pluralCount(undefined, 'view')).toBe('0 views');
  });
});
