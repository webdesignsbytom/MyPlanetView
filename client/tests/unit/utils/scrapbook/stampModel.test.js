// What a place's postage stamp prints (utils/scrapbook/stampModel.js; 25 Dec 2026, the user:
// "replace all the stamps with posters like that"): its most famous model, with no shadow, on a
// deep shade picked for the place.
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { PLAIN_COUNTRIES } from '@/utils/map/countries';
import { famousModel } from '@/utils/map/famousModel';
import { modelPictures } from '@/utils/scrapbook/modelPictures';
import { STAMP_TEXTURES, STAMP_TINTS, stampModelFor, stampTextureFor, stampTintFor } from '@/utils/scrapbook/stampModel';
import { SCENE_NAMES } from '@/utils/scrapbook/stampScenes';

const STYLES = readFileSync(path.resolve(import.meta.dirname, '../../../../src/styles/postageStamp.css'), 'utf8');

describe('stampModelFor', () => {
  it('is the place’s most famous model, its 320 px picture with no shadow', () => {
    const model = famousModel('JP');
    expect(stampModelFor('JP')).toEqual({ url: modelPictures(model)[320], name: 'Mount Fuji' });
  });

  it('is null for a place with no model, or no place', () => {
    expect(stampModelFor('ZZ')).toBeNull();
    expect(stampModelFor(undefined)).toBeNull();
  });
});

describe('stampTintFor', () => {
  it('picks from the six deep shades: the four books’ fields, the olive bronze and the copper', () => {
    expect(STAMP_TINTS).toHaveLength(6);
    const books = [...STYLES.matchAll(/\.scrap-postage:not\(\[data-tinted\]\) \{\s*--stamp-field: var\(--([a-z-]+)\)/g)].map((match) => match[1]);
    expect(books).toHaveLength(4);
    for (const shade of books) expect(STAMP_TINTS).toContain(shade);
    expect(STAMP_TINTS).toEqual(expect.arrayContaining(['poster-gold-dark', 'atlas-ring']));
    // The brown went for red (the user: "replace the brown ones with red")
    expect(STAMP_TINTS).not.toContain('atlas-ring-dark');
  });

  it('is the same for a place every time, and spreads the countries over every shade', () => {
    expect(stampTintFor('FR')).toBe(stampTintFor('FR'));
    const counts = new Map();
    for (const country of PLAIN_COUNTRIES) {
      const tint = stampTintFor(country.code);
      expect(STAMP_TINTS).toContain(tint);
      counts.set(tint, (counts.get(tint) || 0) + 1);
    }
    expect(counts.size).toBe(STAMP_TINTS.length);
    for (const count of counts.values()) expect(count).toBeLessThan(PLAIN_COUNTRIES.length * 0.3);
  });
});

describe('stampTextureFor', () => {
  // 25 Dec 2026, the user: "need more background options for variety. cant just have these
  // horizontal lines on everything"
  it('is one of a dozen textures, the same for a place or a scene every time', () => {
    expect(STAMP_TEXTURES.length).toBeGreaterThanOrEqual(12);
    expect(new Set(STAMP_TEXTURES).size).toBe(STAMP_TEXTURES.length);
    expect(stampTextureFor('FR')).toBe(stampTextureFor('FR'));
    expect(STAMP_TEXTURES).toContain(stampTextureFor(undefined));
  });

  it('spreads the countries over every texture, and the scenes over most', () => {
    const counts = new Map();
    for (const country of PLAIN_COUNTRIES) {
      const texture = stampTextureFor(country.code);
      counts.set(texture, (counts.get(texture) || 0) + 1);
    }
    expect(counts.size).toBe(STAMP_TEXTURES.length);
    // Horizontal lines on no more than a fifth of them
    expect(counts.get('lines') || 0).toBeLessThan(PLAIN_COUNTRIES.length * 0.2);
    expect(new Set(SCENE_NAMES.map(stampTextureFor)).size).toBeGreaterThanOrEqual(9);
  });

  it('is picked apart from the shade, so a shade doesn’t always come with the same texture', () => {
    const pairs = new Set(PLAIN_COUNTRIES.map((country) => `${stampTintFor(country.code)}:${stampTextureFor(country.code)}`));
    expect(pairs.size).toBeGreaterThan(STAMP_TEXTURES.length * 2);
  });
});
