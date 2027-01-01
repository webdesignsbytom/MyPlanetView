// The credits page (src/pages/credits/CreditsPage.jsx; 18 Dec 2026, the user's wish: "build the
// credits page with all the credits"): since 1 Jan 2027 (the user's wish: "so we dont just load
// 1000 photos by loading the page") a card for each section opening its own page, and a search
// across every photo, showing the first CREDITS_SEARCH_LIMIT matches.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import CreditsPage from '@/pages/credits/CreditsPage';
import { keptCredits, loadCredits } from '@/utils/credits/loadCredits';
import { CREDITS_SEARCH_LIMIT } from '@/utils/credits/creditSections';
import { CREDITS_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage } from '../renderPage';
import { SECTIONS, card, cardIds, item, row, shownIds } from './creditsFixture';

vi.mock('@/utils/credits/loadCredits', () => ({ loadCredits: vi.fn(), keptCredits: vi.fn() }));

const open = () => renderPage(<CreditsPage />, { path: CREDITS_PAGE_URL });
const search = (value) => fireEvent.change(screen.getByLabelText('Search by place, photo or photographer'), { target: { value } });
const countWords = () => document.querySelector('[data-credit-count]').textContent;

beforeEach(() => {
  vi.clearAllMocks();
  keptCredits.mockReturnValue(null);
  loadCredits.mockResolvedValue(SECTIONS);
});

describe('CreditsPage', () => {
  it('has one main and one h1, says it’s loading, then shows a card for each section and no photo’s credit', async () => {
    let finish;
    loadCredits.mockReturnValue(new Promise((resolve) => (finish = resolve)));
    open();
    expect(onlyMain().count).toBe(1);
    expect(headings()).toEqual(['Credits']);
    expect(screen.getByRole('status').textContent).toContain('Loading the credits');
    finish(SECTIONS);
    await waitFor(() => expect(cardIds()).toEqual(['home', 'landmarks', 'festivals']));
    expect(shownIds()).toEqual([]);
    expect(countWords()).toBe('All 6 photos');
    // Where the words about the landmarks come from stays on the page
    expect(document.querySelector('[data-credit-section="words"]').textContent).toContain('CC BY-SA 4.0');
  });

  it('gives each section’s card its name linking to its page, its count, where its photos show and one of its photos, credited', async () => {
    open();
    await waitFor(() => expect(card('landmarks')).toBeTruthy());
    const landmarks = card('landmarks');
    const link = [...landmarks.querySelectorAll('a')].find((a) => a.textContent === 'Landmarks');
    expect(link.getAttribute('href')).toBe('/credits/landmarks');
    // The whole card is the link's to press
    expect(link.className).toContain('after:inset-0');
    expect(landmarks.querySelector('[data-credit-card-count]').textContent).toBe('3 photos');
    expect(landmarks.textContent).toContain('On the map’s landmark cards.');
    expect(landmarks.textContent).toContain('See the photos');
    const photo = landmarks.querySelector('[data-credit-card-picture] img');
    expect(photo.getAttribute('src')).toBe('/local-media/landmark:angkor-wat.webp');
    expect(photo.getAttribute('loading')).toBe('lazy');
    expect(photo.getAttribute('alt')).toBe('');
    // Over its whole box whatever its shape, a panorama too
    expect(photo.className).toContain('absolute inset-0');
    // Its photo credited as everywhere it shows
    expect(landmarks.querySelector('[data-credit-line]').textContent).toBe('Photo: Angkor Wat photographer (opens in a new tab), Public domain');
    expect(card('home').querySelector('[data-credit-card-count]').textContent).toBe('2 photos');
    expect(card('festivals').querySelector('[data-credit-card-count]').textContent).toBe('1 photo');
  });

  it('draws at once when an earlier credits page has loaded them', () => {
    keptCredits.mockReturnValue(SECTIONS);
    open();
    expect(cardIds()).toEqual(['home', 'landmarks', 'festivals']);
    expect(screen.queryByRole('status')).toBeNull();
  });

  it('searches every photo by name, country or photographer, in place of the cards, and says how many match', async () => {
    open();
    await waitFor(() => expect(card('home')).toBeTruthy());
    search('eiffel');
    await waitFor(() => expect(shownIds()).toEqual(['landmark:eiffel-tower']));
    expect(cardIds()).toEqual([]);
    expect(countWords()).toBe('1 of 6 photos');
    search('france');
    await waitFor(() => expect(shownIds()).toEqual(['landmark:eiffel-tower', 'landmark:louvre', 'festival:fr-fete-de-la-musique']));
    search('solar system');
    await waitFor(() => expect(shownIds()).toEqual(['home:globe']));
    search('nowhere at all');
    await waitFor(() => expect(shownIds()).toEqual([]));
    expect(countWords()).toBe('No photo matches “nowhere at all”.');
    // Emptied, the cards are back
    search('');
    await waitFor(() => expect(cardIds()).toEqual(['home', 'landmarks', 'festivals']));
  });

  it('shows only the first photos a search finds, and says so', async () => {
    const many = [...Array.from({ length: CREDITS_SEARCH_LIMIT + 10 }, (_, at) => item(`one-shot:bird-${at}`, `Bird ${at}`)), item('one-shot:kingfisher', 'Kingfisher')];
    loadCredits.mockResolvedValue([{ id: 'one-shots', title: 'Life’s One Shots', where: 'On the map.', cover: many[0], groups: [{ id: 'one-shots-wildlife', title: 'Wildlife', cover: many[0], entries: many }] }]);
    open();
    await waitFor(() => expect(card('one-shots')).toBeTruthy());
    search('bird');
    await waitFor(() => expect(shownIds()).toHaveLength(CREDITS_SEARCH_LIMIT));
    expect(shownIds()[0]).toBe('one-shot:bird-0');
    expect(countWords()).toBe(`${CREDITS_SEARCH_LIMIT + 10} of ${CREDITS_SEARCH_LIMIT + 11} photos. The first ${CREDITS_SEARCH_LIMIT} are shown: add a word to narrow the search.`);
    search('kingfisher');
    await waitFor(() => expect(shownIds()).toEqual(['one-shot:kingfisher']));
    expect(countWords()).toBe(`1 of ${CREDITS_SEARCH_LIMIT + 11} photos`);
  });

  it('opens a photo the search found full screen, with its name and credit', async () => {
    open();
    await waitFor(() => expect(card('home')).toBeTruthy());
    search('eiffel');
    await waitFor(() => expect(row('landmark:eiffel-tower')).toBeTruthy());
    const button = screen.getByLabelText('Show the photo of Eiffel Tower full screen');
    button.focus();
    fireEvent.click(button);
    const viewer = screen.getByRole('dialog', { name: 'Eiffel Tower' });
    expect(viewer.querySelector('[data-credit-viewer-photo]').getAttribute('src')).toBe('/local-media/landmark:eiffel-tower.webp');
    expect(viewer.querySelector('[data-credit-line]').textContent).toBe('Photo: Eiffel Tower photographer (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
    fireEvent.keyDown(document, { key: 'Escape' });
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull());
    expect(document.activeElement).toBe(button);
  });

  it('says when the credits couldn’t be loaded, and tries again', async () => {
    loadCredits.mockRejectedValueOnce(new Error('offline'));
    open();
    await waitFor(() => expect(screen.getByRole('alert').textContent).toContain('The credits couldn’t be loaded'));
    fireEvent.click(screen.getByText('Try again'));
    await waitFor(() => expect(card('landmarks')).toBeTruthy());
    expect(loadCredits).toHaveBeenCalledTimes(2);
    expect(screen.queryByRole('alert')).toBeNull();
  });
});
