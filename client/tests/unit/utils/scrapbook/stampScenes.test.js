// A country page's postage stamp scene (utils/scrapbook/stampScenes.js; 25 Dec 2026, the user:
// "yes pick a random one per country"): one of every scene, picked for the country, the same on
// every visit and in every book.
import { describe, expect, it } from 'vitest';
import { PLAIN_COUNTRIES } from '@/utils/map/countries';
import { SCENE_CAPTIONS, SCENE_NAMES, sceneCaption, sceneForPlace } from '@/utils/scrapbook/stampScenes';
import { stampHash } from '@/utils/scrapbook/stampHash';

describe('sceneForPlace', () => {
  it('is one of the scenes, the same for a country every time', () => {
    expect(SCENE_NAMES).toContain(sceneForPlace('FR'));
    expect(sceneForPlace('FR')).toBe(sceneForPlace('FR'));
    expect(sceneForPlace('FR', 'balloon')).toBe(sceneForPlace('FR', 'star'));
  });

  it('is the book’s own for a page with no country', () => {
    expect(sceneForPlace('', 'balloon')).toBe('balloon');
    expect(sceneForPlace(undefined)).toBe('mountains');
  });

  it('spreads the countries over nearly every scene, none on more than one in sixteen', () => {
    const counts = new Map();
    for (const country of PLAIN_COUNTRIES) {
      const scene = sceneForPlace(country.code);
      counts.set(scene, (counts.get(scene) || 0) + 1);
    }
    expect(counts.size).toBeGreaterThanOrEqual(SCENE_NAMES.length - 2);
    for (const [scene, count] of counts) expect(count, scene).toBeLessThanOrEqual(PLAIN_COUNTRIES.length / 16);
  });

  it('mostly gives neighbouring countries different scenes', () => {
    const scenes = PLAIN_COUNTRIES.map((country) => sceneForPlace(country.code));
    const same = scenes.filter((scene, i) => i > 0 && scene === scenes[i - 1]).length;
    expect(same).toBeLessThan(scenes.length * 0.1);
  });
});

describe('sceneCaption', () => {
  it('is the scene’s stamp words, the mountains’ for any other name', () => {
    expect(sceneCaption('lighthouse')).toBe(SCENE_CAPTIONS.lighthouse);
    expect(sceneCaption('nothing')).toBe('Postage');
  });
});

describe('stampHash', () => {
  it('is the same for a text every time, and differs for close texts', () => {
    expect(stampHash('FR')).toBe(stampHash('FR'));
    expect(stampHash('FR')).not.toBe(stampHash('FX'));
    expect(Number.isInteger(stampHash(undefined))).toBe(true);
  });
});
