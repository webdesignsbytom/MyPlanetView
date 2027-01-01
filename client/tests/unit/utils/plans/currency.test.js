import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  CURRENCY_CHOICES,
  CURRENCY_EVENT,
  CURRENCY_KEY,
  currencyOfCountry,
  currencyOfRegion,
  currencyOfZone,
  currencyParams,
  guessCurrency,
  pickCurrency,
  pickedCurrency,
  subscribeToCurrency,
  visitorCurrency,
} from '@/utils/plans/currency';

// The setup picks pounds before every test: these clear it to see the guess
const clearPick = () => localStorage.removeItem(CURRENCY_KEY);

afterEach(() => vi.restoreAllMocks());

describe('currencyOfZone', () => {
  it('reads the currency of the places in a time zone', () => {
    expect(currencyOfZone('Europe/London')).toBe('GBP');
    expect(currencyOfZone('Europe/Jersey')).toBe('GBP');
    expect(currencyOfZone('Europe/Paris')).toBe('EUR');
    expect(currencyOfZone('Europe/Dublin')).toBe('EUR');
    expect(currencyOfZone('Atlantic/Canary')).toBe('EUR');
    expect(currencyOfZone('America/Toronto')).toBe('CAD');
    expect(currencyOfZone('Canada/Pacific')).toBe('CAD');
    expect(currencyOfZone('Australia/Sydney')).toBe('AUD');
    expect(currencyOfZone('Pacific/Norfolk')).toBe('AUD');
  });

  it('gives US dollars to every other place, and nothing to a zone that’s no place', () => {
    expect(currencyOfZone('America/New_York')).toBe('USD');
    expect(currencyOfZone('Asia/Tokyo')).toBe('USD');
    // Switzerland and Sweden aren't in the euro
    expect(currencyOfZone('Europe/Zurich')).toBe('USD');
    expect(currencyOfZone('Europe/Stockholm')).toBe('USD');
    for (const zone of ['UTC', 'Etc/GMT+3', 'GMT', '', null, undefined]) expect(currencyOfZone(zone), String(zone)).toBeNull();
  });
});

describe('currencyOfRegion', () => {
  it('reads a language’s region', () => {
    expect(currencyOfRegion('GB')).toBe('GBP');
    expect(currencyOfRegion('de')).toBe('EUR');
    expect(currencyOfRegion('CA')).toBe('CAD');
    expect(currencyOfRegion('AU')).toBe('AUD');
    expect(currencyOfRegion('US')).toBe('USD');
    expect(currencyOfRegion('JP')).toBe('USD');
    expect(currencyOfRegion('')).toBeNull();
    expect(currencyOfRegion(null)).toBeNull();
  });
});

// 27 Dec 2026, the user: the sign-up's country decides its currency
describe('currencyOfCountry', () => {
  it('names each of ours by the sign-up form’s country names, dollars for the rest', () => {
    expect(currencyOfCountry('United Kingdom')).toBe('GBP');
    expect(currencyOfCountry('Isle of Man')).toBe('GBP');
    expect(currencyOfCountry('France')).toBe('EUR');
    expect(currencyOfCountry('Holy See (Vatican City State)')).toBe('EUR');
    expect(currencyOfCountry('Canada')).toBe('CAD');
    expect(currencyOfCountry('Australia')).toBe('AUD');
    expect(currencyOfCountry('Norfolk Island')).toBe('AUD');
    expect(currencyOfCountry('Indonesia')).toBe('USD');
    expect(currencyOfCountry('United States')).toBe('USD');
  });

  it('is null with no country', () => {
    expect(currencyOfCountry('')).toBeNull();
    expect(currencyOfCountry(undefined)).toBeNull();
  });

  it('knows every name it lists from the sign-up form’s own list', async () => {
    const { COUNTRIES, COMMON_COUNTRIES } = await import('@/utils/data/countryData');
    const names = new Set([...COUNTRIES, ...COMMON_COUNTRIES]);
    for (const name of ['United Kingdom', 'Falkland Islands (Malvinas)', 'Saint Helena', 'Reunion', 'Cocos (Keeling) Islands', 'Åland Islands']) {
      expect(names.has(name), name).toBe(true);
    }
  });
});

describe('guessCurrency', () => {
  it('goes by the time zone first, then the first language’s region', () => {
    expect(guessCurrency({ timeZone: 'Europe/London', languages: ['en-US'] })).toBe('GBP');
    expect(guessCurrency({ timeZone: 'UTC', languages: ['fr-FR', 'en-GB'] })).toBe('EUR');
    expect(guessCurrency({ timeZone: 'UTC', languages: ['en-AU'] })).toBe('AUD');
    expect(guessCurrency({ timeZone: 'UTC', languages: ['en'] })).toBeNull();
    expect(guessCurrency({ timeZone: null, languages: [] })).toBeNull();
    expect(guessCurrency({ timeZone: 'UTC', languages: ['not a language!'] })).toBeNull();
  });
});

describe('the pick in this browser', () => {
  it('is what the picker kept, else the guess, else US dollars', () => {
    expect(pickedCurrency()).toBe('GBP');
    expect(visitorCurrency()).toBe('GBP');
    clearPick();
    expect(pickedCurrency()).toBeNull();
    vi.spyOn(Intl.DateTimeFormat.prototype, 'resolvedOptions').mockReturnValue({ timeZone: 'America/Toronto' });
    expect(visitorCurrency()).toBe('CAD');
    vi.restoreAllMocks();
    vi.spyOn(Intl.DateTimeFormat.prototype, 'resolvedOptions').mockReturnValue({ timeZone: 'UTC' });
    vi.spyOn(navigator, 'languages', 'get').mockReturnValue(['en']);
    expect(visitorCurrency()).toBe('USD');
  });

  it('keeps a pick, tells the page, and ignores what isn’t one of ours', () => {
    const heard = vi.fn();
    const stop = subscribeToCurrency(heard);
    pickCurrency('eur');
    expect(localStorage.getItem(CURRENCY_KEY)).toBe('EUR');
    expect(heard).toHaveBeenCalledTimes(1);
    pickCurrency('XYZ');
    expect(localStorage.getItem(CURRENCY_KEY)).toBe('EUR');
    expect(heard).toHaveBeenCalledTimes(1);
    // Another tab's pick
    window.dispatchEvent(new StorageEvent('storage', { key: CURRENCY_KEY }));
    window.dispatchEvent(new StorageEvent('storage', { key: 'something else' }));
    expect(heard).toHaveBeenCalledTimes(2);
    stop();
    window.dispatchEvent(new Event(CURRENCY_EVENT));
    expect(heard).toHaveBeenCalledTimes(2);
  });
});

describe('currencyParams', () => {
  it('sends the pick and the guess, a POST’s guess as currencyGuess', () => {
    vi.spyOn(Intl.DateTimeFormat.prototype, 'resolvedOptions').mockReturnValue({ timeZone: 'Europe/Paris' });
    expect(currencyParams()).toEqual({ currency: 'GBP', guess: 'EUR' });
    expect(currencyParams({ post: true })).toEqual({ currency: 'GBP', currencyGuess: 'EUR' });
    clearPick();
    expect(currencyParams()).toEqual({ guess: 'EUR' });
  });

  it('sends nothing when there’s no pick or guess', () => {
    clearPick();
    vi.spyOn(Intl.DateTimeFormat.prototype, 'resolvedOptions').mockReturnValue({ timeZone: 'UTC' });
    vi.spyOn(navigator, 'languages', 'get').mockReturnValue([]);
    expect(currencyParams()).toEqual({});
  });
});

describe('CURRENCY_CHOICES', () => {
  // 20 Dec 2026, the user's wish: "Make the drop down just show the price currency symbol"
  it('lists every currency as its symbol alone, as the prices write it', () => {
    expect(CURRENCY_CHOICES).toEqual([
      { value: 'GBP', label: '£' },
      { value: 'USD', label: '$' },
      { value: 'EUR', label: '€' },
      { value: 'CAD', label: 'C$' },
      { value: 'AUD', label: 'A$' },
    ]);
  });
});
