// Seasonal map styles (docs/API.md "Seasonal map styles"; 3 Dec 2026, the user's wish: a Christmas
// map in December and January)
import { describe, expect, it } from 'vitest';
import { isAskedYear, isSeasonStyle, parseSeasonStyle, seasonEndFor, seasonStyleView } from '../src/utils/seasonStyles.js';
import { cleanMapSettings } from '../src/utils/mapSettings.js';

const at = (iso) => new Date(iso);

describe('seasonEndFor', () => {
  it('ends a December’s season on the next 31 January, and a January’s on its own', () => {
    expect(seasonEndFor(at('2026-12-01T12:00:00Z'))).toBe('2027-01-31');
    expect(seasonEndFor(at('2026-12-31T23:00:00Z'))).toBe('2027-01-31');
    expect(seasonEndFor(at('2027-01-15T12:00:00Z'))).toBe('2027-01-31');
  });

  it('is no season from February to November', () => {
    expect(seasonEndFor(at('2027-02-10T12:00:00Z'))).toBeNull();
    expect(seasonEndFor(at('2026-07-04T12:00:00Z'))).toBeNull();
    expect(seasonEndFor(at('2026-11-15T12:00:00Z'))).toBeNull();
  });

  it('counts a day ahead or behind for someone whose own day is already, or still, in it', () => {
    // 30 November in UTC is already 1 December in Sydney
    expect(seasonEndFor(at('2026-11-30T20:00:00Z'))).toBe('2027-01-31');
    // 1 February in UTC is still 31 January in Hawaii
    expect(seasonEndFor(at('2027-02-01T06:00:00Z'))).toBe('2027-01-31');
    expect(seasonEndFor(at('2026-11-30T05:00:00Z'))).toBeNull();
    expect(seasonEndFor(at('2027-02-01T20:00:00Z'))).toBeNull();
  });
});

describe('seasonStyleView', () => {
  const chosen = { seasonStyle: 'christmas', seasonStyleUntil: at('2027-01-31T00:00:00Z') };

  it('carries the style and its last day while the season lasts', () => {
    expect(seasonStyleView(chosen, at('2026-12-20T10:00:00Z'))).toEqual({ seasonStyle: 'christmas', seasonStyleUntil: '2027-01-31' });
    expect(seasonStyleView(chosen, at('2027-02-01T06:00:00Z'))).toEqual({ seasonStyle: 'christmas', seasonStyleUntil: '2027-01-31' });
  });

  it('is none once the season is over everywhere, and never comes back the next year', () => {
    expect(seasonStyleView(chosen, at('2027-02-02T00:00:00Z'))).toEqual({ seasonStyle: null, seasonStyleUntil: null });
    expect(seasonStyleView(chosen, at('2027-12-05T00:00:00Z'))).toEqual({ seasonStyle: null, seasonStyleUntil: null });
  });

  it('is none for no style, a style taken out, or no day', () => {
    expect(seasonStyleView({ seasonStyle: null, seasonStyleUntil: null }, at('2026-12-20T00:00:00Z')).seasonStyle).toBeNull();
    expect(seasonStyleView({ seasonStyle: 'halloween', seasonStyleUntil: at('2027-01-31T00:00:00Z') }, at('2026-12-20T00:00:00Z')).seasonStyle).toBeNull();
    expect(seasonStyleView({ seasonStyle: 'christmas', seasonStyleUntil: null }, at('2026-12-20T00:00:00Z')).seasonStyle).toBeNull();
  });
});

describe('parseSeasonStyle', () => {
  const december = at('2026-12-03T12:00:00Z');

  it('takes the Christmas map in its season, until 31 January', () => {
    expect(parseSeasonStyle({ seasonStyle: 'christmas' }, december)).toEqual({
      data: { seasonStyle: 'christmas', seasonStyleUntil: new Date('2027-01-31T00:00:00.000Z') },
    });
    expect(isSeasonStyle('christmas')).toBe(true);
  });

  it('refuses it out of season, and any other name', () => {
    expect(parseSeasonStyle({ seasonStyle: 'christmas' }, at('2026-06-01T12:00:00Z'))).toEqual({ error: 'notInSeason' });
    expect(parseSeasonStyle({ seasonStyle: 'halloween' }, december)).toEqual({ error: 'invalidSeasonStyle' });
    expect(parseSeasonStyle({ seasonStyle: 7 }, december)).toEqual({ error: 'invalidSeasonStyle' });
  });

  it('ends it with null, at any time of year', () => {
    expect(parseSeasonStyle({ seasonStyle: null }, at('2026-06-01T12:00:00Z'))).toEqual({ data: { seasonStyle: null, seasonStyleUntil: null } });
  });

  it('ends it when a style is chosen, unless the same change chooses a seasonal one', () => {
    expect(parseSeasonStyle({ style: 'starry' }, december)).toEqual({ data: { seasonStyle: null, seasonStyleUntil: null } });
    expect(parseSeasonStyle({ style: 'starry', seasonStyle: 'christmas' }, december).data.seasonStyle).toBe('christmas');
  });

  it('switches the Christmas map round with a boolean only, at any time', () => {
    expect(parseSeasonStyle({ christmasSwapped: true }, at('2026-06-01T12:00:00Z'))).toEqual({ data: { christmasSwapped: true } });
    expect(parseSeasonStyle({ christmasSwapped: 'yes' }, december)).toEqual({ error: 'invalidChristmasSwapped' });
  });

  it('writes nothing when none of its fields are there', () => {
    expect(parseSeasonStyle({ name: 'Our map' }, december)).toEqual({ data: {} });
    expect(parseSeasonStyle(null, december)).toEqual({ data: {} });
  });
});

describe('the Christmas pop-up’s year (the map setting christmasAsked)', () => {
  it('is a whole year from 2026', () => {
    expect(isAskedYear(2026)).toBe(true);
    expect(isAskedYear(2031)).toBe(true);
    expect(isAskedYear(2025)).toBe(false);
    expect(isAskedYear(2026.5)).toBe(false);
    expect(isAskedYear('2026')).toBe(false);
  });

  it('is kept with the map settings, and a wrong one refuses them', () => {
    expect(cleanMapSettings({ christmasAsked: 2026, showGrid: true })).toEqual({ ok: true, value: { christmasAsked: 2026, showGrid: true } });
    expect(cleanMapSettings({ christmasAsked: true }).ok).toBe(false);
  });

  it('is never a map style: the Christmas map is the map’s own, for its season', () => {
    expect(cleanMapSettings({ style: 'christmas' }).ok).toBe(false);
  });
});
