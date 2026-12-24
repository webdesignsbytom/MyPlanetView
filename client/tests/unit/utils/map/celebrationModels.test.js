// @vitest-environment node
// The celebration screen's models (src/utils/map/celebrationModels.js): a landmark's by its
// Wikidata item, a country's from the maps that draw them.
import { describe, expect, it } from 'vitest';
import { modelById, modelForLandmark, modelsForPlace } from '@/utils/map/celebrationModels';
import { LANDMARK_MODELS } from '@/utils/map/landmarkModels';
import { LANDMARKS } from '@/dev/mock/data/landmarks';

describe('modelForLandmark', () => {
  it('finds a landmark’s model by its Wikidata item', () => {
    expect(modelForLandmark({ wikidataId: 'Q243' }).id).toBe('eiffel-tower');
    expect(modelForLandmark({ wikidataId: 'Q10344038' })?.id).toBeTruthy();
  });

  it('finds none for a landmark with no model yet, or no item', () => {
    expect(modelForLandmark({ wikidataId: 'Q1' })).toBeNull();
    expect(modelForLandmark({ name: 'Somewhere' })).toBeNull();
    expect(modelForLandmark(null)).toBeNull();
  });

  it('finds every model’s landmark in the landmark data', () => {
    const items = new Set(LANDMARKS.map((landmark) => landmark.wikidataId));
    const missing = LANDMARK_MODELS.filter((model) => model.landmark && !items.has(model.landmark)).map((model) => model.id);
    expect(missing).toEqual([]);
  });
});

describe('modelById', () => {
  it('finds the model a landmark was ticked on, one of several of the same landmark', () => {
    const arc = modelById('arc-de-triomphe');
    expect(arc.name).toBe('Arc de Triomphe');
    expect(LANDMARK_MODELS.filter((model) => model.landmark === arc.landmark).length).toBeGreaterThan(1);
  });

  it('finds none for no id or an unknown one', () => {
    expect(modelById(null)).toBeNull();
    expect(modelById('no-such-model')).toBeNull();
  });
});

describe('modelsForPlace', () => {
  it('gives a country’s models its map draws, the tallest first, at most three', () => {
    const models = modelsForPlace('FR');
    expect(models).toHaveLength(3);
    // The tallest of every model France's map draws (renders change heights: no one landmark named)
    const drawn = LANDMARK_MODELS.filter((model) => model.maps.includes('FR') && model.onMap !== false);
    expect(models[0].size).toBe(Math.max(...drawn.map((model) => model.size)));
    expect(models.every((model) => model.maps.includes('FR') && model.onMap !== false)).toBe(true);
    for (let i = 1; i < models.length; i++) expect(models[i - 1].size).toBeGreaterThanOrEqual(models[i].size);
  });

  it('leaves out a model the map doesn’t draw', () => {
    expect(modelsForPlace('FR', 10).map((model) => model.id)).not.toContain('versailles');
  });

  it('gives a UK nation its own, a region the models that stand for it, and an unknown place none', () => {
    expect(modelsForPlace('XE', 10).map((model) => model.id)).toContain('big-ben');
    // Bali (24 Dec 2026): its map is Indonesia's, its models those whose `places` name it
    const bali = modelsForPlace('XB', 10).map((model) => model.id);
    expect(bali).toContain('bali-subak');
    expect(bali.every((id) => LANDMARK_MODELS.find((model) => model.id === id).places.includes('XB'))).toBe(true);
    expect(modelsForPlace('ZZ')).toEqual([]);
  });
});
