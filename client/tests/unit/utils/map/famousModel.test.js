// A place's most famous landmark model (utils/map/famousModel.js), for its postcard and its
// scrapbook postage stamp.
import { describe, expect, it } from 'vitest';
import { famousModel } from '@/utils/map/famousModel';
import { modelsForPlace } from '@/utils/map/celebrationModels';

describe('famousModel', () => {
  it('is the landmark the country’s guide lists first, not just the tallest', () => {
    expect(famousModel('JP')).toMatchObject({ id: 'mount-fuji', name: 'Mount Fuji' });
    expect(famousModel('FR')).toMatchObject({ id: 'eiffel-tower' });
  });

  it('is one of the place’s own models', () => {
    for (const code of ['IT', 'EG', 'US', 'IN', 'PE', 'CN']) {
      const model = famousModel(code);
      expect(model, code).toBeTruthy();
      expect(modelsForPlace(code, Infinity).map((m) => m.id), code).toContain(model.id);
    }
  });

  it('is null for a place with no model', () => {
    expect(famousModel('ZZ')).toBeNull();
  });
});
