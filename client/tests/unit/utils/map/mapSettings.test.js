// @vitest-environment node
// A person's map settings (src/utils/map/mapSettings.js): the defaults, the switches as
// Settings groups them, and cleanMapSettings, which keeps only known keys of the right type.
// The server keeps the same keys (server/src/utils/mapSettings.js): compared below.
import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  DEFAULT_MAP_SETTINGS,
  LANDMARK_PIN_MODES,
  LANDMARK_PIN_MODE_IDS,
  MAP_SETTINGS_STORAGE_KEY,
  MAP_SETTING_GROUPS,
  MAP_SETTING_TOGGLES,
  SHOWN_YEAR_KEYS,
  cleanMapSettings,
  keptMapSettings,
} from '@/utils/map/mapSettings';
import { MAP_STYLE_IDS } from '@/utils/map/mapStyles';
import { MAP_TYPE_IDS } from '@/utils/map/mapTypes';
import * as server from '../../../../../server/src/utils/mapSettings.js';

describe('the defaults', () => {
  // Detailed since 2 Jan 2027 (the user's wish; it was Regular)
  it('open the World map, Detailed, with only the passport’s landmark pins', () => {
    expect(DEFAULT_MAP_SETTINGS.style).toBe('animated');
    expect(DEFAULT_MAP_SETTINGS.mapType).toBe('detailed');
    expect(DEFAULT_MAP_SETTINGS.landmarkPins).toBe('stamped');
  });

  // The lines' labels and the country names on since 2 Jan 2027 (the user's wish)
  it('switch every feature on but the countries’ own names, and haven’t asked about countries yet', () => {
    const off = Object.entries(DEFAULT_MAP_SETTINGS)
      .filter(([, value]) => value === false)
      .map(([key]) => key);
    expect(off.sort()).toEqual(['countriesAsked', 'ownCountryNames', 'welcomeShown']);
  });

  it('keep the browser’s copy under one key', () => {
    expect(MAP_SETTINGS_STORAGE_KEY).toBe('myPlanetViewMapSettings');
  });
});

describe('the switches', () => {
  it('each have a default and a group Settings shows', () => {
    const groups = new Set(MAP_SETTING_GROUPS.map((group) => group.id));
    for (const toggle of MAP_SETTING_TOGGLES) {
      expect(typeof DEFAULT_MAP_SETTINGS[toggle.key], toggle.key).toBe('boolean');
      expect(groups.has(toggle.group), toggle.key).toBe(true);
      expect(toggle.label, toggle.key).toBeTruthy();
    }
  });

  it('are every true-or-false setting but countriesAsked and welcomeShown, which aren’t switches, and the free month, which has its own section', () => {
    const booleans = Object.keys(DEFAULT_MAP_SETTINGS).filter((key) => typeof DEFAULT_MAP_SETTINGS[key] === 'boolean');
    const toggles = MAP_SETTING_TOGGLES.map((toggle) => toggle.key);
    expect(booleans.filter((key) => !toggles.includes(key))).toEqual(['countriesAsked', 'welcomeShown', 'offerFreeMonth']);
    expect(new Set(toggles).size).toBe(toggles.length);
  });

  // The keyboard shortcuts' switch too (13 Dec 2026, the user's idea), on to start with
  it('put the tips, the celebrations and the keyboard shortcuts under Help (24 Nov 2026)', () => {
    expect(MAP_SETTING_TOGGLES.filter((toggle) => toggle.group === 'help').map((toggle) => toggle.key)).toEqual(['showTips', 'showCelebrations', 'keyboardShortcuts']);
    expect(DEFAULT_MAP_SETTINGS.showCelebrations).toBe(true);
    expect(DEFAULT_MAP_SETTINGS.keyboardShortcuts).toBe(true);
    expect(MAP_SETTING_TOGGLES.find((toggle) => toggle.key === 'keyboardShortcuts').label).toBe('Keyboard shortcuts');
    expect(cleanMapSettings({ keyboardShortcuts: false }).keyboardShortcuts).toBe(false);
    expect(cleanMapSettings({ keyboardShortcuts: 'off' }).keyboardShortcuts).toBe(true);
  });

  // The looks back at a year of travel (8 Dec 2026, the user's wish: each with a switch)
  it('put the looks back at a year under “Looking back”, both on to start with', () => {
    expect(MAP_SETTING_GROUPS.find((group) => group.id === 'lookBack')?.legend).toBe('Looking back');
    expect(MAP_SETTING_TOGGLES.filter((toggle) => toggle.group === 'lookBack').map((toggle) => [toggle.key, toggle.label])).toEqual([
      ['showNewYearReview', 'Your last year of travel, at New Year'],
      ['showBirthdayReview', 'Your year of travel, on your birthday'],
    ]);
    expect(DEFAULT_MAP_SETTINGS.showNewYearReview).toBe(true);
    expect(DEFAULT_MAP_SETTINGS.showBirthdayReview).toBe(true);
  });

  it('every group has a switch', () => {
    for (const group of MAP_SETTING_GROUPS) expect(MAP_SETTING_TOGGLES.some((toggle) => toggle.group === group.id), group.id).toBe(true);
  });

  it('lock the grid and names on for the Detailed type', () => {
    const detailed = MAP_SETTING_TOGGLES.filter((toggle) => toggle.detailed).map((toggle) => toggle.key);
    expect(detailed).toEqual(['showGrid', 'showGridLabels', 'showCountryNames']);
    // Phones have no map key, and no keyboard
    expect(MAP_SETTING_TOGGLES.filter((toggle) => toggle.notOnPhones).map((toggle) => toggle.key)).toEqual(['showMapKey', 'keyboardShortcuts']);
  });

  // 25 Nov 2026, the user's wish: the next trip's countdown and the map key can be turned off
  it('switch the next trip’s countdown and the map key, both on to start with', () => {
    const byKey = Object.fromEntries(MAP_SETTING_TOGGLES.map((toggle) => [toggle.key, toggle]));
    expect(byKey.showTripCountdown).toMatchObject({ label: 'Countdown to your next trip', group: 'countries' });
    expect(byKey.showMapKey).toMatchObject({ label: 'Map key', group: 'map' });
    expect(DEFAULT_MAP_SETTINGS.showTripCountdown).toBe(true);
    expect(DEFAULT_MAP_SETTINGS.showMapKey).toBe(true);
  });

  // 13 Dec 2026, the user's wish: country names in their own language and script, off to start with
  it('switch the places’ own names under Map details, after the names, off to start with and never locked', () => {
    const keys = MAP_SETTING_TOGGLES.map((toggle) => toggle.key);
    expect(keys.indexOf('ownCountryNames')).toBe(keys.indexOf('showCountryNames') + 1);
    const toggle = MAP_SETTING_TOGGLES.find((entry) => entry.key === 'ownCountryNames');
    expect(toggle).toEqual({ key: 'ownCountryNames', label: 'Country names in their own language', group: 'map' });
    expect(DEFAULT_MAP_SETTINGS.ownCountryNames).toBe(false);
    expect(cleanMapSettings({ ownCountryNames: true }).ownCountryNames).toBe(true);
    expect(cleanMapSettings({ ownCountryNames: 'yes' }).ownCountryNames).toBe(false);
  });

  it('offer four landmark pin modes', () => {
    expect(LANDMARK_PIN_MODE_IDS).toEqual(['zoomed', 'always', 'stamped', 'off']);
    expect(LANDMARK_PIN_MODES.every((mode) => mode.label)).toBe(true);
  });
});

describe('the server keeps the same keys', () => {
  it('has the same styles, map types and landmark pin modes', () => {
    expect(MAP_STYLE_IDS).toEqual([...server.MAP_STYLES]);
    expect(MAP_TYPE_IDS).toEqual([...server.MAP_TYPES]);
    expect(LANDMARK_PIN_MODE_IDS).toEqual([...server.LANDMARK_PIN_MODES]);
  });

  it('has the same true-or-false settings', () => {
    const booleans = Object.keys(DEFAULT_MAP_SETTINGS).filter((key) => typeof DEFAULT_MAP_SETTINGS[key] === 'boolean');
    expect(booleans.sort()).toEqual([...server.MAP_SETTING_FLAGS].sort());
  });
});

describe('cleanMapSettings', () => {
  it('gives the defaults for nothing, or for anything that isn’t an object', () => {
    for (const value of [undefined, null, 'starry', 42, true]) expect(cleanMapSettings(value)).toEqual(DEFAULT_MAP_SETTINGS);
  });

  it('gives a new object each time, never the defaults themselves', () => {
    const clean = cleanMapSettings({});
    clean.style = 'starry';
    expect(DEFAULT_MAP_SETTINGS.style).toBe('animated');
  });

  it('keeps the known settings', () => {
    const input = {
      style: 'old-map',
      mapType: 'detailed',
      landmarkPins: 'off',
      distanceUnit: 'miles',
      showGrid: false,
      showGridLabels: true,
      animatedSea: false,
      showCountryNames: true,
      ownCountryNames: true,
      hoverPreview: false,
      showVisited: false,
      showUnvisited: false,
      showAntarctica: false,
      showMoments: false,
      showGoalTag: false,
      showTripCountdown: false,
      showMapKey: false,
      showStrings: false,
      showPlannedStrings: false,
      showTips: false,
      showCelebrations: false,
      keyboardShortcuts: false,
      showNewYearReview: false,
      showBirthdayReview: false,
      countriesAsked: true,
      welcomeShown: true,
      offerFreeMonth: false,
      newYearReviewShown: 2027,
      birthdayReviewShown: 2026,
    };
    expect(cleanMapSettings(input)).toEqual(input);
  });

  // The sun and moon went on 14 Dec 2026 (the user's wish): their switch, saved in this browser or
  // the profile before then, is dropped, and Settings has none
  it('drops the sun and moon’s old switch, and has none of its own', () => {
    expect(cleanMapSettings({ sunAndMoon: true })).not.toHaveProperty('sunAndMoon');
    expect(DEFAULT_MAP_SETTINGS).not.toHaveProperty('sunAndMoon');
    expect(MAP_SETTING_TOGGLES.map((toggle) => toggle.key)).not.toContain('sunAndMoon');
    expect(MAP_SETTING_TOGGLES.filter((toggle) => toggle.group === 'sky').map((toggle) => toggle.key)).toEqual(['animatedSea', 'hoverPreview']);
  });

  it('fills in what’s missing from the defaults', () => {
    expect(cleanMapSettings({ showGrid: false })).toEqual({ ...DEFAULT_MAP_SETTINGS, showGrid: false });
  });

  it('drops unknown keys', () => {
    const clean = cleanMapSettings(JSON.parse('{"showGrid":false,"theme":"dark","__proto__":{"style":"starry"}}'));
    expect(clean).not.toHaveProperty('theme');
    expect(clean.style).toBe('animated');
    expect(clean.showGrid).toBe(false);
  });

  it('falls back to the default for a value of the wrong kind', () => {
    const clean = cleanMapSettings({ showGrid: 'yes', showTips: 0, showCelebrations: 'no', countriesAsked: 'true', mapType: 'satellite', landmarkPins: true });
    expect(clean.showGrid).toBe(true);
    expect(clean.showTips).toBe(true);
    expect(clean.showCelebrations).toBe(true);
    expect(clean.countriesAsked).toBe(false);
    expect(clean.mapType).toBe('detailed');
    expect(clean.landmarkPins).toBe('stamped');
  });

  it('opens a style taken out since as the World map', () => {
    expect(cleanMapSettings({ style: 'jupiter' }).style).toBe('animated');
    expect(cleanMapSettings({ style: 'galaxy' }).style).toBe('animated');
  });

  it('keeps every style, map type and pin mode there is', () => {
    for (const style of MAP_STYLE_IDS) expect(cleanMapSettings({ style }).style).toBe(style);
    for (const mapType of MAP_TYPE_IDS) expect(cleanMapSettings({ mapType }).mapType).toBe(mapType);
    for (const landmarkPins of LANDMARK_PIN_MODE_IDS) expect(cleanMapSettings({ landmarkPins }).landmarkPins).toBe(landmarkPins);
  });

  describe('the old Black and white switch', () => {
    it('opens as the Black and white style over the World map', () => {
      expect(cleanMapSettings({ blackAndWhite: true }).style).toBe('mono');
      expect(cleanMapSettings({ blackAndWhite: true, style: 'animated' }).style).toBe('mono');
      // A style taken out since is the World map, so the switch still turns it grey
      expect(cleanMapSettings({ blackAndWhite: true, style: 'galaxy' }).style).toBe('mono');
    });

    it('leaves any other style as it was', () => {
      expect(cleanMapSettings({ blackAndWhite: true, style: 'old-map' }).style).toBe('old-map');
      expect(cleanMapSettings({ blackAndWhite: true, style: 'starry' }).style).toBe('starry');
    });

    it('does nothing when off, or when it isn’t true', () => {
      expect(cleanMapSettings({ blackAndWhite: false }).style).toBe('animated');
      expect(cleanMapSettings({ blackAndWhite: 'true' }).style).toBe('animated');
    });

    it('is dropped from the settings', () => {
      expect(cleanMapSettings({ blackAndWhite: true })).not.toHaveProperty('blackAndWhite');
    });
  });

  // The map's banner and the supporter badge on it went on 23 Dec 2026 (the user's wish): their
  // switches, saved in this browser or the profile before then, are dropped, and Settings has none
  it('drops the banner’s and the supporter badge’s old switches, and has none of its own', () => {
    const cleaned = cleanMapSettings({ showUserBanner: false, showSupporterBadge: false });
    expect(cleaned).not.toHaveProperty('showUserBanner');
    expect(cleaned).not.toHaveProperty('showSupporterBadge');
    expect(DEFAULT_MAP_SETTINGS).not.toHaveProperty('showUserBanner');
    expect(DEFAULT_MAP_SETTINGS).not.toHaveProperty('showSupporterBadge');
    expect(MAP_SETTING_TOGGLES.map((toggle) => toggle.key)).not.toContain('showUserBanner');
    expect(MAP_SETTING_TOGGLES.some((toggle) => 'wideOnly' in toggle)).toBe(false);
  });

  // The free month a shared map offers someone signed out (10 Dec 2026, job 3): on unless off
  it('keeps the free month from a shared map on unless it’s turned off', () => {
    expect(DEFAULT_MAP_SETTINGS.offerFreeMonth).toBe(true);
    expect(cleanMapSettings({ offerFreeMonth: false }).offerFreeMonth).toBe(false);
    expect(cleanMapSettings({ offerFreeMonth: 'no' }).offerFreeMonth).toBe(true);
  });

  it('keeps whether “Where have you been?” has been asked', () => {
    expect(cleanMapSettings({ countriesAsked: true }).countriesAsked).toBe(true);
    expect(cleanMapSettings({ countriesAsked: false }).countriesAsked).toBe(false);
    expect(cleanMapSettings({}).countriesAsked).toBe(false);
  });

  // The welcome (19 Dec 2026): once per account
  it('keeps whether the welcome has shown, false to start with', () => {
    expect(cleanMapSettings({ welcomeShown: true }).welcomeShown).toBe(true);
    expect(cleanMapSettings({ welcomeShown: false }).welcomeShown).toBe(false);
    expect(cleanMapSettings({}).welcomeShown).toBe(false);
    expect(cleanMapSettings({ welcomeShown: 'yes' }).welcomeShown).toBe(false);
  });

  // The December pop-up "Try the Christmas theme" (3 Dec 2026): the year it last asked
  it('keeps the year the Christmas map was offered, a whole year from 2026, as the server does', () => {
    expect(cleanMapSettings({ christmasAsked: 2026 }).christmasAsked).toBe(2026);
    expect(cleanMapSettings({}).christmasAsked).toBeUndefined();
    for (const christmasAsked of ['2026', 2025, 2026.5, true]) {
      expect(cleanMapSettings({ christmasAsked }).christmasAsked).toBeUndefined();
      expect(server.cleanMapSettings({ christmasAsked }).ok).toBe(false);
    }
    expect(server.cleanMapSettings({ christmasAsked: 2026 })).toMatchObject({ value: { christmasAsked: 2026 } });
  });

  // The looks back at a year (8 Dec 2026): the year each last showed, as the server keeps them
  it('keeps the year each look back last showed, a whole year from 2026, as the server does', () => {
    expect(SHOWN_YEAR_KEYS).toEqual(['newYearReviewShown', 'birthdayReviewShown']);
    for (const key of SHOWN_YEAR_KEYS) {
      expect(cleanMapSettings({ [key]: 2027 })[key], key).toBe(2027);
      expect(cleanMapSettings({})[key], key).toBeUndefined();
      for (const year of ['2026', 2025, 2026.5, true, null]) {
        expect(cleanMapSettings({ [key]: year })[key], key).toBeUndefined();
        if (year !== null) expect(server.cleanMapSettings({ [key]: year }).ok, key).toBe(false);
      }
      expect(server.cleanMapSettings({ [key]: 2027 })).toMatchObject({ value: { [key]: 2027 } });
    }
    expect(server.cleanMapSettings({ showNewYearReview: false, showBirthdayReview: true })).toMatchObject({ value: { showNewYearReview: false, showBirthdayReview: true } });
  });
});

// What this browser kept: the map's first paint, and its loading screen before the map page's
// code has arrived (MapLoadingScreen; 13 Dec 2026)
describe('keptMapSettings', () => {
  afterEach(() => vi.unstubAllGlobals());
  const keep = (stored) => vi.stubGlobal('window', { localStorage: { getItem: (key) => (key === MAP_SETTINGS_STORAGE_KEY ? stored : null) } });

  it('reads this browser’s copy, cleaned', () => {
    keep(JSON.stringify({ style: 'mono', mapType: 'nonsense' }));
    expect(keptMapSettings()).toEqual({ ...DEFAULT_MAP_SETTINGS, style: 'mono' });
  });

  it('gives the defaults with nothing kept, a broken copy, or storage blocked', () => {
    keep(null);
    expect(keptMapSettings()).toEqual(DEFAULT_MAP_SETTINGS);
    keep('{not json');
    expect(keptMapSettings()).toEqual(DEFAULT_MAP_SETTINGS);
    vi.stubGlobal('window', {
      get localStorage() {
        throw new Error('SecurityError');
      },
    });
    expect(keptMapSettings()).toEqual(DEFAULT_MAP_SETTINGS);
  });
});
