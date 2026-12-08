// A whole day of the daily landmark: today's model loaded, guesses judged and kept, the name as a
// hint after three misses, the result, and the first and last guesses counted (never which).
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen } from '@testing-library/react';
import DailyLandmark from '@/components/daily/DailyLandmark';
import { DAILY_STORAGE_KEY, forgetDailyPlays } from '@/hooks/useDailyPlays';
import { loadDailyModels } from '@/utils/daily/dailyModels';
import { trackDailyFinished, trackDailyStarted } from '@/utils/analytics/siteActions';
import { dailyModelId } from '@/utils/daily/dailyRules';
import { renderPage } from '../../pages/renderPage';

// Landmark #2 (10 Dec 2026), a model in Finland's place so the test knows its answer
const TODAY = new Date('2026-12-10T12:00:00Z');
const MODEL = { id: dailyModelId(2), name: 'Test Castle', latitude: 61.06, longitude: 26.64, maps: ['FI'], landmark: 'Q1', aspect: 1, images: { 160: '/m-160.webp', 320: '/m-320.webp' } };

vi.mock('@/utils/daily/dailyModels', async (importOriginal) => ({ ...(await importOriginal()), loadDailyModels: vi.fn() }));
vi.mock('@/utils/analytics/siteActions', () => ({ trackDailyStarted: vi.fn(), trackDailyFinished: vi.fn() }));
vi.mock('@/components/daily/DailyLandmarkAbout', () => ({ default: ({ model }) => <div data-about-stub={model.id} /> }));

const guess = (name) => {
  fireEvent.change(screen.getByLabelText('Which country is it in?'), { target: { value: name } });
  fireEvent.submit(document.querySelector('[data-daily-guess-form]'));
};
const hint = () => document.querySelector('[data-daily-hint]').getAttribute('data-daily-hint');

beforeEach(() => {
  vi.clearAllMocks();
  forgetDailyPlays();
  vi.useFakeTimers({ toFake: ['Date'], now: TODAY });
  loadDailyModels.mockResolvedValue([MODEL]);
});
afterEach(() => vi.useRealTimers());

describe('the day’s game', () => {
  it('opens today’s landmark, never naming it', async () => {
    renderPage(<DailyLandmark />);
    const picture = await screen.findByAltText('Today’s landmark, a little 3D model');
    expect(picture.getAttribute('src')).toBe('/m-320.webp');
    expect(document.querySelector('[data-daily-number]').getAttribute('data-daily-number')).toBe('2');
    expect(screen.getByText('Landmark #2')).toBeTruthy();
    expect(document.body.textContent).not.toContain('Test Castle');
    expect(hint()).toBe('hidden');
  });

  it('is won with the right country, kept and counted', async () => {
    renderPage(<DailyLandmark />);
    await screen.findByLabelText('Which country is it in?');
    guess('Sweden');
    expect(document.querySelector('[data-daily-guess="SE"]').getAttribute('data-correct')).toBe('false');
    expect(trackDailyStarted).toHaveBeenCalledTimes(1);
    guess('Finland');
    expect(document.querySelector('[data-daily-result]').getAttribute('data-daily-result')).toBe('won');
    expect(screen.getByText('You got it in 2!')).toBeTruthy();
    expect(trackDailyStarted).toHaveBeenCalledTimes(1);
    expect(trackDailyFinished).toHaveBeenCalledWith({ won: true, guesses: 2 });
    expect(JSON.parse(localStorage.getItem(DAILY_STORAGE_KEY)).days[2].result).toBe('won');
    expect(document.querySelector('[data-about-stub]').getAttribute('data-about-stub')).toBe(MODEL.id);
    expect(screen.getByAltText('Test Castle, a little 3D model')).toBeTruthy();
    expect(screen.queryByLabelText('Which country is it in?')).toBeNull();
  });

  it('says each guess, shows the name after three misses and is lost after six', async () => {
    renderPage(<DailyLandmark />);
    await screen.findByLabelText('Which country is it in?');
    guess('Sweden');
    expect(document.querySelector('p[role="status"].sr-only').textContent).toMatch(/^Sweden: [\d,]+ km \([\d,]+ miles\) away, to the /);
    guess('Norway');
    guess('Estonia');
    expect(hint()).toBe('shown');
    expect(screen.getByText('Hint: it’s called')).toBeTruthy();
    expect(screen.getByText('Test Castle')).toBeTruthy();
    guess('Latvia');
    guess('Denmark');
    expect(trackDailyFinished).not.toHaveBeenCalled();
    guess('Iceland');
    expect(document.querySelector('[data-daily-result]').getAttribute('data-daily-result')).toBe('lost');
    expect(screen.getByText('Not this time')).toBeTruthy();
    expect(trackDailyFinished).toHaveBeenCalledWith({ won: false, guesses: 6 });
  });

  it('shows a day already played as it ended', async () => {
    localStorage.setItem(DAILY_STORAGE_KEY, JSON.stringify({ days: { 2: { guesses: [{ code: 'FI', correct: true, km: 0, direction: null }], result: 'won' } } }));
    renderPage(<DailyLandmark />);
    expect(await screen.findByText('First time!')).toBeTruthy();
    expect(trackDailyStarted).not.toHaveBeenCalled();
  });

  it('says when the landmark couldn’t load, and tries again', async () => {
    loadDailyModels.mockRejectedValueOnce(new Error('offline'));
    renderPage(<DailyLandmark />);
    expect((await screen.findByRole('alert')).textContent).toContain('couldn’t be loaded');
    fireEvent.click(screen.getByText('Try again'));
    expect(await screen.findByAltText('Today’s landmark, a little 3D model')).toBeTruthy();
  });
});
