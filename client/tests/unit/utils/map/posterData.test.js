// @vitest-environment node
// The country posters (src/utils/map/posterData.js): every entry a known place, the UK's
// nations' fallbacks, and the files' addresses. The media address is mocked.
import { readdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it, vi } from 'vitest';
import { POSTERS_BY_CODE, posterUrl, postersFor } from '@/utils/map/posterData';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';

vi.mock('@/utils/media/mediaUrl', () => ({ mediaUrlFrom: ({ objectKey }) => `https://cdn.test/${objectKey}` }));

describe('the posters', () => {
  it('are each for a place on the map', () => {
    for (const code of Object.keys(POSTERS_BY_CODE)) expect(COUNTRY_BY_CODE[code], code).toBeDefined();
  });

  it('have a file name and a width/height ratio, no name twice', () => {
    const names = [];
    for (const [code, posters] of Object.entries(POSTERS_BY_CODE)) {
      expect(posters.length, code).toBeGreaterThan(0);
      for (const { name, ratio } of posters) {
        expect(name, code).toMatch(/^[a-z0-9]+(-[a-z0-9]+)*$/);
        expect(ratio, code).toMatch(/^\d+\/\d+$/);
        names.push(name);
      }
    }
    expect(new Set(names).size).toBe(names.length);
  });

  // The public bucket's copy holds no poster nothing shows (26 Dec 2026, the user's wish: the repo
  // cleaned of old pictures; Goa's, from when it was a region, was the last): each file is a
  // poster's here or one the seeded offers show
  it('leave no file in the posters’ folder that nothing shows', () => {
    const repo = join(dirname(fileURLToPath(import.meta.url)), '../../../../..');
    const offers = JSON.parse(readFileSync(join(repo, 'server/prisma/seed/data/offers.example.json'), 'utf8'));
    const offerKeys = new Set(JSON.stringify(offers).match(/visitCountryPosters\/[a-z0-9-]+\.(avif|webp)/g).map((k) => k.split('/')[1].replace(/\.\w+$/, '')));
    const posterNames = new Set(Object.values(POSTERS_BY_CODE).flat().map(({ name }) => `${name}-800`));
    const files = readdirSync(join(repo, 'assets/media/visitCountryPosters'));
    expect(files.length).toBeGreaterThan(400);
    const leftover = files.filter((f) => !posterNames.has(f.replace(/\.\w+$/, '')) && !offerKeys.has(f.replace(/\.\w+$/, '')));
    expect(leftover).toEqual([]);
  });

  // 29 Dec 2026, the user: the posters "are only allowed to come from" Design Files/MyPlanetView/
  // posters/adventure-posters, and "never ever use the old incorrect images everywhere on the site".
  // The adventure posters are named "<code>-<title>" by images/src/tools/country-posters.mjs; the
  // old ones were the bare code ("aw"), and these are the ones it took off the site that day.
  const OLD_POSTERS = ['ai', 'as', 'aw', 'bm', 'bq-saba', 'bq-st-eustatius', 'cw', 'fo', 'gp', 'gu', 'ic', 'mq', 'ms', 'pt', 'th', 'vg', 'xk', 'yt'];
  const repo = join(dirname(fileURLToPath(import.meta.url)), '../../../../..');
  const listed = new Set(Object.values(POSTERS_BY_CODE).flat().map(({ name }) => name));

  it('are only the adventure posters, each named with its title, never an old one', () => {
    for (const name of listed) {
      expect(name, name).toMatch(/^[a-z]{2}-[a-z0-9]+(-[a-z0-9]+)*$/);
      expect(OLD_POSTERS, name).not.toContain(name);
    }
    const files = readdirSync(join(repo, 'assets/media/visitCountryPosters')).map((f) => f.replace(/-800\.\w+$/, ''));
    expect(files.filter((name) => OLD_POSTERS.includes(name))).toEqual([]);
  });

  it('are the only posters the example offers and the mock’s stand-in photos show', () => {
    const offers = readFileSync(join(repo, 'server/prisma/seed/data/offers.example.json'), 'utf8');
    const mockOffers = readFileSync(join(repo, 'client/src/dev/mock/data/offers.js'), 'utf8');
    const shown = [...`${offers}\n${mockOffers}`.matchAll(/visitCountryPosters\/([a-z0-9-]+)-800\.\w+/g)].map((m) => m[1]);
    expect(shown.length).toBeGreaterThan(0);
    expect(shown.filter((name) => !listed.has(name))).toEqual([]);
    const seed = readFileSync(join(repo, 'client/src/dev/mock/seed.js'), 'utf8');
    const standIns = [...seed.matchAll(/kind: 'asset', name: '([^']+)'/g)].map((m) => m[1]);
    expect(standIns.length).toBeGreaterThan(0);
    expect(standIns.filter((name) => !listed.has(name))).toEqual([]);
  });
});

describe('postersFor', () => {
  it('gives a place its own posters, the first the main one', () => {
    expect(postersFor('FR')).toBe(POSTERS_BY_CODE.FR);
  });

  it('gives England and Scotland the UK’s poster of them when they have none of their own', () => {
    for (const [code, name] of [
      ['XE', 'gb-england'],
      ['XC', 'gb-scotland'],
    ]) {
      const posters = postersFor(code);
      expect(posters.length, code).toBeGreaterThan(0);
      if (!POSTERS_BY_CODE[code]) expect(posters.map((p) => p.name)).toEqual([name]);
    }
  });

  it('gives nothing to a place with no poster (the placeholder card)', () => {
    expect(postersFor('ZZ')).toEqual([]);
    if (!POSTERS_BY_CODE.XW) expect(postersFor('XW')).toEqual([]);
  });
});

describe('posterUrl', () => {
  it('is the 800 px file in the posters’ folder', () => {
    expect(posterUrl('fr-paris', 'avif')).toBe('https://cdn.test/visitCountryPosters/fr-paris-800.avif');
    expect(posterUrl('fr-paris', 'webp')).toBe('https://cdn.test/visitCountryPosters/fr-paris-800.webp');
  });
});
