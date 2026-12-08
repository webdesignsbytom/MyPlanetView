// The daily landmark's own card once the game is over: Wikipedia's words and facts, its photo,
// and "Mark it on your map" (ticked "been here" on your own map, or a way to start one).
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen } from '@testing-library/react';
import DailyLandmarkAbout from '@/components/daily/DailyLandmarkAbout';
import { tickLandmark } from '@/api/travelApi';
import { authValue, renderPage, signedIn } from '../../pages/renderPage';

const LANDMARKS = [{ id: 'lm-eiffel', name: 'Eiffel Tower', slug: 'eiffel-tower', countryCode: 'FR', isUnesco: false, wikidataId: 'Q243' }];
vi.mock('@/hooks/useLandmarks', () => ({ default: () => ({ landmarks: LANDMARKS, loading: false, error: null }) }));
vi.mock('@/hooks/useLandmarkPhotos', () => ({ default: () => null }));
vi.mock('@/hooks/useModelFacts', () => ({
  default: () => ({
    TEXT_LICENCE: ['CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/'],
    MODEL_FACTS: { 'eiffel-tower': { article: 'Eiffel Tower', text: 'The Eiffel Tower is a wrought-iron lattice tower in Paris.', built: '1889', height: 330 } },
  }),
}));
const defaultMap = vi.hoisted(() => ({ value: { mapId: 'map-1', noMap: false } }));
vi.mock('@/hooks/useDefaultMap', () => ({ default: () => defaultMap.value }));
vi.mock('@/api/travelApi', () => ({ tickLandmark: vi.fn() }));

const EIFFEL = { id: 'eiffel-tower', name: 'Eiffel Tower', landmark: 'Q243', latitude: 48.8583, longitude: 2.29448, maps: ['FR'], aspect: 0.5, images: { 160: '/e-160.webp', 320: '/e-320.webp' } };

const show = (auth = authValue()) => renderPage(<DailyLandmarkAbout model={EIFFEL} />, { auth });
const mark = () => document.querySelector('[data-daily-mark]');

beforeEach(() => {
  vi.clearAllMocks();
  defaultMap.value = { mapId: 'map-1', noMap: false };
});

describe('the landmark’s card', () => {
  it('says what it is, with its facts, photo and Wikipedia’s credit', () => {
    show();
    expect(document.querySelector('[data-daily-about]').getAttribute('data-daily-about')).toBe('eiffel-tower');
    expect(screen.getByText('About Eiffel Tower')).toBeTruthy();
    expect(screen.getByText('The Eiffel Tower is a wrought-iron lattice tower in Paris.')).toBeTruthy();
    const facts = document.querySelector('dl').textContent;
    expect(facts).toContain('France');
    expect(facts).toContain('1889');
    expect(screen.getByText('CC BY-SA 4.0')).toBeTruthy();
    expect(screen.getByText('Read more on Wikipedia')).toBeTruthy();
    expect(document.querySelector('figure')).toBeTruthy();
  });
});

describe('marking it on your map', () => {
  it('offers to start a map when signed out', () => {
    show();
    expect(mark().getAttribute('data-daily-mark')).toBe('signed-out');
    expect(screen.getByText('Start your map, free').getAttribute('href')).toBe('/sign-up');
  });

  it('asks an unverified account to verify first', () => {
    show(signedIn({ emailVerified: false }));
    expect(mark().getAttribute('data-daily-mark')).toBe('unverified');
  });

  it('ticks the landmark on your own map, which stamps the passport', async () => {
    tickLandmark.mockResolvedValue({});
    show(signedIn());
    expect(mark().getAttribute('data-daily-mark')).toBe('ready');
    fireEvent.click(screen.getByText('Been there? Tick it on my map'));
    expect(await screen.findByText(/Ticked on your map: Eiffel Tower is stamped in your passport\./)).toBeTruthy();
    expect(tickLandmark).toHaveBeenCalledWith('map-1', 'lm-eiffel');
    expect(mark().getAttribute('data-daily-mark')).toBe('ticked');
    expect(screen.getByText('Open your map').getAttribute('href')).toBe('/map');
  });

  it('says when the tick couldn’t be saved', async () => {
    tickLandmark.mockRejectedValue({ friendlyMessage: 'Something went wrong.' });
    show(signedIn());
    fireEvent.click(screen.getByText('Been there? Tick it on my map'));
    expect((await screen.findByRole('alert')).textContent).toBe('Something went wrong.');
    expect(mark().getAttribute('data-daily-mark')).toBe('ready');
  });

  it('offers nothing to someone with no map', () => {
    defaultMap.value = { mapId: null, noMap: true };
    show(signedIn());
    expect(mark()).toBeNull();
  });
});
