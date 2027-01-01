// One country's photos in a section of the credits (src/pages/credits/CreditsPlacePage.jsx; 1 Jan
// 2027, the user's wish: "each country get its own page with all the photos for that country").
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import CreditsPlacePage from '@/pages/credits/CreditsPlacePage';
import { keptCredits, loadCredits } from '@/utils/credits/loadCredits';
import { CREDITS_PLACE_PAGE_URL } from '@/utils/constants/routes';
import { elsewhere, headings, onlyMain, renderPage } from '../renderPage';
import { SECTIONS, row, shownIds } from './creditsFixture';

vi.mock('@/utils/credits/loadCredits', () => ({ loadCredits: vi.fn(), keptCredits: vi.fn() }));

const open = (at) => renderPage(<CreditsPlacePage />, { path: CREDITS_PLACE_PAGE_URL, at });
const back = () => document.querySelector('[data-credits-back]');
const wentTo = () => elsewhere()?.getAttribute('data-elsewhere');

beforeEach(() => {
  vi.clearAllMocks();
  keptCredits.mockReturnValue(null);
  loadCredits.mockResolvedValue(SECTIONS);
});

describe('CreditsPlacePage', () => {
  it('is titled with its country before the credits load, with the way back to its section', async () => {
    let finish;
    loadCredits.mockReturnValue(new Promise((resolve) => (finish = resolve)));
    open('/credits/landmarks/france');
    expect(onlyMain().count).toBe(1);
    expect(headings()).toEqual(['France']);
    expect(screen.getByRole('status').textContent).toContain('Loading the credits');
    expect(back().getAttribute('href')).toBe('/credits/landmarks');
    expect(back().textContent).toBe('All the landmarks');
    finish(SECTIONS);
    await waitFor(() => expect(shownIds()).toEqual(['landmark:eiffel-tower', 'landmark:louvre']));
  });

  it('shows every one of the country’s photos in the section, credited as under the photo itself', async () => {
    open('/credits/landmarks/france');
    await waitFor(() => expect(row('landmark:eiffel-tower')).toBeTruthy());
    expect(document.getElementById('credits-landmarks-title').textContent).toBe('2 photos');
    // The country's name is the page's title, not said again over the photos
    expect(document.querySelector('[data-credit-group] h3')).toBeNull();
    const eiffel = row('landmark:eiffel-tower');
    expect(eiffel.querySelector('[data-credit-line]').textContent).toBe('Photo: Eiffel Tower photographer (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
    const [author, licence] = eiffel.querySelectorAll('[data-credit-line] a');
    expect(author.getAttribute('href')).toBe('https://commons.wikimedia.org/wiki/File:Eiffel_Tower.jpg');
    expect(licence.getAttribute('href')).toBe('https://creativecommons.org/licenses/by-sa/4.0');
    expect(eiffel.textContent).toContain('Also on postcard fronts, cropped.');
    fireEvent.click(screen.getByLabelText('Show the photo of Louvre full screen'));
    expect(screen.getByRole('dialog', { name: 'Louvre' })).toBeTruthy();
  });

  it('shows the same country’s photos of another section, with their links on the site', async () => {
    open('/credits/festivals/france');
    await waitFor(() => expect(shownIds()).toEqual(['festival:fr-fete-de-la-musique']));
    expect(back().getAttribute('href')).toBe('/credits/festivals');
    expect(row('festival:fr-fete-de-la-musique').querySelector('a[href="/travel/europe/france"]').textContent).toBe('France guide');
  });

  it('goes back to its section from a country the section doesn’t have', async () => {
    open('/credits/festivals/cambodia');
    await waitFor(() => expect(wentTo()).toBe('/credits/festivals'));
  });

  it('goes back to its section from an address that names no country', async () => {
    open('/credits/landmarks/narnia');
    await waitFor(() => expect(wentTo()).toBe('/credits/landmarks'));
  });

  it('goes back to the credits from a section that isn’t by country, or none', async () => {
    open('/credits/home/france');
    await waitFor(() => expect(wentTo()).toBe('/credits'));
  });
});
