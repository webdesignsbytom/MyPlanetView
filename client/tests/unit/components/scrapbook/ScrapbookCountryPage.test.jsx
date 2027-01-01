// A country's own page of the scrapbook, in the book's design (src/components/scrapbook/
// ScrapbookCountryPage.jsx; 24 Dec 2026, the user's wishes: "we have page for each country",
// "when we create a page we add images, stamps, the poster, notes, dates", "a blank page will just
// be whatever the style is with the images and names removed").
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import ScrapbookCountryPage from '@/components/scrapbook/ScrapbookCountryPage';
import { getPhotoPage } from '@/api/travelApi';
import { clearPanelCache } from '@/utils/data/panelCache';
import { postersFor } from '@/utils/map/posterData';
import { SCRAPBOOK_DESIGNS, scrapbookDesign } from '@/utils/scrapbook/scrapbookDesigns';
import { SCENE_CAPTIONS, sceneForPlace } from '@/utils/scrapbook/stampScenes';
import { install, reach, uninstall } from './observer';

vi.mock('@/api/travelApi', () => ({ getPhotoPage: vi.fn() }));
vi.mock('@/components/photos/PhotoAlbumViewer', () => ({ default: () => <div data-viewer='' /> }));

const sight = (landmarkId, name, stampedOn, extra = {}) => ({
  kind: 'sight',
  id: landmarkId,
  landmarkId,
  name,
  isUnesco: false,
  stampedOn,
  photoCount: 1,
  ticked: false,
  photo: null,
  moments: [],
  countryCode: 'FR',
  ...extra,
});
const SIGHTS = [sight('lm-eiffel', 'Eiffel Tower', '2019-04-12'), sight('lm-mont', 'Mont-Saint-Michel', null, { photoCount: 0, ticked: true })];
const countryPage = (extra = {}) => ({ kind: 'country', id: 'country:FR', name: 'France', countryCode: 'FR', enteredOn: '2019-04-10', status: 'VISITED', sights: SIGHTS, ...extra });
const COLLAGE = scrapbookDesign('collage');
const page = () => document.querySelector('[data-country-page]');
const dateRows = () => [...page().querySelectorAll('[data-country-page-dates] > div')].map((row) => [row.querySelector('dt').textContent, row.querySelector('dd').textContent]);
const photo = (i) => ({ id: `p${i}`, thumbUrl: `https://example.test/p${i}.jpg`, caption: null, takenAt: '2019-04-12T10:00:00.000Z' });

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  install();
  getPhotoPage.mockResolvedValue({ photos: [], nextCursor: null });
});
afterEach(uninstall);

describe('ScrapbookCountryPage', () => {
  it('is an album page named by its country, in its book’s design and card, the design’s way round', () => {
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage()} mapId='map-1' />);
    expect(page().tagName).toBe('ARTICLE');
    expect(page().getAttribute('data-country-page')).toBe('FR');
    const heading = page().querySelector('h3');
    expect(heading.textContent).toBe('France');
    expect(page().getAttribute('aria-labelledby')).toBe(heading.id);
    expect(page().getAttribute('data-design')).toBe('collage');
    expect(page().getAttribute('data-paper')).toBe('postcard');
    expect(page().hasAttribute('data-flip')).toBe(false);
    expect(page().hasAttribute('data-blank')).toBe(false);
    expect(page().classList.contains('poster-look')).toBe(true);
    expect(page().querySelector('.cpage-ribbon').textContent).toBe('Postcards from');
  });

  it('has little things drawn and stuck round its edges in every book, behind everything, none its design’s own drawings', () => {
    for (const design of SCRAPBOOK_DESIGNS) {
      const { unmount } = render(<ScrapbookCountryPage design={design} page={countryPage()} mapId='map-1' />);
      const fluff = page().querySelector('[data-page-fluff]');
      expect(fluff.compareDocumentPosition(page().querySelector('.cpage-grid')) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
      const names = [...fluff.querySelectorAll('[data-spot]')].map((bit) => bit.getAttribute('data-doodle'));
      expect(names).toHaveLength(8);
      // (a favourite print's hearts mark the photo, not the page)
      const own = [...page().querySelectorAll('[data-doodle]')].filter((el) => !fluff.contains(el) && !el.closest('.scrap-print')).map((el) => el.getAttribute('data-doodle'));
      for (const name of own) expect(names).not.toContain(name);
      unmount();
    }
  });

  it('lays out the other way round when told to flip', () => {
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage()} mapId='map-1' flip />);
    expect(page().getAttribute('data-flip')).toBe('');
  });

  it('takes the heading it’s given', () => {
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage()} mapId='map-1' titleAs='h4' />);
    expect(page().querySelector('h3')).toBeNull();
    expect(page().querySelector('h4').textContent).toBe('France');
  });

  it('shows the country’s travel poster, named for screen readers', () => {
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage()} mapId='map-1' />);
    const poster = page().querySelector('[data-country-page-poster]');
    expect(poster.getAttribute('data-country-page-poster')).toBe(postersFor('FR')[0].name);
    expect(poster.getAttribute('alt')).toBe('France’s travel poster');
    expect(screen.getByAltText('France’s travel poster')).toBe(poster);
  });

  it('says when the country was first visited and how many landmarks were seen there', () => {
    const { unmount } = render(<ScrapbookCountryPage design={COLLAGE} page={countryPage()} mapId='map-1' />);
    expect(dateRows()).toEqual([
      ['First visit', '10 Apr 2019'],
      ['Landmarks seen', '2'],
    ]);
    unmount();
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage({ enteredOn: null, sights: [] })} mapId='map-1' />);
    expect(dateRows()).toEqual([
      ['First visit', 'No date yet'],
      ['Landmarks seen', '0'],
    ]);
  });

  it('shows the notes when there are some', () => {
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage()} mapId='map-1' note='Croissants every morning.' />);
    expect(page().querySelector('[data-country-page-note]').textContent).toBe('Croissants every morning.');
    expect(page().querySelector('[data-country-page-sights]')).toBeNull();
    expect(page().querySelector('[aria-label="Notes on France"] .cpage-notes-heading').textContent).toBe('Wish you were here');
  });

  it('lists the landmarks seen there while it has no notes, each with the day it was first seen', () => {
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage()} mapId='map-1' />);
    expect(page().querySelector('[data-country-page-note]')).toBeNull();
    expect([...page().querySelectorAll('[data-country-page-sights] li')].map((li) => li.textContent)).toEqual(['Eiffel Tower, 12 Apr 2019', 'Mont-Saint-Michel']);
  });

  it('says no landmarks have been seen there yet when it has neither', () => {
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage({ sights: [] })} mapId='map-1' />);
    expect(screen.getByText('No landmarks seen here yet.')).toBeTruthy();
    expect(page().querySelector('[data-country-page-sights]')).toBeNull();
  });

  it('sticks on a postmark of the country and up to four of its passport stamps', () => {
    const five = ['a', 'b', 'c', 'd', 'e'].map((id, i) => sight(`lm-${id}`, `Sight ${id}`, `2019-04-1${i}`));
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage({ sights: five })} mapId='map-1' />);
    expect(page().querySelector('[data-postmark] textPath').textContent).toBe('FRANCE');
    expect(page().querySelectorAll('.cpage-landmark-stamp')).toHaveLength(4);
    // Its postage stamp's scene is picked for the country (25 Dec 2026, the user: "yes pick a
    // random one per country"), with a stamp's words, not the country's name
    expect(page().querySelector('.cpage-postage [data-stamp-scene]').getAttribute('data-stamp-scene')).toBe(sceneForPlace('FR'));
    expect(page().querySelector('.scrap-postage-name').textContent).toBe(SCENE_CAPTIONS[sceneForPlace('FR')]);
    expect(page().querySelector('.scrap-postage-name').textContent).not.toBe('France');
    expect(page().querySelector('.cpage-stamps-area').getAttribute('aria-hidden')).toBe('true');
  });

  it('fetches the map’s photos of the country only once the page nears the screen', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo(1), photo(2)], nextCursor: null });
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage()} mapId='map-1' />);
    expect(getPhotoPage).not.toHaveBeenCalled();
    reach(page());
    expect(getPhotoPage).toHaveBeenCalledWith({ mapId: 'map-1', country: 'FR', limit: 30, display: true });
    await waitFor(() => expect(page().querySelectorAll('[data-sight-print]')).toHaveLength(2));
    // How many there are isn't known, so the label doesn't say
    expect(screen.getByLabelText('Open photo 1 of France')).toBeTruthy();
    expect(page().querySelector('[data-sight-prints]').getAttribute('data-look')).toBe('postcard');
  });

  it('says when the map has no photos of the country', async () => {
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage()} mapId='map-1' />);
    reach(page());
    await waitFor(() => expect(page().querySelector('[data-sight-prints="none"]')).toBeTruthy());
    expect(page().querySelector('[data-sight-prints="none"]').textContent).toBe('No photos of France on the map yet.');
  });

  it('draws a blank page as its design with the pictures and names left out', () => {
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage()} mapId='map-1' blank note='Croissants every morning.' />);
    expect(page().getAttribute('data-blank')).toBe('');
    expect(page().getAttribute('data-design')).toBe('collage');
    const heading = page().querySelector('h3');
    expect(heading.textContent).toBe('A blank page');
    expect(page().getAttribute('aria-labelledby')).toBe(heading.id);
    expect(screen.getByText('A blank page').classList.contains('sr-only')).toBe(true);
    // No name, poster, photos, stamps, notes or dates
    expect(page().textContent).not.toContain('France');
    expect(page().textContent).not.toContain('Croissants');
    expect(page().textContent).not.toContain('Eiffel Tower');
    expect(page().querySelector('img')).toBeNull();
    expect(page().querySelector('[data-country-page-poster]')).toBeNull();
    expect(page().querySelector('.cpage-poster-empty [data-doodle="mountains"]')).toBeTruthy();
    expect(page().querySelector('[data-sight-prints]')).toBeNull();
    expect(page().querySelectorAll('.scrap-print')).toHaveLength(6);
    expect(page().querySelector('[data-postmark]')).toBeNull();
    expect(page().querySelector('.cpage-landmark-stamp')).toBeNull();
    expect(page().querySelector('[data-map-scrap]')).toBeNull();
    expect([...page().querySelectorAll('[data-country-page-dates] dd')].map((dd) => dd.textContent)).toEqual(['', '']);
    expect(page().querySelector('[aria-label="Notes on this page"]')).toBeTruthy();
    // and asks for no photos, even near the screen
    reach(page());
    expect(getPhotoPage).not.toHaveBeenCalled();
  });

  it('holds a blank page’s empty frames as its design holds photos', () => {
    const corners = render(<ScrapbookCountryPage design={scrapbookDesign('keepsake')} page={countryPage()} mapId='map-1' blank />);
    const frames = [...page().querySelectorAll('.cpage-photos-area .scrap-print')];
    expect(frames.every((frame) => frame.getAttribute('data-look') === 'corners')).toBe(true);
    expect(frames.every((frame) => frame.querySelectorAll('[data-corner]').length === 4)).toBe(true);
    corners.unmount();
    render(<ScrapbookCountryPage design={scrapbookDesign('journal')} page={countryPage()} mapId='map-1' blank />);
    expect(page().querySelectorAll('.cpage-photos-area .scrap-print-caption')).toHaveLength(6);
  });

  it('gives each country’s page a postage stamp scene of its own', () => {
    const places = [
      ['FR', 'France'],
      ['JP', 'Japan'],
      ['BR', 'Brazil'],
      ['KE', 'Kenya'],
      ['PE', 'Peru'],
    ];
    const scenes = places.map(([code, name]) => {
      const { unmount } = render(<ScrapbookCountryPage design={COLLAGE} page={countryPage({ id: `country:${code}`, countryCode: code, name, sights: [] })} mapId='map-1' />);
      const scene = page().querySelector('.cpage-postage [data-stamp-scene]').getAttribute('data-stamp-scene');
      unmount();
      return scene;
    });
    expect(scenes).toEqual(places.map(([code]) => sceneForPlace(code)));
    expect(new Set(scenes).size).toBeGreaterThan(1);
  });

  it('takes each book’s card, its holder for the poster and its own drawings', () => {
    const holders = { collage: '.cpage-poster-tape-end', journal: '.cpage-clip', night: '.cpage-poster .scrap-corners', keepsake: '.cpage-poster .scrap-corners' };
    for (const design of SCRAPBOOK_DESIGNS) {
      for (const flip of [false, true]) {
        const { unmount } = render(<ScrapbookCountryPage design={design} page={countryPage()} mapId='map-1' flip={flip} />);
        expect(page().getAttribute('data-design'), design.id).toBe(design.id);
        expect(page().getAttribute('data-paper'), design.id).toBe(design.paper);
        expect(page().hasAttribute('data-flip'), design.id).toBe(flip);
        expect(page().querySelector(holders[design.id]), design.id).toBeTruthy();
        // The country's own scene in every book
        expect(page().querySelector('.cpage-postage [data-stamp-scene]').getAttribute('data-stamp-scene'), design.id).toBe(sceneForPlace('FR'));
        // The ribbon only where the book has one; a swoosh under the name on the journal and the black album
        expect(Boolean(page().querySelector('.cpage-ribbon')), design.id).toBe(Boolean(design.ribbon));
        expect(Boolean(page().querySelector('.cpage-swoosh')), design.id).toBe(design.id === 'journal' || design.id === 'night');
        // No tape on the black album's notes
        expect(Boolean(page().querySelector('.cpage-notes-tape')), design.id).toBe(design.id !== 'night');
        expect(page().querySelector('.cpage-notes-heading').textContent, design.id).toBe(design.notesHeading);
        unmount();
      }
    }
  });

  it('keeps its art from screen readers', () => {
    render(<ScrapbookCountryPage design={COLLAGE} page={countryPage()} mapId='map-1' />);
    for (const art of page().querySelectorAll('[data-doodle], .scrap-tape, [data-map-scrap], [data-postmark], .scrap-rings')) {
      expect(art.closest('[aria-hidden="true"]')).toBeTruthy();
    }
  });
});
