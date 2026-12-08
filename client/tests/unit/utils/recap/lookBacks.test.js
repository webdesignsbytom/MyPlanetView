import { describe, expect, it } from 'vitest';
import {
  BIRTHDAY_DAYS,
  birthdayIn,
  birthdayReviewFor,
  lookBackDue,
  newYearReviewYear,
  ownTraveller,
  shownSettingFor,
} from '@/utils/recap/lookBacks';
import { DEFAULT_MAP_SETTINGS } from '@/utils/map/mapSettings';

// The looks back at a year of travel (8 Dec 2026, the user's wish: a New Year pop-up of last
// year's travel, the same on a birthday, each with a switch)

describe('newYearReviewYear', () => {
  it('is last year all through January, and nothing the rest of the year', () => {
    expect(newYearReviewYear('2027-01-01')).toBe(2026);
    expect(newYearReviewYear('2027-01-31')).toBe(2026);
    expect(newYearReviewYear('2027-02-01')).toBeNull();
    expect(newYearReviewYear('2026-12-31')).toBeNull();
    expect(newYearReviewYear('not a day')).toBeNull();
  });
});

describe('birthdays', () => {
  it('keeps 29 February on the 28th in other years', () => {
    expect(birthdayIn(2027, '1992-02-29')).toBe('2027-02-28');
    expect(birthdayIn(2028, '1992-02-29')).toBe('2028-02-29');
    expect(birthdayIn(2027, '1990-01-14')).toBe('2027-01-14');
  });

  it('is due on the day and the six after it, covering the year since the last one', () => {
    expect(BIRTHDAY_DAYS).toBe(7);
    const due = { year: 2026, age: 36, from: '2025-01-14', to: '2026-01-14' };
    expect(birthdayReviewFor('1990-01-14', '2026-01-14')).toEqual(due);
    expect(birthdayReviewFor('1990-01-14', '2026-01-20')).toEqual(due);
    expect(birthdayReviewFor('1990-01-14', '2026-01-21')).toBeNull();
    expect(birthdayReviewFor('1990-01-14', '2026-01-13')).toBeNull();
    // A date of birth as a timestamp is read as its day
    expect(birthdayReviewFor('1990-01-14T00:00:00.000Z', '2026-01-15')).toEqual(due);
  });

  it('runs on into the New Year', () => {
    expect(birthdayReviewFor('1980-12-30', '2027-01-03')).toEqual({ year: 2026, age: 46, from: '2025-12-30', to: '2026-12-30' });
  });

  it('a first birthday covers the year since the birth; none before it', () => {
    expect(birthdayReviewFor('2025-03-10', '2026-03-10')).toEqual({ year: 2026, age: 1, from: '2025-03-10', to: '2026-03-10' });
    expect(birthdayReviewFor('2026-03-10', '2026-03-12')).toBeNull();
  });

  it('a 29 February birthday, in a year without one', () => {
    expect(birthdayReviewFor('1992-02-29', '2027-02-28')).toEqual({ year: 2027, age: 35, from: '2026-02-28', to: '2027-02-28' });
    expect(birthdayReviewFor('1992-02-29', '2028-03-01')).toEqual({ year: 2028, age: 36, from: '2027-02-28', to: '2028-02-29' });
  });

  it('needs a date of birth', () => {
    expect(birthdayReviewFor(null, '2026-01-14')).toBeNull();
    expect(birthdayReviewFor('', '2026-01-14')).toBeNull();
  });
});

describe('lookBackDue', () => {
  const charlie = { name: 'Charlie', birthDate: '1990-01-14' };
  const settings = (over = {}) => ({ ...DEFAULT_MAP_SETTINGS, ...over });

  it('in January, last year first; a birthday then waits for its setting', () => {
    expect(lookBackDue({ day: '2026-01-16', settings: settings(), traveller: charlie })).toEqual({ kind: 'newYear', year: 2025, shownYear: 2026 });
    expect(lookBackDue({ day: '2026-01-16', settings: settings({ newYearReviewShown: 2026 }), traveller: charlie })).toEqual({
      kind: 'birthday',
      from: '2025-01-14',
      to: '2026-01-14',
      age: 36,
      name: 'Charlie',
      shownYear: 2026,
    });
    expect(lookBackDue({ day: '2026-01-16', settings: settings({ newYearReviewShown: 2026, birthdayReviewShown: 2026 }), traveller: charlie })).toBeNull();
  });

  it('each stays away while its switch is off', () => {
    expect(lookBackDue({ day: '2026-01-16', settings: settings({ showNewYearReview: false }), traveller: charlie })?.kind).toBe('birthday');
    expect(lookBackDue({ day: '2026-01-16', settings: settings({ showNewYearReview: false, showBirthdayReview: false }), traveller: charlie })).toBeNull();
  });

  it('last year’s setting doesn’t count this year', () => {
    expect(lookBackDue({ day: '2027-01-02', settings: settings({ newYearReviewShown: 2026 }) })).toEqual({ kind: 'newYear', year: 2026, shownYear: 2027 });
  });

  it('the rest of the year, only on a birthday, with a date of birth', () => {
    expect(lookBackDue({ day: '2026-06-05', settings: settings(), traveller: { name: 'Sam', birthDate: '1996-06-03' } })?.kind).toBe('birthday');
    expect(lookBackDue({ day: '2026-06-05', settings: settings(), traveller: { name: 'Sam', birthDate: null } })).toBeNull();
    expect(lookBackDue({ day: '2026-06-05', settings: settings() })).toBeNull();
  });

  it('keeps each to once a year by its own setting', () => {
    expect(shownSettingFor({ kind: 'newYear' })).toBe('newYearReviewShown');
    expect(shownSettingFor({ kind: 'birthday' })).toBe('birthdayReviewShown');
  });
});

describe('ownTraveller', () => {
  it('is the viewer’s own on the map', () => {
    const map = { travellers: [{ id: 'a', userId: 'u2' }, { id: 'b', userId: 'u1' }, { id: 'c', userId: null }] };
    expect(ownTraveller(map, 'u1').id).toBe('b');
    expect(ownTraveller(map, 'u3')).toBeNull();
    expect(ownTraveller(map, null)).toBeNull();
    expect(ownTraveller({}, 'u1')).toBeNull();
  });
});
