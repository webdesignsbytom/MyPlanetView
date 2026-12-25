import { describe, expect, it } from 'vitest';

import * as server from '../../../../../server/src/utils/dates.js';
import {
  DATE_ONLY,
  addDays,
  dayAndMonth,
  dayStartOf,
  daysBetween,
  daysSpanned,
  formatDay,
  formatDayRange,
  formatDayTime,
  formatMonth,
  formatTime,
  isDay,
  parseDay,
  toDateOnly,
} from '@/utils/functions/dates';
import { DAY_MS, HOUR_MS, MINUTE_MS } from '@/utils/functions/time';
import * as serverTime from '../../../../../server/src/utils/time.js';

describe('time constants', () => {
  it('are a minute, an hour and a day in ms, the same as the server’s', () => {
    expect([MINUTE_MS, HOUR_MS, DAY_MS]).toEqual([60_000, 3_600_000, 86_400_000]);
    expect([serverTime.MINUTE_MS, serverTime.HOUR_MS, serverTime.DAY_MS]).toEqual([MINUTE_MS, HOUR_MS, DAY_MS]);
  });
});

describe('day maths', () => {
  it('reads and writes days in UTC', () => {
    expect(DATE_ONLY.exec('2026-11-14').slice(1)).toEqual(['2026', '11', '14']);
    expect(parseDay('2026-11-14')).toBe(Date.UTC(2026, 10, 14));
    expect(Number.isNaN(parseDay('nope'))).toBe(true);
    expect(toDateOnly(new Date('2026-11-14T23:30:00Z'))).toBe('2026-11-14');
    expect(toDateOnly(Date.UTC(2026, 10, 14, 5))).toBe('2026-11-14');
    expect(toDateOnly('2026-11-14T09:00:00.000Z')).toBe('2026-11-14');
    expect([toDateOnly(null), toDateOnly(undefined), toDateOnly('')]).toEqual([null, null, null]);
  });

  it('knows a real calendar day', () => {
    expect(isDay('2026-11-14')).toBe(true);
    expect(isDay('2028-02-29')).toBe(true);
    expect(isDay('2026-02-29')).toBe(false);
    expect(isDay('2026-02-30')).toBe(false);
    expect(isDay('2026-13-01')).toBe(false);
    expect(isDay('2026-1-14')).toBe(false);
    expect(isDay('2026-11-14T00:00:00Z')).toBe(false);
    expect(isDay(null)).toBe(false);
    expect(isDay(20261114)).toBe(false);
  });

  it('counts and moves days', () => {
    expect(dayStartOf('2026-11-14T23:59:00Z')).toBe(Date.UTC(2026, 10, 14));
    expect(dayStartOf(new Date(Date.UTC(2026, 10, 14, 12)))).toBe(Date.UTC(2026, 10, 14));
    expect(daysBetween('2026-11-14', '2026-11-16')).toBe(2);
    expect(daysBetween('2026-11-16', '2026-11-14')).toBe(-2);
    expect(daysSpanned('2026-11-14', '2026-11-14')).toBe(1);
    expect(daysSpanned('2026-12-30', '2027-01-02')).toBe(4);
    expect(addDays('2026-11-14', 2)).toBe('2026-11-16');
    expect(addDays('2026-03-01', -1)).toBe('2026-02-28');
    expect(addDays('2026-12-31', 1)).toBe('2027-01-01');
  });
});

describe('formatDay', () => {
  it('writes a day the British way', () => {
    const uk = { us: false };
    expect(formatDay('2026-11-14', uk)).toBe('14 Nov 2026');
    expect(formatDay('2026-11-14', { ...uk, month: 'long' })).toBe('14 November 2026');
    expect(formatDay('2026-11-14', { ...uk, year: false })).toBe('14 Nov');
    expect(formatDay('2026-11-14', { ...uk, shortYear: true })).toBe('14 Nov 26');
    expect(formatDay('2026-11-14', { ...uk, weekday: 'short' })).toBe('Sat, 14 Nov 2026');
    expect(formatDay('2026-11-17', { ...uk, weekday: 'long', month: 'long', year: false })).toBe('Tuesday 17 November');
    expect(formatDay(Date.UTC(2026, 10, 14, 23), uk)).toBe('14 Nov 2026');
  });

  it('writes a day the American way: mm/dd/yyyy, or mm/dd/yy', () => {
    const us = { us: true };
    expect(formatDay('2026-11-14', us)).toBe('11/14/2026');
    expect(formatDay('2026-02-03', us)).toBe('02/03/2026');
    expect(formatDay('2026-02-03', { ...us, month: 'long' })).toBe('02/03/2026');
    expect(formatDay('2026-02-03', { ...us, shortYear: true })).toBe('02/03/26');
    expect(formatDay('2006-02-03', { ...us, shortYear: true })).toBe('02/03/06');
    expect(formatDay('2026-11-14', { ...us, weekday: 'short' })).toBe('Sat 11/14/2026');
    expect(formatDay('2026-11-14T23:30:00.000Z', us)).toBe('11/14/2026');
  });

  it('keeps the month’s word for Americans when there’s no year', () => {
    expect(formatDay('2026-11-14', { us: true, year: false })).toBe('Nov 14');
    expect(formatDay('2026-11-17', { us: true, weekday: 'long', month: 'long', year: false })).toBe('Tuesday, November 17');
  });

  it('reads a time in the viewer’s zone when asked', () => {
    const at = new Date(2026, 10, 14, 23, 30);
    expect(formatDay(at, { us: false, utc: false })).toBe('14 Nov 2026');
    expect(formatDay(at, { us: true, utc: false })).toBe('11/14/2026');
  });

  it('gives nothing for no date', () => {
    for (const value of ['', null, undefined, 'not a date']) {
      expect(formatDay(value, { us: false })).toBe('');
      expect(formatDay(value, { us: true })).toBe('');
    }
  });

  it('writes a span either way', () => {
    expect(formatDayRange('2026-06-01', '2026-06-14', { us: true })).toBe('06/01/2026 – 06/14/2026');
    expect(formatDayRange('2026-06-01', '2026-06-01', { us: true })).toBe('06/01/2026');
    expect(formatDayRange(null, '2026-06-14', { us: true })).toBe('06/14/2026');
  });
});

describe('formatTime and formatDayTime', () => {
  it('uses the 24-hour clock for most and the 12-hour clock for Americans', () => {
    expect(formatTime('2026-11-14T09:05:00Z', { us: false })).toBe('09:05');
    expect(formatTime('2026-11-14T21:05:00Z', { us: false })).toBe('21:05');
    expect(formatTime('2026-11-14T09:05:00Z', { us: true })).toBe('9:05 AM');
    expect(formatTime('2026-11-14T21:05:00Z', { us: true })).toBe('9:05 PM');
    expect(formatTime('2026-11-14T00:00:00Z', { us: true })).toBe('12:00 AM');
    expect(formatTime(null, { us: true })).toBe('');
  });

  it('puts the day and the time together', () => {
    expect(formatDayTime('2026-11-26T08:00:00Z', { us: false })).toBe('26 Nov 2026, 08:00');
    expect(formatDayTime('2026-11-26T08:00:00Z', { us: true })).toBe('11/26/2026, 8:00 AM');
    expect(formatDayTime('nope', { us: true })).toBe('');
  });
});

describe('formatMonth and dayAndMonth', () => {
  it('writes a month the same for everyone', () => {
    expect(formatMonth('2026-11')).toBe('November 2026');
    expect(formatMonth('2026-11', { month: 'short' })).toBe('Nov 2026');
    expect(formatMonth('2026-11-30')).toBe('November 2026');
    expect(formatMonth('')).toBe('');
  });

  it('orders a postmark’s day and month for the viewer', () => {
    expect(dayAndMonth(14, 'NOV', { us: false })).toBe('14 NOV');
    expect(dayAndMonth(14, 'NOV', { us: true })).toBe('NOV 14');
  });
});

describe('the server’s copy', () => {
  it('does the same sums and, by default, writes the British way', () => {
    expect(server.DATE_ONLY.source).toBe(DATE_ONLY.source);
    for (const day of ['2026-11-14', '2026-02-30', 'x']) expect(server.isDay(day)).toBe(isDay(day));
    expect(server.parseDay('2026-11-14')).toBe(parseDay('2026-11-14'));
    expect(server.toDateOnly(Date.UTC(2026, 10, 14, 5))).toBe(toDateOnly(Date.UTC(2026, 10, 14, 5)));
    expect(server.dayStartOf('2026-11-14T23:59:00Z')).toBe(dayStartOf('2026-11-14T23:59:00Z'));
    expect(server.daysBetween('2026-11-14', '2027-01-02')).toBe(daysBetween('2026-11-14', '2027-01-02'));
    expect(server.daysSpanned('2026-11-14', '2027-01-02')).toBe(daysSpanned('2026-11-14', '2027-01-02'));
    expect(server.addDays('2026-11-14', -20)).toBe(addDays('2026-11-14', -20));
    const at = '2026-11-14T21:05:00Z';
    for (const options of [{}, { month: 'long' }, { year: false }, { weekday: 'long', month: 'long', year: false }]) {
      expect(server.formatDay(at, options)).toBe(formatDay(at, { ...options, us: false }));
      expect(server.formatDay(at, { ...options, us: true })).toBe(formatDay(at, { ...options, us: true }));
    }
    expect(server.formatTime(at)).toBe(formatTime(at, { us: false }));
    expect(server.formatDayTime(at)).toBe(formatDayTime(at, { us: false }));
    expect(server.formatDayTime(at, { us: true })).toBe(formatDayTime(at, { us: true }));
  });
});
