// @vitest-environment node
// The seasonal map styles (src/utils/map/seasonStyles.js; 3 Dec 2026, the user's wish: a
// Christmas map, offered the whole of December and January): the viewer's day, the season's
// end, which a map shows, the December pop-up's year, and which places wear the paper. The
// server keeps the same styles and season (server/src/utils/seasonStyles.js): compared below.
import { describe, expect, it } from 'vitest';
import {
  CHRISTMAS_STYLE,
  SEASON_STYLE_IDS,
  christmasInviteYear,
  christmasWrap,
  isAskedYear,
  isChristmasSeason,
  localDay,
  seasonEndFor,
  seasonStyleOf,
} from '@/utils/map/seasonStyles';
import * as server from '../../../../../server/src/utils/seasonStyles.js';

describe('localDay', () => {
  it('is the viewer’s own day, by their clock', () => {
    expect(localDay(new Date(2026, 11, 1, 0, 5))).toBe('2026-12-01');
    expect(localDay(new Date(2027, 0, 31, 23, 55))).toBe('2027-01-31');
    expect(localDay(new Date(2026, 1, 3))).toBe('2026-02-03');
  });
});

describe('the Christmas season', () => {
  it('is the whole of December and January', () => {
    expect(isChristmasSeason('2026-12-01')).toBe(true);
    expect(isChristmasSeason('2026-12-31')).toBe(true);
    expect(isChristmasSeason('2027-01-01')).toBe(true);
    expect(isChristmasSeason('2027-01-31')).toBe(true);
    expect(isChristmasSeason('2026-11-30')).toBe(false);
    expect(isChristmasSeason('2027-02-01')).toBe(false);
    expect(isChristmasSeason('2026-07-15')).toBe(false);
  });

  it('ends on the 31st of January after it', () => {
    expect(seasonEndFor('2026-12-01')).toBe('2027-01-31');
    expect(seasonEndFor('2026-12-31')).toBe('2027-01-31');
    expect(seasonEndFor('2027-01-10')).toBe('2027-01-31');
    expect(seasonEndFor('2027-03-10')).toBeNull();
  });
});

describe('seasonStyleOf', () => {
  const chosen = { seasonStyle: 'christmas', seasonStyleUntil: '2027-01-31' };

  it('is the map’s Christmas style through its season', () => {
    expect(seasonStyleOf(chosen, '2026-12-03')).toBe('christmas');
    expect(seasonStyleOf(chosen, '2027-01-31')).toBe('christmas');
  });

  it('is gone once the season ends, so the map is in its own style again', () => {
    expect(seasonStyleOf(chosen, '2027-02-01')).toBeNull();
    // A year later it's December again, but it was chosen for last year's season
    expect(seasonStyleOf(chosen, '2027-12-05')).toBeNull();
  });

  it('is none for a map that never chose one, or chose something unknown', () => {
    expect(seasonStyleOf({ style: 'starry' }, '2026-12-03')).toBeNull();
    expect(seasonStyleOf({ seasonStyle: 'easter', seasonStyleUntil: '2027-01-31' }, '2026-12-03')).toBeNull();
    expect(seasonStyleOf({ seasonStyle: 'christmas' }, '2026-12-03')).toBeNull();
    expect(seasonStyleOf(null, '2026-12-03')).toBeNull();
  });
});

describe('the December pop-up', () => {
  it('belongs to the year on a day in December', () => {
    expect(christmasInviteYear('2026-12-01')).toBe(2026);
    expect(christmasInviteYear('2027-12-24')).toBe(2027);
  });

  it('never asks in January (the season is nearly over) or any other month', () => {
    expect(christmasInviteYear('2027-01-02')).toBeNull();
    expect(christmasInviteYear('2026-11-30')).toBeNull();
  });

  it('never asks before 2026, a year the setting can’t keep', () => {
    expect(christmasInviteYear('2025-12-10')).toBeNull();
  });

  it('remembers its year as a whole year from 2026, as the server takes it', () => {
    expect(isAskedYear(2026)).toBe(true);
    expect(isAskedYear(2031)).toBe(true);
    for (const value of [2025, '2026', 2026.5, null, true, 10000]) {
      expect(isAskedYear(value)).toBe(false);
      expect(server.isAskedYear(value)).toBe(false);
    }
    expect(server.isAskedYear(2026)).toBe(true);
  });
});

describe('christmasWrap', () => {
  it('wraps the places been to, or switched round, the places not been to', () => {
    expect(christmasWrap({})).toBe('visited');
    expect(christmasWrap({ christmasSwapped: false })).toBe('visited');
    expect(christmasWrap({ christmasSwapped: true })).toBe('unvisited');
    expect(christmasWrap(null)).toBe('visited');
  });
});

describe('the server’s rules', () => {
  it('has the same seasonal styles', () => {
    expect([...SEASON_STYLE_IDS]).toEqual([...server.SEASON_STYLES]);
    expect(CHRISTMAS_STYLE).toBe('christmas');
  });

  it('ends the season on the same day, from the middle of each day of the year', () => {
    for (let day = new Date(Date.UTC(2026, 0, 1, 12)); day < new Date(Date.UTC(2027, 0, 1, 12)); day = new Date(day.getTime() + 86400000)) {
      const iso = day.toISOString().slice(0, 10);
      // The server allows 14 hours either side for time zones: at midday UTC a day in the season is
      // the season's for both, and only the edges (30 November, 1 February) may differ
      if (iso.endsWith('-11-30') || iso.endsWith('-02-01')) continue;
      expect(server.seasonEndFor(day)).toBe(seasonEndFor(iso));
    }
  });
});
