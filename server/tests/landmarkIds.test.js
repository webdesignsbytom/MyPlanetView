// A landmark's id is made from its Wikidata item (src/utils/landmarkIds.js), so a reseed
// gives every landmark the id it had before.
import { describe, expect, it } from 'vitest';
import { landmarkIdFor } from '../src/utils/landmarkIds.js';
import { isUuid } from '../src/utils/travelValidation.js';
import { LANDMARKS } from '../prisma/seed/data/landmarks.js';
import { UNESCO_LANDMARKS } from '../prisma/seed/data/landmarksUnesco.js';

describe('landmarkIdFor', () => {
  it('makes a version 5 UUID, which the routes accept', () => {
    const id = landmarkIdFor('Q243');
    expect(id).toMatch(/^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
    expect(isUuid(id)).toBe(true);
  });

  it('gives a landmark the same id every time', () => {
    expect(landmarkIdFor('Q243')).toBe(landmarkIdFor('Q243'));
    // Pinned: a change here (the namespace, the hashing) would give every landmark a new id
    // at the next seed, and every browser holding the landmark list would get 404s
    expect(landmarkIdFor('Q243')).toBe('a34865f4-185c-5644-8d3c-af404807b7d3');
  });

  it('gives every landmark in the data its own id', () => {
    const items = [...LANDMARKS, ...UNESCO_LANDMARKS].map((l) => l.wikidataId);
    const ids = new Set(items.map(landmarkIdFor));
    expect(ids.size).toBe(items.length);
    expect(items.length).toBe(1366);
  });

  it('refuses anything but a Wikidata item', () => {
    for (const bad of ['', 'Q', 'Q0', 'q243', ' Q243', 'Q243 ', 'P243', '243', 243, null, undefined]) {
      expect(() => landmarkIdFor(bad), String(bad)).toThrow(/Wikidata item/);
    }
  });
});
