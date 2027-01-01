// The credits page (src/pages/credits/CreditsPage.jsx; 18 Dec 2026, the user's wish: "build the
// credits page with all the credits"): every photo's credit by where it shows, with a search.
// The credits come from a short stand-in list, as the whole one is more than a thousand rows.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import CreditsPage from '@/pages/credits/CreditsPage';
import { loadCredits } from '@/utils/credits/loadCredits';
import { CREDITS_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage } from '../renderPage';

vi.mock('@/utils/credits/loadCredits', () => ({ loadCredits: vi.fn() }));

const item = (id, name, extra = {}) => ({
  id,
  name,
  place: '',
  word: 'Photo',
  author: `${name} photographer`,
  licence: 'CC BY-SA 4.0',
  licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
  source: `https://commons.wikimedia.org/wiki/File:${name.replace(/ /g, '_')}.jpg`,
  picture: { avif: '', webp: `/local-media/${id}.webp`, src: `/local-media/${id}.webp` },
  note: null,
  link: null,
  ...extra,
});

const SECTIONS = [
  {
    id: 'home',
    title: 'The home page',
    where: 'The globe, and the photos its cards open.',
    groups: [
      {
        id: 'home-page',
        title: null,
        entries: [
          item('home:globe', 'The Earth on the home page’s globe', {
            word: 'Picture',
            licence: 'CC BY 4.0',
            licenceUrl: 'https://creativecommons.org/licenses/by/4.0/',
            source: 'https://www.solarsystemscope.com/textures/',
            author: 'Solar System Scope',
            picture: null,
            note: 'Made into a globe and colour graded.',
          }),
        ],
      },
    ],
  },
  {
    id: 'landmarks',
    title: 'Landmarks',
    where: 'On the map’s landmark cards.',
    groups: [
      { id: 'landmarks-fr', title: 'France', entries: [item('landmark:eiffel-tower', 'Eiffel Tower', { note: 'Also on postcard fronts, cropped.' })] },
      { id: 'landmarks-kh', title: 'Cambodia', entries: [item('landmark:angkor-wat', 'Angkor Wat', { licence: 'Public domain', licenceUrl: '' })] },
    ],
  },
  {
    id: 'festivals',
    title: 'Festivals',
    where: 'In the country guides.',
    groups: [
      {
        id: 'festivals-fr',
        title: 'France',
        entries: [item('festival:fr-fete-de-la-musique', 'Fête de la Musique', { link: { to: '/travel/europe/france', label: 'France guide' } })],
      },
    ],
  },
];

const open = () => renderPage(<CreditsPage />, { path: CREDITS_PAGE_URL });
const row = (id) => document.querySelector(`[data-credit="${id}"]`);
const shownIds = () => [...document.querySelectorAll('[data-credit]')].map((el) => el.getAttribute('data-credit'));
const search = (value) => fireEvent.change(screen.getByLabelText('Search by place, photo or photographer'), { target: { value } });

beforeEach(() => {
  vi.clearAllMocks();
  loadCredits.mockResolvedValue(SECTIONS);
});

describe('CreditsPage', () => {
  it('has one main and one h1, says it’s loading, then shows every section’s credits', async () => {
    let finish;
    loadCredits.mockReturnValue(new Promise((resolve) => (finish = resolve)));
    open();
    expect(onlyMain().count).toBe(1);
    expect(headings()).toEqual(['Credits']);
    expect(screen.getByRole('status').textContent).toContain('Loading the credits');
    finish(SECTIONS);
    await waitFor(() => expect(shownIds()).toEqual(['home:globe', 'landmark:eiffel-tower', 'landmark:angkor-wat', 'festival:fr-fete-de-la-musique']));
    expect([...document.querySelectorAll('[data-credit-section]')].map((el) => el.getAttribute('data-credit-section'))).toEqual([
      'home',
      'landmarks',
      'festivals',
      'words',
    ]);
    expect(document.querySelector('[data-credit-count]').textContent).toBe('All 4 photos');
  });

  it('credits each photo as under the photo itself: the author linked to its page, the licence to its text', async () => {
    open();
    await waitFor(() => expect(row('landmark:eiffel-tower')).toBeTruthy());
    const eiffel = row('landmark:eiffel-tower');
    expect(eiffel.id).toBe('credit-landmark-eiffel-tower');
    expect(eiffel.querySelector('[data-credit-line]').textContent).toBe('Photo: Eiffel Tower photographer (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
    const [author, licence] = eiffel.querySelectorAll('[data-credit-line] a');
    expect(author.getAttribute('href')).toBe('https://commons.wikimedia.org/wiki/File:Eiffel_Tower.jpg');
    expect(author.getAttribute('target')).toBe('_blank');
    expect(licence.getAttribute('href')).toBe('https://creativecommons.org/licenses/by-sa/4.0');
    expect(eiffel.textContent).toContain('Also on postcard fronts, cropped.');
    expect(eiffel.querySelector('img').getAttribute('loading')).toBe('lazy');
    // A licence with no page of its own is plain words
    const angkor = row('landmark:angkor-wat').querySelector('[data-credit-line]');
    expect(angkor.textContent).toBe('Photo: Angkor Wat photographer (opens in a new tab), Public domain');
    expect(angkor.querySelectorAll('a')).toHaveLength(1);
    // The globe is a picture with no copy shown
    expect(row('home:globe').querySelector('[data-credit-line]').textContent).toBe('Picture: Solar System Scope (opens in a new tab), CC BY 4.0 (opens in a new tab)');
    expect(row('home:globe').querySelector('img')).toBeNull();
    // A festival links to its guide on the site
    expect(row('festival:fr-fete-de-la-musique').querySelector('a[href="/travel/europe/france"]').textContent).toBe('France guide');
  });

  it('groups each section’s photos under their country, and lists the sections at the top with their photos', async () => {
    open();
    await waitFor(() => expect(row('landmark:eiffel-tower')).toBeTruthy());
    const landmarks = document.querySelector('[data-credit-section="landmarks"]');
    expect(landmarks.id).toBe('credits-landmarks');
    expect([...landmarks.querySelectorAll('h3')].map((h) => h.textContent)).toEqual(['France', 'Cambodia']);
    const nav = screen.getByRole('navigation', { name: 'Sections of the credits' });
    expect([...nav.querySelectorAll('a')].map((a) => [a.textContent, a.getAttribute('href')])).toEqual([
      ['The home page', '#credits-home'],
      ['Landmarks', '#credits-landmarks'],
      ['Festivals', '#credits-festivals'],
    ]);
    // As a book's contents: each with how many photos it holds, what the search leaves of them
    const counts = () => [...nav.querySelectorAll('[data-credit-contents]')].map((li) => [li.getAttribute('data-credit-contents'), li.lastElementChild.textContent]);
    expect(counts()).toEqual([
      ['home', '1 photo'],
      ['landmarks', '2 photos'],
      ['festivals', '1 photo'],
    ]);
    search('france');
    await waitFor(() => expect(counts()).toEqual([
      ['landmarks', '1 photo'],
      ['festivals', '1 photo'],
    ]));
  });

  it('searches by name, country or photographer, and says how many match', async () => {
    open();
    await waitFor(() => expect(row('landmark:eiffel-tower')).toBeTruthy());
    search('eiffel');
    await waitFor(() => expect(shownIds()).toEqual(['landmark:eiffel-tower']));
    expect(document.querySelector('[data-credit-count]').textContent).toBe('1 of 4 photos');
    search('france');
    await waitFor(() => expect(shownIds()).toEqual(['landmark:eiffel-tower', 'festival:fr-fete-de-la-musique']));
    search('solar system');
    await waitFor(() => expect(shownIds()).toEqual(['home:globe']));
    search('nowhere at all');
    await waitFor(() => expect(shownIds()).toEqual([]));
    expect(document.querySelector('[data-credit-count]').textContent).toBe('No photo matches “nowhere at all”.');
    expect(screen.queryByRole('navigation', { name: 'Sections of the credits' })).toBeNull();
    // Where the words about the landmarks come from stays whatever the search
    expect(document.querySelector('[data-credit-section="words"]').textContent).toContain('CC BY-SA 4.0');
  });

  it('shows each photo across the top of its credit’s tile, and a press opens it full screen with its name and credit', async () => {
    open();
    await waitFor(() => expect(row('landmark:eiffel-tower')).toBeTruthy());
    const button = screen.getByLabelText('Show the photo of Eiffel Tower full screen');
    expect(button.className).toContain('w-full');
    expect(button.className).toContain('aspect-[3/2]');
    expect(row('landmark:eiffel-tower').firstElementChild).toBe(button);
    // As many tiles to a row as fit at 17rem or more, one on a phone
    expect(row('landmark:eiffel-tower').parentElement.className).toContain('grid-cols-[repeat(auto-fill,minmax(min(100%,17rem),1fr))]');
    // The globe has no copy to show, so nothing to open
    expect(row('home:globe').querySelector('[data-credit-open]')).toBeNull();

    button.focus();
    fireEvent.click(button);
    const viewer = screen.getByRole('dialog', { name: 'Eiffel Tower' });
    expect(viewer.getAttribute('data-credit-viewer')).toBe('landmark:eiffel-tower');
    const photo = viewer.querySelector('[data-credit-viewer-photo]');
    expect(photo.getAttribute('alt')).toBe('Eiffel Tower');
    expect(photo.getAttribute('src')).toBe('/local-media/landmark:eiffel-tower.webp');
    expect(viewer.querySelector('[data-credit-line]').textContent).toBe('Photo: Eiffel Tower photographer (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
    // The close stamp takes the focus first
    expect(document.activeElement.getAttribute('aria-label')).toBe('Close the photo');

    // Escape closes it, the focus back on the photo it opened from
    fireEvent.keyDown(document, { key: 'Escape' });
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull());
    expect(document.activeElement).toBe(button);

    // A press on the photo closes it too, and so does the close stamp
    fireEvent.click(button);
    fireEvent.click(screen.getByRole('dialog').querySelector('[data-credit-viewer-photo]'));
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull());
    fireEvent.click(button);
    fireEvent.click(screen.getByLabelText('Close the photo'));
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull());
  });

  it('says when the credits couldn’t be loaded, and tries again', async () => {
    loadCredits.mockRejectedValueOnce(new Error('offline'));
    open();
    await waitFor(() => expect(screen.getByRole('alert').textContent).toContain('The credits couldn’t be loaded'));
    fireEvent.click(screen.getByText('Try again'));
    await waitFor(() => expect(row('landmark:eiffel-tower')).toBeTruthy());
    expect(loadCredits).toHaveBeenCalledTimes(2);
    expect(screen.queryByRole('alert')).toBeNull();
  });
});
