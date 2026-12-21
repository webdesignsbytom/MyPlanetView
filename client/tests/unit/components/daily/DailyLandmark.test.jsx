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
    expect(screen.getByRole('heading', { name: 'Today’s landmark' })).toBeTruthy();
    expect(document.body.textContent).not.toContain('Test Castle');
    expect(hint()).toBe('hidden');
  });

  // 19 Dec 2026, the user's wish: "a custom loading spinner like on our other screens like loading
  // the album on the map page"
  it('opens on the album’s loading stamp, the dashed ring turning round a landmark, until the model comes', async () => {
    let arrive;
    loadDailyModels.mockReturnValue(new Promise((resolve) => (arrive = resolve)));
    renderPage(<DailyLandmark />);
    const loading = document.querySelector('[data-daily-loading] [data-panel-busy]');
    expect(loading.getAttribute('role')).toBe('status');
    expect(loading.querySelector('p').textContent).toBe('Opening today’s landmark…');
    expect(loading.querySelector('[data-busy-ring]')).toBeTruthy();
    arrive([MODEL]);
    await screen.findByAltText('Today’s landmark, a little 3D model');
    expect(document.querySelector('[data-daily-loading]')).toBeNull();
  });

  it('heads the card “Guess the country” beside the number, and shows the record while it’s played', async () => {
    // Yesterday won, so today's record is already one day in
    localStorage.setItem(DAILY_STORAGE_KEY, JSON.stringify({ days: { 1: { guesses: [{ code: 'FI', correct: true, km: 0, direction: null }], result: 'won' } } }));
    renderPage(<DailyLandmark />);
    await screen.findByLabelText('Which country is it in?');
    const card = document.querySelector('[data-daily-number]');
    expect(card.getAttribute('aria-labelledby')).toBe('daily-game-title');
    expect(card.querySelector('[data-daily-header]').textContent).toBe('Guess the countryToday’s landmark');
    // The record from the first look, beside the guess box: no headline, score or countdown yet
    const play = card.querySelector('[data-daily-side="play"]');
    expect(play.querySelector('[data-daily-guess-form]')).toBeTruthy();
    expect([...play.querySelectorAll('[data-daily-stats] dd')].map((dd) => dd.textContent)).toEqual(['1', '1', '1', '1']);
    expect(card.querySelector('[data-daily-headline]')).toBeNull();
    expect(card.querySelector('[data-daily-score]')).toBeNull();
    expect(card.querySelector('[data-daily-countdown]')).toBeNull();
    guess('Sweden');
    expect(document.querySelector('[data-daily-stats]')).toBeTruthy();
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

  it('once won, lays the card out as the user drew it: the headline, then the landmark and the result', async () => {
    renderPage(<DailyLandmark />);
    await screen.findByLabelText('Which country is it in?');
    guess('Sweden');
    guess('Finland');
    const game = document.querySelector('[data-daily-game]');
    // The headline first, across the card, then the two sides
    const order = [...game.querySelectorAll('[data-daily-headline], [data-daily-side]')].map((part) => part.getAttribute('data-daily-side') ?? 'headline');
    expect(order).toEqual(['headline', 'landmark', 'play']);
    // Under the model its name and country with the country's flag (unread: the name is beside it)
    const landmark = game.querySelector('[data-daily-side="landmark"]');
    expect(landmark.querySelector('[data-daily-place]').textContent).toBe('Test Castle, Finland');
    const flag = landmark.querySelector('figcaption img');
    expect(flag.getAttribute('src')).toBe('/flags/fi.svg');
    expect(flag.getAttribute('alt')).toBe('');
    // The guesses, then the score
    expect([...landmark.querySelectorAll('[data-daily-guess]')].map((row) => row.getAttribute('data-daily-guess'))).toEqual(['SE', 'FI']);
    expect(landmark.querySelector('[data-daily-score] .sr-only').textContent).toBe('Your score: 2/6');
    // The result to share, the record (today counted) and the countdown
    const play = game.querySelector('[data-daily-side="play"]');
    expect(play.querySelector('[data-daily-share-text]').textContent).toContain('Daily landmark, 10 Dec 2026: 2/6');
    expect([...play.querySelectorAll('[data-daily-stats] dd')].map((dd) => dd.textContent)).toEqual(['1', '1', '1', '1']);
    expect(play.querySelector('[data-daily-countdown]').textContent).toMatch(/^Next landmark in \d\d:\d\d:\d\d/);
  });

  it('says each guess, shows the name after three misses and is lost after six', async () => {
    renderPage(<DailyLandmark />);
    await screen.findByLabelText('Which country is it in?');
    guess('Sweden');
    expect(document.querySelector('p[role="status"].sr-only').textContent).toMatch(/^Sweden: [\d,]+ km away, to the /);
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

  it('lists the games played under the game, today’s once it’s over', async () => {
    localStorage.setItem(DAILY_STORAGE_KEY, JSON.stringify({ days: { 1: { guesses: [{ code: 'FI', correct: true, km: 0, direction: null }], result: 'won' } } }));
    renderPage(<DailyLandmark />);
    await screen.findByLabelText('Which country is it in?');
    const history = document.querySelector('[data-daily-history]');
    // Right under the game's card
    expect(document.querySelector('[data-daily-number]').nextElementSibling).toBe(history);
    // Yesterday's game; its landmark isn't in this test's models, so its number alone
    expect([...history.querySelectorAll('[data-daily-history-item]')].map((li) => li.getAttribute('data-daily-history-item'))).toEqual(['1']);
    guess('Finland');
    expect([...history.querySelectorAll('[data-daily-history-item]')].map((li) => li.getAttribute('data-daily-history-item'))).toEqual(['2', '1']);
    expect(history.querySelector('[data-daily-history-item="2"] [data-daily-history-place]').textContent).toBe('Test Castle, Finland');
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
