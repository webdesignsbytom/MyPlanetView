import { describe, it, expect } from 'vitest';
import { cleanMapSettings, mapStyleOf } from '../src/utils/mapSettings.js';

describe('mapStyleOf', () => {
  it('is the map’s own style, else the owner’s, else none', () => {
    expect(mapStyleOf('starry', { style: 'old-map' })).toBe('starry');
    expect(mapStyleOf(null, { style: 'old-map' })).toBe('old-map');
    expect(mapStyleOf(null, { showGrid: true })).toBeNull();
    expect(mapStyleOf(null, null)).toBeNull();
  });

  it('skips a style taken out since it was saved', () => {
    expect(mapStyleOf('galaxy', { style: 'mono' })).toBe('mono');
    expect(mapStyleOf(null, { style: 'jupiter' })).toBeNull();
    expect(mapStyleOf(null, 'starry')).toBeNull();
  });
});

describe('cleanMapSettings', () => {
  it('keeps the known settings', () => {
    const input = {
      style: 'old-map',
      showGrid: true,
      showGridLabels: false,
      animatedSea: true,
      showCountryNames: true,
      hoverPreview: true,
      mapType: 'detailed',
      showVisited: true,
      showUnvisited: false,
      showTips: false,
      showCelebrations: false,
    };
    expect(cleanMapSettings(input)).toEqual({ ok: true, value: input });
  });

  // The celebration screen's switch (24 Nov 2026): true or false, nothing else
  it('keeps the celebrations switch, refusing a value that isn’t true or false', () => {
    expect(cleanMapSettings({ showCelebrations: true })).toEqual({ ok: true, value: { showCelebrations: true } });
    expect(cleanMapSettings({ showCelebrations: 'off' }).ok).toBe(false);
  });

  // Whether the map has shown its welcome (19 Dec 2026): true or false, nothing else
  it('keeps whether the welcome has shown, refusing a value that isn’t true or false', () => {
    expect(cleanMapSettings({ welcomeShown: true })).toEqual({ ok: true, value: { welcomeShown: true } });
    expect(cleanMapSettings({ welcomeShown: false })).toEqual({ ok: true, value: { welcomeShown: false } });
    expect(cleanMapSettings({ welcomeShown: 'yes' }).ok).toBe(false);
    expect(cleanMapSettings({ welcomeShown: 1 }).ok).toBe(false);
  });

  // The map's keyboard shortcuts' switch (13 Dec 2026, the user's idea): true or false, nothing else
  it('keeps the keyboard shortcuts’ switch, refusing a value that isn’t true or false', () => {
    expect(cleanMapSettings({ keyboardShortcuts: false })).toEqual({ ok: true, value: { keyboardShortcuts: false } });
    expect(cleanMapSettings({ keyboardShortcuts: true })).toEqual({ ok: true, value: { keyboardShortcuts: true } });
    expect(cleanMapSettings({ keyboardShortcuts: 'off' }).ok).toBe(false);
    expect(cleanMapSettings({ keyboardShortcuts: 0 }).ok).toBe(false);
  });

  // The looks back at a year of travel (8 Dec 2026, the user's wish): each a switch, and the
  // year each last showed, a whole number from 2026
  it('keeps the New Year’s and birthday’s switches and the years they last showed', () => {
    const input = { showNewYearReview: false, showBirthdayReview: true, newYearReviewShown: 2027, birthdayReviewShown: 2026 };
    expect(cleanMapSettings(input)).toEqual({ ok: true, value: input });
    expect(cleanMapSettings({ showNewYearReview: 'off' }).ok).toBe(false);
    expect(cleanMapSettings({ showBirthdayReview: 1 }).ok).toBe(false);
    for (const year of ['2027', 2025, 2026.5, true, null]) {
      expect(cleanMapSettings({ newYearReviewShown: year }).ok).toBe(false);
      expect(cleanMapSettings({ birthdayReviewShown: year }).ok).toBe(false);
    }
  });

  // The next trip's countdown and the map key (25 Nov 2026, the user's wish): true or false
  it('keeps the countdown and map key switches, refusing a value that isn’t true or false', () => {
    expect(cleanMapSettings({ showTripCountdown: false, showMapKey: false })).toEqual({
      ok: true,
      value: { showTripCountdown: false, showMapKey: false },
    });
    expect(cleanMapSettings({ showTripCountdown: 'off' }).ok).toBe(false);
    expect(cleanMapSettings({ showMapKey: 0 }).ok).toBe(false);
  });

  // The places' names in their own language and script (13 Dec 2026, the user's wish)
  it('keeps the own names switch, refusing a value that isn’t true or false', () => {
    expect(cleanMapSettings({ ownCountryNames: true })).toEqual({ ok: true, value: { ownCountryNames: true } });
    expect(cleanMapSettings({ ownCountryNames: false })).toEqual({ ok: true, value: { ownCountryNames: false } });
    expect(cleanMapSettings({ ownCountryNames: 'ja' }).ok).toBe(false);
    expect(cleanMapSettings({ ownCountryNames: 1 }).ok).toBe(false);
  });

  // The map's banner and the supporter badge on it went on 23 Dec 2026 (the user's wish): their
  // switches, still in settings saved before then, are dropped, whatever their value
  it('drops the old banner and supporter badge switches', () => {
    expect(cleanMapSettings({ showUserBanner: true, showSupporterBadge: false, showGrid: true })).toEqual({ ok: true, value: { showGrid: true } });
    expect(cleanMapSettings({ showUserBanner: 1, showSupporterBadge: 'no' })).toEqual({ ok: true, value: {} });
  });

  // The planned strings shown or hidden apart from the visited ones (25 Nov 2026)
  it('keeps the planned strings’ switch beside the strings’ own', () => {
    expect(cleanMapSettings({ showStrings: true, showPlannedStrings: false })).toEqual({ ok: true, value: { showStrings: true, showPlannedStrings: false } });
    expect(cleanMapSettings({ showPlannedStrings: 'yes' }).ok).toBe(false);
  });

  it('accepts both map types and refuses any other', () => {
    expect(cleanMapSettings({ mapType: 'regular' })).toEqual({ ok: true, value: { mapType: 'regular' } });
    expect(cleanMapSettings({ mapType: 'satellite' }).ok).toBe(false);
  });

  it('accepts the four landmark pin modes and refuses any other', () => {
    for (const mode of ['zoomed', 'always', 'stamped', 'off']) {
      expect(cleanMapSettings({ landmarkPins: mode })).toEqual({ ok: true, value: { landmarkPins: mode } });
    }
    expect(cleanMapSettings({ landmarkPins: 'some' }).ok).toBe(false);
    expect(cleanMapSettings({ landmarkPins: true }).ok).toBe(false);
  });

  // 24 Nov 2026, the user's wish: "Americans in miles always", and a choice
  it('accepts the three distance units and refuses any other', () => {
    for (const unit of ['auto', 'km', 'miles']) {
      expect(cleanMapSettings({ distanceUnit: unit })).toEqual({ ok: true, value: { distanceUnit: unit } });
    }
    expect(cleanMapSettings({ distanceUnit: 'nautical' }).ok).toBe(false);
    expect(cleanMapSettings({ distanceUnit: true }).ok).toBe(false);
    expect(cleanMapSettings({ distanceUnit: 'miles', showGrid: false })).toEqual({ ok: true, value: { distanceUnit: 'miles', showGrid: false } });
  });

  it('refuses the my_planet flags with a non-boolean value', () => {
    expect(cleanMapSettings({ showVisited: 'no' }).ok).toBe(false);
    expect(cleanMapSettings({ showUnvisited: 1 }).ok).toBe(false);
  });

  it('drops unknown keys', () => {
    expect(cleanMapSettings({ style: 'old-map', isAdmin: true, __proto__x: 1 })).toEqual({
      ok: true,
      value: { style: 'old-map' },
    });
  });

  it('accepts an empty object (nothing saved yet)', () => {
    expect(cleanMapSettings({})).toEqual({ ok: true, value: {} });
  });

  it('refuses a known key with a wrong value', () => {
    expect(cleanMapSettings({ style: 'neon' }).ok).toBe(false);
    expect(cleanMapSettings({ showGrid: 'yes' }).ok).toBe(false);
  });

  it('accepts every style, Black and white among them, and drops the old switch for it', () => {
    for (const style of ['animated', 'mono', 'old-map', 'starry', 'engraved']) {
      expect(cleanMapSettings({ style })).toEqual({ ok: true, value: { style } });
    }
    expect(cleanMapSettings({ style: 'animated', blackAndWhite: true })).toEqual({ ok: true, value: { style: 'animated' } });
  });

  // The sun and moon went on 14 Dec 2026 (the user's wish): a switch saved before then is dropped,
  // whatever its value, never a 400
  it('drops the sun and moon’s old switch', () => {
    expect(cleanMapSettings({ animatedSea: true, sunAndMoon: false })).toEqual({ ok: true, value: { animatedSea: true } });
    expect(cleanMapSettings({ sunAndMoon: 'yes' })).toEqual({ ok: true, value: {} });
  });

  it('refuses the styles taken out (Jupiter clouds and Galaxy, 16 Nov 2026)', () => {
    expect(cleanMapSettings({ style: 'jupiter' }).ok).toBe(false);
    expect(cleanMapSettings({ style: 'galaxy' }).ok).toBe(false);
    expect(cleanMapSettings({ style: 'animated' })).toEqual({ ok: true, value: { style: 'animated' } });
  });

  it('refuses anything that is not a plain object', () => {
    expect(cleanMapSettings(null).ok).toBe(false);
    expect(cleanMapSettings(['animated']).ok).toBe(false);
    expect(cleanMapSettings('animated').ok).toBe(false);
  });
});
