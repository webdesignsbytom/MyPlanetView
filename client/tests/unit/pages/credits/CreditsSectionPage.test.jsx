// A section of the credits (src/pages/credits/CreditsSectionPage.jsx; 1 Jan 2027, the user's
// wish: each section its own page): a section by country has a card for each country, opening its
// own page; any other shows all its photos' credits.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import CreditsSectionPage from '@/pages/credits/CreditsSectionPage';
import { keptCredits, loadCredits } from '@/utils/credits/loadCredits';
import { CREDITS_SECTION_PAGE_URL } from '@/utils/constants/routes';
import { elsewhere, headings, onlyMain, renderPage } from '../renderPage';
import { SECTIONS, card, cardIds, row, shownIds } from './creditsFixture';

vi.mock('@/utils/credits/loadCredits', () => ({ loadCredits: vi.fn(), keptCredits: vi.fn() }));

const open = (section) => renderPage(<CreditsSectionPage />, { path: CREDITS_SECTION_PAGE_URL, at: `/credits/${section}` });
const back = () => document.querySelector('[data-credits-back]');

beforeEach(() => {
  vi.clearAllMocks();
  keptCredits.mockReturnValue(null);
  loadCredits.mockResolvedValue(SECTIONS);
});

describe('CreditsSectionPage', () => {
  it('is titled with its section before the credits load, with the way back to the credits', async () => {
    let finish;
    loadCredits.mockReturnValue(new Promise((resolve) => (finish = resolve)));
    open('landmarks');
    expect(onlyMain().count).toBe(1);
    expect(headings()).toEqual(['Landmarks']);
    expect(screen.getByRole('status').textContent).toContain('Loading the credits');
    expect(back().getAttribute('href')).toBe('/credits');
    expect(back().textContent).toBe('All the credits');
    finish(SECTIONS);
    await waitFor(() => expect(cardIds()).toEqual(['landmarks-kh', 'landmarks-fr']));
  });

  it('has a card for each country of a section by country, each opening the country’s page, and no photo’s credit', async () => {
    open('landmarks');
    await waitFor(() => expect(card('landmarks-fr')).toBeTruthy());
    expect(shownIds()).toEqual([]);
    const france = card('landmarks-fr');
    expect([...france.querySelectorAll('a')].find((a) => a.textContent === 'France').getAttribute('href')).toBe('/credits/landmarks/france');
    expect(france.querySelector('[data-credit-card-count]').textContent).toBe('2 photos');
    expect(france.querySelector('[data-credit-card-picture] img').getAttribute('src')).toBe('/local-media/landmark:louvre.webp');
    expect(france.querySelector('[data-credit-line]').textContent).toBe('Photo: Louvre photographer (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
    expect(card('landmarks-kh').querySelector('[data-credit-card-count]').textContent).toBe('1 photo');
    expect(document.querySelector('[data-credit-places="landmarks"]').textContent).toContain('3 photos from 2 places.');
  });

  it('shows every photo’s credit of a section not by country, as under the photo itself', async () => {
    open('home');
    await waitFor(() => expect(shownIds()).toEqual(['home:globe', 'home:fuji']));
    expect(headings()).toEqual(['The home page']);
    expect(cardIds()).toEqual([]);
    expect(document.getElementById('credits-home-title').textContent).toBe('2 photos');
    const fuji = row('home:fuji');
    expect(fuji.querySelector('[data-credit-line]').textContent).toBe('Photo: Mount Fuji, Japan photographer (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
    expect(fuji.querySelector('img').getAttribute('loading')).toBe('lazy');
    // Over its whole box whatever its shape, a panorama too
    expect(fuji.querySelector('img').className).toContain('absolute inset-0');
    expect(fuji.querySelector('[data-credit-open]').className).toContain('relative');
    // The globe is a picture with no copy shown, so nothing to open
    expect(row('home:globe').querySelector('[data-credit-line]').textContent).toBe('Picture: Solar System Scope (opens in a new tab), CC BY 4.0 (opens in a new tab)');
    expect(row('home:globe').querySelector('[data-credit-open]')).toBeNull();
    fireEvent.click(screen.getByLabelText('Show the photo of Mount Fuji, Japan full screen'));
    expect(screen.getByRole('dialog', { name: 'Mount Fuji, Japan' })).toBeTruthy();
  });

  it('goes back to the credits from an address with no such section', async () => {
    open('nowhere');
    await waitFor(() => expect(elsewhere()?.getAttribute('data-elsewhere')).toBe('/credits'));
  });

  it('says when the credits couldn’t be loaded, and tries again', async () => {
    loadCredits.mockRejectedValueOnce(new Error('offline'));
    open('festivals');
    await waitFor(() => expect(screen.getByRole('alert').textContent).toContain('The credits couldn’t be loaded'));
    fireEvent.click(screen.getByText('Try again'));
    await waitFor(() => expect(cardIds()).toEqual(['festivals-fr']));
  });
});
