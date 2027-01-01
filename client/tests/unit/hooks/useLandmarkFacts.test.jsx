import { beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';

// What every landmark's own card says (15 Dec 2026, the user's wish: "can we not have a little
// infomation about the place instead of just saying read on wikipedia"), and every model's card:
// a chunk per country since 2 Jan 2027 (utils/map/factChunks.js, tested with the real files in
// tests/unit/utils/map/factChunks.test.js), fetched once when a card of that country first opens,
// only that country's, never when the card doesn't want it.
const calls = vi.hoisted(() => ({ landmark: [], model: [] }));
vi.mock('@/utils/map/factChunks', () => {
  const chunks = (name, files) => {
    const kept = {};
    return {
      has: (code) => code in files,
      kept: (code) => kept[code] ?? null,
      load: (code) => {
        calls[name].push(code);
        kept[code] = files[code];
        return Promise.resolve(files[code]);
      },
    };
  };
  const TEXT_LICENCE = ['CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/'];
  return {
    landmarkFactChunks: chunks('landmark', { IS: { TEXT_LICENCE, LANDMARK_FACTS: { Q178124: { article: 'Surtsey', text: 'An island.' } } } }),
    modelFactChunks: chunks('model', { FR: { TEXT_LICENCE, MODEL_FACTS: { 'eiffel-tower': { article: 'Eiffel Tower', text: 'A tower.' } } } }),
  };
});

const SURTSEY = { id: 'l1', countryCode: 'IS', wikidataId: 'Q178124' };
const EIFFEL = { id: 'eiffel-tower', maps: ['FR'] };
const settle = () => new Promise((done) => setTimeout(done, 20));

beforeEach(() => {
  calls.landmark.length = 0;
  calls.model.length = 0;
});

describe('useLandmarkFacts', () => {
  it('fetches nothing while it isn’t wanted, or with no landmark', async () => {
    const { default: useLandmarkFacts } = await import('@/hooks/useLandmarkFacts');
    expect(renderHook(() => useLandmarkFacts(SURTSEY, false)).result.current).toBeNull();
    expect(renderHook(() => useLandmarkFacts(null)).result.current).toBeNull();
    await settle();
    expect(calls.landmark).toEqual([]);
  });

  it('fetches nothing for a country with no words', async () => {
    const { default: useLandmarkFacts } = await import('@/hooks/useLandmarkFacts');
    const { result } = renderHook(() => useLandmarkFacts({ id: 'l2', countryCode: 'AQ', wikidataId: 'Q1' }));
    await settle();
    expect(result.current).toBeNull();
    expect(calls.landmark).toEqual([]);
  });

  it('fetches its own country’s words alone, once, and keeps them for the visit', async () => {
    const { default: useLandmarkFacts } = await import('@/hooks/useLandmarkFacts');
    const first = renderHook(() => useLandmarkFacts(SURTSEY));
    expect(first.result.current).toBeNull();
    await waitFor(() => expect(first.result.current?.LANDMARK_FACTS.Q178124.article).toBe('Surtsey'));
    expect(calls.landmark).toEqual(['IS']);
    // A second card of the country has them in its first render, with no fetch
    const second = renderHook(() => useLandmarkFacts({ ...SURTSEY, id: 'l3' }));
    expect(second.result.current.LANDMARK_FACTS.Q178124.text).toBe('An island.');
    await settle();
    expect(calls.landmark).toEqual(['IS']);
  });
});

describe('useModelFacts', () => {
  it('fetches nothing when a landmark’s own card reads the landmark’s words instead, or with no model', async () => {
    const { default: useModelFacts } = await import('@/hooks/useModelFacts');
    expect(renderHook(() => useModelFacts(EIFFEL, false)).result.current).toBeNull();
    expect(renderHook(() => useModelFacts(null)).result.current).toBeNull();
    // A model on no country's map (the magnetic poles): no file, so no fetch
    expect(renderHook(() => useModelFacts({ id: 'magnetic-north-pole', maps: [] })).result.current).toBeNull();
    await settle();
    expect(calls.model).toEqual([]);
  });

  it('fetches its first map’s country’s words alone, once', async () => {
    const { default: useModelFacts } = await import('@/hooks/useModelFacts');
    const { result } = renderHook(() => useModelFacts(EIFFEL));
    await waitFor(() => expect(result.current?.MODEL_FACTS['eiffel-tower'].article).toBe('Eiffel Tower'));
    expect(calls.model).toEqual(['FR']);
    expect(renderHook(() => useModelFacts(EIFFEL)).result.current.TEXT_LICENCE[0]).toBe('CC BY-SA 4.0');
    await settle();
    expect(calls.model).toEqual(['FR']);
  });
});
