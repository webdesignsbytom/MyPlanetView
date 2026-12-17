// @vitest-environment node
// Kilometres or miles (24 Nov 2026, the user's wish: "we need americans in miles always", and a choice)
import { describe, expect, it } from 'vitest';
import { DISTANCE_CHOICES, DISTANCE_UNIT_IDS, MILES_PLACES, distanceUnitFor, languageCountry } from '@/utils/map/distanceUnits';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { DEFAULT_MAP_SETTINGS, cleanMapSettings } from '@/utils/map/mapSettings';
import { aboutDistance, aboutDistanceWords } from '@/utils/map/travelStatWords';

describe('distanceUnitFor', () => {
  it('is miles for a map whose home is in the United States or the UK, else kilometres', () => {
    expect(distanceUnitFor('auto', 'US')).toBe('miles');
    expect(distanceUnitFor('auto', 'XH')).toBe('miles');
    expect(distanceUnitFor('auto', 'PR')).toBe('miles');
    // The UK and each of its nations (25 Nov 2026, the user's wish)
    for (const code of ['GB', 'XE', 'XC', 'XW', 'XI']) expect(distanceUnitFor('auto', code)).toBe('miles');
    expect(distanceUnitFor('auto', 'IE')).toBe('km');
    expect(distanceUnitFor('auto', 'CA')).toBe('km');
    expect(distanceUnitFor('auto', null)).toBe('km');
    expect(distanceUnitFor(undefined, 'US')).toBe('miles');
  });

  it('follows a unit chosen, whatever the home', () => {
    expect(distanceUnitFor('km', 'US')).toBe('km');
    expect(distanceUnitFor('miles', 'FR')).toBe('miles');
    expect(distanceUnitFor('miles', null)).toBe('miles');
  });

  it('names only places on the map', () => {
    for (const code of MILES_PLACES) expect(COUNTRY_BY_CODE[code]).toBeTruthy();
  });
});

describe('languageCountry', () => {
  it('is the country the browser’s first language names, for a page with no map', () => {
    expect(languageCountry(['en-US', 'en'])).toBe('US');
    expect(languageCountry(['en-GB'])).toBe('GB');
    expect(languageCountry('fr-CA')).toBe('CA');
    // Only the first: an Indonesian browser that also reads American English isn't American
    expect(languageCountry(['id', 'en-US'])).toBeNull();
    expect(languageCountry(['en'])).toBeNull();
    expect(languageCountry([])).toBeNull();
    expect(languageCountry(undefined)).toBeNull();
    expect(languageCountry(['not a tag!'])).toBeNull();
  });

  it('gives miles in the United States and the UK while the setting is automatic', () => {
    expect(distanceUnitFor('auto', languageCountry(['en-US']))).toBe('miles');
    expect(distanceUnitFor('auto', languageCountry(['en-GB']))).toBe('miles');
    expect(distanceUnitFor('auto', languageCountry(['de-DE']))).toBe('km');
    expect(distanceUnitFor('km', languageCountry(['en-US']))).toBe('km');
  });
});

describe('the distanceUnit setting', () => {
  it('is automatic to start with, and keeps one of the three', () => {
    expect(DEFAULT_MAP_SETTINGS.distanceUnit).toBe('auto');
    expect(DISTANCE_UNIT_IDS).toEqual(['auto', 'km', 'miles']);
    expect(cleanMapSettings({ distanceUnit: 'miles' }).distanceUnit).toBe('miles');
    expect(cleanMapSettings({ distanceUnit: 'furlongs' }).distanceUnit).toBe('auto');
  });

  it('offers just the two units to choose from', () => {
    expect(DISTANCE_CHOICES).toEqual([
      { id: 'km', label: 'Kilometres' },
      { id: 'miles', label: 'Miles' },
    ]);
  });
});

describe('aboutDistance', () => {
  it('rounds the distance in its unit, the other for a note', () => {
    expect(aboutDistance(27281, 'km')).toEqual({ value: '27,300', unit: 'km', other: '17,000 miles' });
    expect(aboutDistance(27281, 'miles')).toEqual({ value: '17,000', unit: 'miles', other: '27,300 km' });
    expect(aboutDistance(27281)).toEqual({ value: '27,300', unit: 'km', other: '17,000 miles' });
    expect(aboutDistanceWords(9512, 'miles')).toBe('5,900 miles');
    expect(aboutDistanceWords(9512)).toBe('9,500 km');
    expect(aboutDistance(0, 'miles')).toEqual({ value: '0', unit: 'miles', other: '0 km' });
  });
});
