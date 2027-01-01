// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { landmarkFactChunks, modelFactChunks } from '@/utils/map/factChunks';
import { NO_COUNTRY, landmarkFactsCountry, modelFactsCountry } from '@/utils/map/factsByCountry';

// The landmarks' and the models' facts, a chunk per country (2 Jan 2027, the user's wish after the
// build's size check: a card fetches only its country's words), with the real files

describe('the facts’ chunks', () => {
  it('knows which countries have words', () => {
    expect(landmarkFactChunks.has('IS')).toBe(true);
    expect(modelFactChunks.has('FR')).toBe(true);
    expect(landmarkFactChunks.has('QQ')).toBe(false);
    expect(modelFactChunks.has(NO_COUNTRY)).toBe(false);
  });

  it('fetches one country’s words, once, and keeps them for the visit', async () => {
    expect(landmarkFactChunks.kept('IS')).toBeNull();
    const [first, second] = await Promise.all([landmarkFactChunks.load('IS'), landmarkFactChunks.load('IS')]);
    expect(second).toBe(first);
    expect(landmarkFactChunks.kept('IS')).toBe(first);
    // Surtsey, the user's example (15 Dec 2026), and nothing of another country's
    expect(first.LANDMARK_FACTS.Q178124.article).toBe('Surtsey');
    expect(first.TEXT_LICENCE[0]).toBe('CC BY-SA 4.0');
    const france = await landmarkFactChunks.load('FR');
    expect(france.LANDMARK_FACTS.Q178124).toBeUndefined();
    expect(Object.keys(first.LANDMARK_FACTS).some((item) => item in france.LANDMARK_FACTS)).toBe(false);
  });

  it('gives a model’s words from its first map’s file', async () => {
    const france = await modelFactChunks.load(modelFactsCountry({ id: 'eiffel-tower', maps: ['FR'] }));
    expect(france.MODEL_FACTS['eiffel-tower'].article).toBe('Eiffel Tower');
  });

  it('gives nothing for a country with no words, without failing', async () => {
    expect(await landmarkFactChunks.load('QQ')).toBeNull();
    expect(landmarkFactChunks.kept('QQ')).toBeNull();
  });

  it('files a landmark by its country and a model by its first map, else with no country', () => {
    expect(landmarkFactsCountry({ countryCode: 'IS' })).toBe('IS');
    expect(landmarkFactsCountry({})).toBe(NO_COUNTRY);
    expect(modelFactsCountry({ maps: ['GB', 'XE'] })).toBe('GB');
    expect(modelFactsCountry({ maps: [] })).toBe(NO_COUNTRY);
    expect(modelFactsCountry(null)).toBe(NO_COUNTRY);
  });
});
