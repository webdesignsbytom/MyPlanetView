// The scrapbook page (src/pages/scrapbook/ScrapbookPage.jsx; 15 Dec 2026, the user's wishes: a page
// outside the map of every landmark seen, a scrapbook page each on fine card under an album's
// cover, sorted by date, name or country, and the rest in a grey grid at the bottom; 24 Dec 2026:
// one book, a country's page first then its landmarks', and the book picked on the first visit).
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, onTestFinished, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import ScrapbookPage from '@/pages/scrapbook/ScrapbookPage';
import { getPassport, getPhotoPage, updateMap } from '@/api/travelApi';
import useDefaultMap from '@/hooks/useDefaultMap';
import useLandmarks from '@/hooks/useLandmarks';
import { myMaps } from '@/utils/map/mapListCache';
import { clearPanelCache } from '@/utils/data/panelCache';
import { MAP_SCRAPBOOK_PAGE_URL, SCRAPBOOK_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';
import { install, uninstall } from '../../components/scrapbook/observer';

vi.mock('@/api/travelApi', () => ({ getPassport: vi.fn(), getPhotoPage: vi.fn(), updateMap: vi.fn() }));
vi.mock('@/hooks/useDefaultMap', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useModelFacts', () => ({ default: () => null }));
vi.mock('@/hooks/useLandmarks', () => ({ default: vi.fn() }));
// The book picker's example photos (a big generated chunk): none
vi.mock('@/hooks/useLandmarkPhotos', () => ({ default: () => null }));
// The maps you can open, for "Switch scrapbook"
vi.mock('@/utils/map/mapListCache', () => ({ myMaps: { load: vi.fn() } }));
vi.mock('@/components/map/celebration/LandmarkPhotoPrint', () => ({ default: () => <div data-commons-print='' /> }));


const LANDMARKS = [
  { id: 'lm-eiffel', name: 'Eiffel Tower', slug: 'eiffel-tower', wikidataId: 'Q243', countryCode: 'FR', isUnesco: false },
  { id: 'lm-colosseum', name: 'Colosseum', slug: 'colosseum', wikidataId: 'Q10285', countryCode: 'IT', isUnesco: true },
  { id: 'lm-aachen', name: 'Aachen Cathedral', slug: 'aachen-cathedral', wikidataId: 'Q5908', countryCode: 'DE', isUnesco: true },
  { id: 'lm-alhambra', name: 'Alhambra', slug: 'alhambra', wikidataId: 'Q11241', countryCode: 'ES', isUnesco: true },
];
const stamp = (landmarkId, name, stampedOn) => ({ landmarkId, name, isUnesco: false, stampedOn, photoCount: 0, ticked: true, photo: null, moments: [] });
const PASSPORT = {
  map: { id: 'map-1', name: 'Charlie & Alex’s travels' },
  travellers: [],
  pages: [
    { countryCode: 'FR', stamps: [stamp('lm-eiffel', 'Eiffel Tower', '2019-04-12')] },
    { countryCode: 'IT', stamps: [stamp('lm-colosseum', 'Colosseum', '2016-08-01')] },
    { countryCode: 'DE', stamps: [stamp('lm-aachen', 'Aachen Cathedral', '2021-05-02')] },
  ],
};
// The maps you can open: two of yours and one shared with you
const MAPS = [
  { id: 'map-1', name: 'Charlie & Alex’s travels', role: 'OWNER', isDefault: true },
  { id: 'map-2', name: 'Charlie’s world', role: 'OWNER' },
  { id: 'map-3', name: 'Sam’s trips', role: 'VIEWER', ownerName: 'Sam' },
];
const cards = () => [...document.querySelectorAll('[data-scrapbook-card]')].map((c) => c.getAttribute('data-scrapbook-card'));
// The pages drawn: a landmark's by its id, a country's as country:XX
const pages = () =>
  [...document.querySelectorAll('[data-sight-entry], [data-country-page]')].map((e) =>
    e.hasAttribute('data-sight-entry') ? e.getAttribute('data-sight-entry') : `country:${e.getAttribute('data-country-page')}`,
  );
// Every card, a country's first then its landmarks' (the passport's order: France, Italy, Germany)
const ALL_CARDS = ['country:FR', 'lm-eiffel', 'country:IT', 'lm-colosseum', 'country:DE', 'lm-aachen'];
// A map whose book its owner can choose, none chosen yet
const choosing = (scrapbookDesign = null) => ({ passport: { ...PASSPORT, map: { ...PASSPORT.map, scrapbookDesign, canChooseScrapbook: true } } });
const tiles = () => [...document.querySelectorAll('[data-sight-tile]')].map((t) => t.getAttribute('data-sight-tile'));

const openMap = () => renderPage(<ScrapbookPage />, { path: MAP_SCRAPBOOK_PAGE_URL, at: '/maps/map-1/scrapbook', auth: signedIn() });
const openOwn = () => renderPage(<ScrapbookPage />, { path: SCRAPBOOK_PAGE_URL, at: '/scrapbook', auth: signedIn() });

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  install();
  useDefaultMap.mockReturnValue({ mapId: null, noMap: false, error: null });
  useLandmarks.mockReturnValue({ landmarks: LANDMARKS, loading: false, error: null });
  getPassport.mockResolvedValue({ passport: PASSPORT });
  getPhotoPage.mockResolvedValue({ photos: [], nextCursor: null });
  myMaps.load.mockReturnValue(new Promise(() => {}));
});
afterEach(uninstall);

describe('ScrapbookPage', () => {
  it('has one main labelled by its one h1, busy while the passport opens', () => {
    getPassport.mockReturnValue(new Promise(() => {}));
    openMap();
    const { count, main } = onlyMain();
    expect(count).toBe(1);
    expect(headings()).toEqual(['Scrapbook']);
    expect(main.getAttribute('aria-busy')).toBe('true');
    expect(screen.getByText('Opening the scrapbook…')).toBeTruthy();
  });

  // 24 Dec 2026, the user's wish: little cards first, not 120 full pages
  // 24 Dec 2026, the user's wish: "i can see the country one first and then all the french landmark ones would come after that"
  it('opens the map’s countries and sights from its passport as little cards, each country’s first, no page drawn, with the count', async () => {
    openMap();
    await waitFor(() => expect(cards()).toEqual(ALL_CARDS));
    expect(pages()).toEqual([]);
    expect(getPassport).toHaveBeenCalledWith({ mapId: 'map-1' });
    expect(document.querySelector('[data-scrapbook-count]').textContent).toBe('3 of 4 seen');
    expect(screen.getByText(/Every country and landmark seen on Charlie & Alex’s travels/)).toBeTruthy();
    // A country's own card
    const france = document.querySelector('[data-scrapbook-card="country:FR"]');
    expect(france.tagName).toBe('BUTTON');
    expect(france.textContent).toContain('France');
    expect(france.textContent).toContain('1 landmark seen');
    expect(document.querySelector('[data-scrapbook-passport-link]').getAttribute('href')).toBe('/maps/map-1/passport');
    expect(screen.getByText('Back to the map').getAttribute('href')).toBe('/maps/map-1');
    // A card says where and when, and its photos
    const eiffel = document.querySelector('[data-scrapbook-card="lm-eiffel"]');
    expect(eiffel.tagName).toBe('BUTTON');
    expect(eiffel.textContent).toContain('Eiffel Tower');
    expect(eiffel.textContent).toContain('France');
    expect(eiffel.textContent).toContain('Been here');
  });

  it('opens a card’s page in the cards’ place, turns through the others and goes back to the cards', async () => {
    // Reduced motion: a page changes at once (the turn itself: ScrapbookViewer.test.jsx)
    const matchMedia = window.matchMedia;
    window.matchMedia = (query) => ({ matches: query.includes('reduced-motion'), media: query });
    onTestFinished(() => {
      window.matchMedia = matchMedia;
    });
    openMap();
    await waitFor(() => expect(cards()).toHaveLength(6));
    fireEvent.click(document.querySelector('[data-scrapbook-card="lm-eiffel"]'));
    // The page alone, the cards and the grid gone; the cover stays
    expect(pages()).toEqual(['lm-eiffel']);
    expect(cards()).toEqual([]);
    expect(tiles()).toEqual([]);
    expect(headings()).toEqual(['Scrapbook']);
    const at = () => document.querySelector('[data-scrapbook-at]');
    expect(at().textContent).toBe('Page 2 of 6: Eiffel Tower');
    expect(document.querySelector('[data-scrapbook-viewer]')).toBe(document.activeElement);
    // In the book's paper (none chosen: the first book's), the second page the other way round
    const entry = document.querySelector('[data-sight-entry]');
    expect(entry.getAttribute('data-sight-paper')).toBe('postcard');
    expect(entry.hasAttribute('data-flip')).toBe(true);
    expect(document.querySelector('[data-scrapbook-viewer]').closest('[data-scrap-design]').getAttribute('data-scrap-design')).toBe('collage');

    // Next and Previous, at the top or the foot, in the cards' order: Italy's own page next
    fireEvent.click(screen.getAllByText('Next page')[0]);
    expect(pages()).toEqual(['country:IT']);
    expect(at().textContent).toBe('Page 3 of 6: Italy');
    const italy = document.querySelector('[data-country-page]');
    expect(italy.getAttribute('data-design')).toBe('collage');
    expect(italy.hasAttribute('data-flip')).toBe(false);
    fireEvent.click(screen.getAllByText('Previous page')[1]);
    fireEvent.click(screen.getAllByText('Previous page')[0]);
    expect(pages()).toEqual(['country:FR']);
    for (const button of screen.getAllByText('Previous page')) expect(button.closest('button').disabled).toBe(true);
    // The arrow keys too
    fireEvent.keyDown(document.body, { key: 'ArrowRight' });
    expect(pages()).toEqual(['lm-eiffel']);
    fireEvent.keyDown(document.body, { key: 'ArrowLeft' });
    expect(pages()).toEqual(['country:FR']);

    // Back to the cards, the last page's card focused
    fireEvent.click(screen.getAllByText('Back to all pages')[0]);
    expect(pages()).toEqual([]);
    expect(cards()).toEqual(ALL_CARDS);
    await waitFor(() => expect(document.activeElement.getAttribute('data-scrapbook-card')).toBe('country:FR'));
  });

  // 24 Dec 2026, the user's wish: "a search bar at the top to help find the card they want"
  it('finds cards by a country or a landmark’s name or its country, and turns through only those', async () => {
    openMap();
    await waitFor(() => expect(cards()).toHaveLength(6));
    const search = screen.getByLabelText('Search your pages');
    fireEvent.change(search, { target: { value: 'an' } });
    // France and its Eiffel Tower, Germany and its Aachen Cathedral
    expect(cards()).toEqual(['country:FR', 'lm-eiffel', 'country:DE', 'lm-aachen']);
    expect(document.querySelector('[data-scrapbook-found]').textContent).toBe('4 of 6 pages');
    fireEvent.change(search, { target: { value: 'italy' } });
    expect(cards()).toEqual(['country:IT', 'lm-colosseum']);
    fireEvent.click(document.querySelector('[data-scrapbook-card="lm-colosseum"]'));
    expect(document.querySelector('[data-scrapbook-at]').textContent).toBe('Page 2 of 2: Colosseum');
    fireEvent.click(screen.getAllByText('Back to all pages')[0]);
    // The search kept
    expect(screen.getByLabelText('Search your pages').value).toBe('italy');
    fireEvent.change(screen.getByLabelText('Search your pages'), { target: { value: 'atlantis' } });
    expect(cards()).toEqual([]);
    expect(document.querySelector('[data-scrapbook-found]').textContent).toBe('No pages match “atlantis”.');
  });

  it('opens under an album’s cover holding the h1, the count and the links, with the first sights’ models stuck on it', async () => {
    openMap();
    await waitFor(() => expect(cards()).toHaveLength(6));
    const cover = document.querySelector('[data-scrapbook-cover]');
    expect(cover.querySelector('h1').textContent).toBe('Scrapbook');
    expect(cover.contains(document.querySelector('[data-scrapbook-count]'))).toBe(true);
    expect(cover.contains(document.querySelector('[data-scrapbook-passport-link]'))).toBe(true);
    expect(cover.querySelectorAll('[data-cover-model]').length).toBeGreaterThan(0);
    expect(cover.querySelector('[data-postage-stamp]')).toBeTruthy();
  });

  it('sorts the pages by name or by country, a country’s landmarks still after it', async () => {
    openMap();
    await waitFor(() => expect(cards()).toHaveLength(6));
    const sort = screen.getByLabelText('Sort by');
    // France, Germany, Italy
    fireEvent.change(sort, { target: { value: 'name' } });
    expect(cards()).toEqual(['country:FR', 'lm-eiffel', 'country:DE', 'lm-aachen', 'country:IT', 'lm-colosseum']);
    fireEvent.change(sort, { target: { value: 'country' } });
    expect(cards()).toEqual(['country:FR', 'lm-eiffel', 'country:DE', 'lm-aachen', 'country:IT', 'lm-colosseum']);
  });

  it('lists every landmark still to see in the grey grid under them', async () => {
    openMap();
    await waitFor(() => expect(tiles()).toEqual(['lm-alhambra']));
    expect(screen.getByText('Still to see (1)')).toBeTruthy();
    expect(screen.getByText('Your pages')).toBeTruthy();
  });

  it('says how to start when nothing has been seen yet', async () => {
    getPassport.mockResolvedValue({ passport: { ...PASSPORT, pages: [] } });
    openMap();
    await waitFor(() => expect(document.querySelector('[data-scrapbook-empty]')).toBeTruthy());
    expect(cards()).toEqual([]);
    expect(tiles()).toHaveLength(4);
    // Nothing to sort
    expect(screen.queryByLabelText('Sort by')).toBeNull();
  });

  // 24 Dec 2026, the user's wishes: "on a users first visit to the scrapbook page we need to have a
  // component that lets them pick a style of scrap book", "4 differnet book options where all the
  // pages are the same style"
  describe('the book', () => {
    const books = () => [...document.querySelectorAll('[data-scrap-picker-book]')].map((b) => b.getAttribute('data-scrap-picker-book'));
    const chooseButton = (id) => document.querySelector(`[data-scrap-choose="${id}"]`);
    let scrollTo;
    beforeEach(() => {
      scrollTo = vi.spyOn(window, 'scrollTo').mockImplementation(() => {});
    });
    afterEach(() => scrollTo.mockRestore());

    it('shows whoever can choose it the four books, each with a filled page, before any is picked', async () => {
      getPassport.mockResolvedValue(choosing());
      openMap();
      await waitFor(() => expect(books()).toEqual(['collage', 'journal', 'night', 'keepsake']));
      expect(screen.getByText('Pick your scrapbook')).toBeTruthy();
      // No cards till one is picked; the cover stays
      expect(cards()).toEqual([]);
      expect(document.querySelector('[data-scrapbook-cover]')).toBeTruthy();
      // Each a made-up page in its own design, hidden from screen readers, its button saying which
      for (const id of books()) {
        const sample = document.querySelector(`[data-scrap-picker-book="${id}"] .scrap-picker-sample`);
        expect(sample.getAttribute('aria-hidden')).toBe('true');
        expect(sample.querySelector('[data-country-page]').getAttribute('data-design')).toBe(id);
        expect(chooseButton(id).getAttribute('aria-pressed')).toBe('false');
      }
      // The collage's page is Italy's, its Colosseum stamped, fetching no photos of the map
      expect(document.querySelector('[data-scrap-picker-book="collage"] [data-country-page]').getAttribute('data-country-page')).toBe('IT');
      expect(document.querySelector('[data-scrap-picker-book="collage"] [data-country-page-note]').textContent).toContain('Colosseum');
      expect(getPhotoPage).not.toHaveBeenCalled();
      // Nothing to close: a book has to be picked
      expect(document.querySelector('[data-scrap-picker-close]')).toBeNull();
    });

    it('saves the book picked and draws every card and page in it', async () => {
      getPassport.mockResolvedValue(choosing());
      updateMap.mockResolvedValue({});
      openMap();
      await waitFor(() => expect(chooseButton('journal')).toBeTruthy());
      expect(scrollTo).not.toHaveBeenCalled();
      fireEvent.click(chooseButton('journal'));
      expect(updateMap).toHaveBeenCalledWith('map-1', { scrapbookDesign: 'JOURNAL' });
      await waitFor(() => expect(cards()).toEqual(ALL_CARDS));
      expect(document.querySelector('[data-scrap-book-picker]')).toBeNull();
      // Back at the top of the page, the book opening from its cover, focus there too
      expect(scrollTo).toHaveBeenCalledWith(0, 0);
      expect(document.activeElement).toBe(document.getElementById('main-content'));
      expect(document.querySelector('[data-scrapbook-seen]').getAttribute('data-scrap-design')).toBe('journal');
      expect(document.querySelector('[data-scrapbook-cover]').getAttribute('data-design')).toBe('journal');
      // The pages in its paper, one way then the other
      fireEvent.click(document.querySelector('[data-scrapbook-card="country:FR"]'));
      expect(document.querySelector('[data-country-page]').getAttribute('data-design')).toBe('journal');
      fireEvent.click(screen.getAllByText('Next page')[0]);
      expect(document.querySelector('[data-sight-entry]').getAttribute('data-sight-paper')).toBe('kraft');
    });

    it('says why a book couldn’t be saved, the picker still there', async () => {
      getPassport.mockResolvedValue(choosing());
      updateMap.mockRejectedValue(Object.assign(new Error('nope'), { friendlyMessage: 'Only the map’s owners can choose its scrapbook.' }));
      openMap();
      await waitFor(() => expect(chooseButton('night')).toBeTruthy());
      fireEvent.click(chooseButton('night'));
      expect(await screen.findByText('Only the map’s owners can choose its scrapbook.')).toBeTruthy();
      expect(books()).toHaveLength(4);
      expect(cards()).toEqual([]);
      // Still picking: the page stays where it was
      expect(scrollTo).not.toHaveBeenCalled();
    });

    it('opens the picker again with “Change the book”, the book chosen marked, and keeps it', async () => {
      getPassport.mockResolvedValue(choosing('NIGHT'));
      openMap();
      await waitFor(() => expect(cards()).toHaveLength(6));
      expect(document.querySelector('[data-scrapbook-seen]').getAttribute('data-scrap-design')).toBe('night');
      fireEvent.click(document.querySelector('[data-scrap-change-book]'));
      expect(screen.getByText('Change your scrapbook')).toBeTruthy();
      expect(chooseButton('night').getAttribute('aria-pressed')).toBe('true');
      expect(chooseButton('collage').getAttribute('aria-pressed')).toBe('false');
      expect(scrollTo).not.toHaveBeenCalled();
      fireEvent.click(document.querySelector('[data-scrap-picker-close]'));
      expect(cards()).toHaveLength(6);
      // "Keep this book" goes back to the top too
      expect(scrollTo).toHaveBeenCalledWith(0, 0);
      // The same book again: nothing saved
      fireEvent.click(document.querySelector('[data-scrap-change-book]'));
      fireEvent.click(chooseButton('night'));
      expect(updateMap).not.toHaveBeenCalled();
      expect(cards()).toHaveLength(6);
    });

    it('gives anyone who can’t choose it the first book, with no picker and no “Change the book”', async () => {
      openMap();
      await waitFor(() => expect(cards()).toHaveLength(6));
      expect(document.querySelector('[data-scrap-book-picker]')).toBeNull();
      expect(document.querySelector('[data-scrap-change-book]')).toBeNull();
      expect(document.querySelector('[data-scrapbook-seen]').getAttribute('data-scrap-design')).toBe('collage');
    });
  });

  it('says so for a map that isn’t there or isn’t shared with you', async () => {
    getPassport.mockRejectedValue(Object.assign(new Error('Not found'), { response: { status: 404 } }));
    openMap();
    expect(await screen.findByText('This map doesn’t exist, or it hasn’t been shared with you.')).toBeTruthy();
    expect(document.querySelector('[data-scrapbook-passport-link]')).toBeNull();
  });

  it('waits for the landmarks with a spinner for the grid, the pages already showing', async () => {
    useLandmarks.mockReturnValue({ landmarks: [], loading: true, error: null });
    openMap();
    await waitFor(() => expect(cards()).toHaveLength(6));
    expect(screen.getByText('Loading the landmarks…')).toBeTruthy();
    expect(document.querySelector('[data-scrapbook-count]').textContent).toBe('3 seen');
  });

  // On a map's own address, "Switch scrapbook" goes to the other map's own address
  it('switches to another map’s scrapbook at its own address', async () => {
    myMaps.load.mockResolvedValue(MAPS);
    openMap();
    await waitFor(() => expect(screen.getByLabelText('Switch scrapbook').value).toBe('map-1'));
    fireEvent.change(screen.getByLabelText('Switch scrapbook'), { target: { value: 'map-2' } });
    await waitFor(() => expect(document.querySelector('[data-here]').getAttribute('data-here')).toBe('/maps/map-2/scrapbook'));
    await waitFor(() => expect(getPassport).toHaveBeenLastCalledWith({ mapId: 'map-2' }));
  });

  // 16 Dec 2026, the user's wish: one map site wide
  it('remembers the map whose sights are open as the last map', async () => {
    localStorage.clear();
    openMap();
    await waitFor(() => expect(JSON.parse(localStorage.getItem('mpv:lastMap'))).toEqual({ userId: 'user-1', mapId: 'map-1' }));
  });

  describe('your own map’s, at /scrapbook', () => {
    it('opens your map, found as /map finds it, back to /map', async () => {
      useDefaultMap.mockReturnValue({ mapId: 'map-1', noMap: false, error: null });
      openOwn();
      await waitFor(() => expect(cards()).toHaveLength(6));
      expect(getPassport).toHaveBeenCalledWith({ mapId: 'map-1' });
      expect(screen.getByText('Back to the map').getAttribute('href')).toBe('/map');
    });

    // 24 Dec 2026, the user's wish: another map's scrapbook without going back to the map
    it('switches to another map’s scrapbook in place, and remembers it as the last map', async () => {
      localStorage.clear();
      useDefaultMap.mockReturnValue({ mapId: 'map-1', noMap: false, error: null });
      myMaps.load.mockResolvedValue(MAPS);
      getPassport.mockImplementation(({ mapId }) => Promise.resolve({ passport: { ...PASSPORT, map: { id: mapId, name: `Map ${mapId}` } } }));
      openOwn();
      await waitFor(() => expect(screen.getByLabelText('Switch scrapbook').value).toBe('map-1'));
      const picker = screen.getByLabelText('Switch scrapbook');
      expect(document.querySelector('[data-scrapbook-cover]').contains(picker)).toBe(true);
      // Yours first, then those shared with you, saying whose
      const groups = [...picker.querySelectorAll('optgroup')].map((group) => [group.label, [...group.querySelectorAll('option')].map((o) => o.textContent)]);
      expect(groups).toEqual([
        ['Your maps', ['Charlie & Alex’s travels', 'Charlie’s world']],
        ['Shared with you', ['Sam’s trips (Sam’s)']],
      ]);
      fireEvent.change(picker, { target: { value: 'map-3' } });
      await waitFor(() => expect(screen.getByText(/Every country and landmark seen on Map map-3/)).toBeTruthy());
      expect(getPassport).toHaveBeenLastCalledWith({ mapId: 'map-3' });
      expect(document.querySelector('[data-here]').getAttribute('data-here')).toBe('/scrapbook');
      expect(JSON.parse(localStorage.getItem('mpv:lastMap'))).toEqual({ userId: 'user-1', mapId: 'map-3' });
    });

    it('shows no picker with only one map', async () => {
      useDefaultMap.mockReturnValue({ mapId: 'map-1', noMap: false, error: null });
      myMaps.load.mockResolvedValue([MAPS[0]]);
      openOwn();
      await waitFor(() => expect(cards()).toHaveLength(6));
      await waitFor(() => expect(myMaps.load).toHaveBeenCalledWith('user-1'));
      expect(screen.queryByLabelText('Switch scrapbook')).toBeNull();
    });

    it('with no map at all, offers to set one up', async () => {
      useDefaultMap.mockReturnValue({ mapId: null, noMap: true, error: null });
      openOwn();
      expect(await screen.findByText('You don’t have a map yet.')).toBeTruthy();
      expect(screen.getByText('Set up my map').getAttribute('href')).toBe('/welcome');
      expect(getPassport).not.toHaveBeenCalled();
    });
  });
});
