import { describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';

// What every landmark's own card says (15 Dec 2026, the user's wish: "can we not have a little
// infomation about the place instead of just saying read on wikipedia"): its own chunk, fetched
// once when a card first opens, never when the card doesn't want it.
const loads = vi.hoisted(() => ({ landmark: 0, model: 0 }));
vi.mock('@/utils/map/landmarkFacts', () => {
  loads.landmark += 1;
  return { TEXT_LICENCE: ['CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/'], LANDMARK_FACTS: { Q178124: { article: 'Surtsey', text: 'An island.' } } };
});
vi.mock('@/utils/map/landmarkModelFacts', () => {
  loads.model += 1;
  return { TEXT_LICENCE: ['CC BY-SA 4.0', ''], MODEL_FACTS: {} };
});

describe('useLandmarkFacts', () => {
  it('fetches nothing while it isn’t wanted', async () => {
    const { default: useLandmarkFacts } = await import('@/hooks/useLandmarkFacts');
    const { result } = renderHook(() => useLandmarkFacts(false));
    expect(result.current).toBeNull();
    await new Promise((done) => setTimeout(done, 20));
    expect(loads.landmark).toBe(0);
  });

  it('fetches the words once and keeps them for the session', async () => {
    const { default: useLandmarkFacts } = await import('@/hooks/useLandmarkFacts');
    const first = renderHook(() => useLandmarkFacts());
    await waitFor(() => expect(first.result.current?.LANDMARK_FACTS.Q178124.article).toBe('Surtsey'));
    // A second card has them in its first render
    const second = renderHook(() => useLandmarkFacts());
    expect(second.result.current.LANDMARK_FACTS.Q178124.text).toBe('An island.');
    expect(loads.landmark).toBe(1);
  });
});

describe('useModelFacts', () => {
  it('fetches nothing when a landmark’s own card reads the landmark’s words instead', async () => {
    const { default: useModelFacts } = await import('@/hooks/useModelFacts');
    const { result } = renderHook(() => useModelFacts(false));
    expect(result.current).toBeNull();
    await new Promise((done) => setTimeout(done, 20));
    expect(loads.model).toBe(0);
  });
});
