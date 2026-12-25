// One sight seen as a scrapbook page on fine card (src/components/scrapbook/ScrapbookEntry.jsx;
// 15 Dec 2026, the user's wishes: the model as the main picture, some information about it,
// then the photos; then "fine quality card pages ... random art work, stuck in images, well laid
// out infomation areas").
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import ScrapbookEntry from '@/components/scrapbook/ScrapbookEntry';
import { getPhotoPage } from '@/api/travelApi';
import { clearPanelCache } from '@/utils/data/panelCache';
import { modelForLandmark } from '@/utils/map/celebrationModels';
import { SCRAPBOOK_PAPERS } from '@/utils/scrapbook/scrapbook';
import { stampTintFor } from '@/utils/scrapbook/stampModel';
import { sceneCaption, sceneForPlace } from '@/utils/scrapbook/stampScenes';
import { install, reach, uninstall } from './observer';

vi.mock('@/api/travelApi', () => ({ getPhotoPage: vi.fn() }));
vi.mock('@/hooks/useModelFacts', () => ({
  default: () => ({
    TEXT_LICENCE: ['CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/'],
    MODEL_FACTS: { 'eiffel-tower': { article: 'Eiffel Tower', text: 'A lattice tower on the Champ de Mars.', built: '1887', height: 330 } },
  }),
}));
vi.mock('@/components/map/celebration/LandmarkPhotoPrint', () => ({
  default: ({ slug, pop }) => <div data-commons-print={slug} data-pop={String(pop)} />,
}));

const EIFFEL = { id: 'lm-eiffel', name: 'Eiffel Tower', slug: 'eiffel-tower', wikidataId: 'Q243', countryCode: 'FR', isUnesco: false, latitude: 48.8584, longitude: 2.2945 };
const NO_MODEL = { id: 'lm-x', name: 'Somewhere quiet', slug: 'somewhere-quiet', wikidataId: 'Q0', countryCode: 'FR', isUnesco: true, latitude: 46, longitude: 2 };
const sight = (extra = {}) => ({
  landmarkId: 'lm-eiffel',
  name: 'Eiffel Tower',
  isUnesco: false,
  stampedOn: '2019-04-12',
  photoCount: 1,
  ticked: false,
  photo: null,
  countryCode: 'FR',
  moments: [{ id: 'mo-1', title: 'Got engaged', kind: 'ENGAGED', happenedOn: '2019-04-12', datePrecision: 'DAY' }],
  ...extra,
});
const page = () => document.querySelector('[data-sight-entry]');
// When and where, as its list says it
const seenRows = () => [...page().querySelectorAll('[data-sight-seen] > div')].map((row) => [row.querySelector('dt').textContent, row.querySelector('dd').textContent]);
const factLabels = () => [...page().querySelectorAll('.scrap-facts dt')].map((dt) => dt.textContent);

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  install();
  getPhotoPage.mockResolvedValue({ photos: [], nextCursor: null });
});
afterEach(uninstall);

describe('ScrapbookEntry', () => {
  it('is a card in the binder named by its landmark, its card and which way round it is', () => {
    render(<ScrapbookEntry sight={sight()} landmark={EIFFEL} paper='chalk' flip mapId='map-1' />);
    const heading = page().querySelector('h3');
    expect(heading.textContent).toBe('Eiffel Tower');
    expect(page().getAttribute('aria-labelledby')).toBe(heading.id);
    expect(page().querySelectorAll('.scrap-ring')).toHaveLength(3);
    expect(page().getAttribute('data-sight-paper')).toBe('chalk');
    expect(page().getAttribute('data-paper')).toBe('chalk');
    expect(page().hasAttribute('data-flip')).toBe(true);
    expect(page().classList.contains('poster-look')).toBe(true);
  });

  it('is kraft the right way round unless told', () => {
    render(<ScrapbookEntry sight={sight()} landmark={EIFFEL} mapId='map-1' />);
    expect(page().getAttribute('data-sight-paper')).toBe('kraft');
    expect(page().hasAttribute('data-flip')).toBe(false);
  });

  it('shows its landmark’s model, when and where it was seen, what its card says and the moments there', () => {
    render(<ScrapbookEntry sight={sight()} landmark={EIFFEL} paper='kraft' mapId='map-1' />);
    expect(modelForLandmark(EIFFEL)).toBeTruthy();
    expect(page().querySelector('[data-sight-picture]').getAttribute('data-sight-picture')).toBe('model');
    expect(page().querySelector('[data-sight-model]').getAttribute('data-sight-model')).toBe(modelForLandmark(EIFFEL).id);
    expect(seenRows()).toEqual([
      ['Where', 'France'],
      ['First seen', '12 Apr 2019'],
      ['Photos', '1'],
    ]);
    expect(page().querySelector('[aria-label="About Eiffel Tower"]').textContent).toContain('A lattice tower on the Champ de Mars.');
    expect(factLabels()).toEqual(['Dates from', 'Height']);
    expect(page().textContent).toContain('Text from Wikipedia’s article Eiffel Tower (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
    // Only the credit links to the article: no "Read more on Wikipedia" on a page (the user's wish)
    expect(page().textContent).not.toContain('Read more');
    expect(page().querySelectorAll('a')).toHaveLength(2);
    expect(page().querySelector('[data-sight-moments]').textContent).toContain('Got engaged, 12 Apr 2019');
    expect(page().querySelector('[data-sight-stamp] svg')).toBeTruthy();
  });

  it('has the same parts on every card, in the same order, and when and where said once', () => {
    for (const paper of SCRAPBOOK_PAPERS) {
      for (const flip of [false, true]) {
        const { unmount } = render(<ScrapbookEntry sight={sight()} landmark={EIFFEL} paper={paper} flip={flip} mapId='map-1' />);
        expect(page().querySelectorAll('[data-sight-seen]')).toHaveLength(1);
        expect(seenRows()[0]).toEqual(['Where', 'France']);
        const parts = [...page().querySelectorAll('h3, [data-sight-seen], [data-sight-picture], .scrap-about, [data-sight-moments], [data-sight-prints], [data-sight-stamp]')];
        const order = parts.map((el) => (el.matches('h3') ? 'name' : el.matches('[data-sight-seen]') ? 'seen' : el.matches('[data-sight-picture]') ? 'picture' : el.matches('.scrap-about') ? 'about' : el.matches('[data-sight-moments]') ? 'moments' : el.matches('[data-sight-prints]') ? 'photos' : 'stamp'));
        // The postcard says when and where on its back's address lines, inside the words about it
        expect(order).toEqual(paper === 'postcard' ? ['name', 'picture', 'about', 'seen', 'moments', 'photos', 'stamp'] : ['name', 'seen', 'picture', 'about', 'moments', 'photos', 'stamp']);
        unmount();
      }
    }
  });

  it('says how many prints it holds, so one or two are drawn big (the user: “loads of wasted space”)', () => {
    const photo = (id) => ({ id, avif: `${id}.avif`, webp: `${id}.webp` });
    for (const photos of [[photo('a')], [photo('a'), photo('b'), photo('c')]]) {
      const { unmount } = render(<ScrapbookEntry sight={sight()} landmark={EIFFEL} paper='kraft' mapId='map-1' examplePhotos={photos} />);
      expect(page().querySelector('.scrap-print-list').getAttribute('data-count')).toBe(String(photos.length));
      expect(page().querySelectorAll('.scrap-print-list > li')).toHaveLength(photos.length);
      unmount();
    }
  });

  it('sticks a scrap of the map, the place’s postage stamp and its postmark on every card', () => {
    for (const paper of SCRAPBOOK_PAPERS) {
      const { unmount } = render(<ScrapbookEntry sight={sight()} landmark={EIFFEL} paper={paper} mapId='map-1' />);
      expect(page().querySelector('[data-map-scrap="FR"] [data-map-scrap-pin]')).toBeTruthy();
      expect(page().querySelectorAll('[data-postage-stamp]')).toHaveLength(1);
      // A decorative stamp, its scene and shade picked for the country (25 Dec 2026, the user:
      // "replace any stamps on the site with these"): no landmark model, no country's name
      const stamp = page().querySelector('[data-postage-stamp]');
      expect(stamp.getAttribute('data-postage-kind')).toBe('drawn');
      expect(stamp.querySelector(`[data-stamp-scene="${sceneForPlace('FR')}"]`)).toBeTruthy();
      expect(stamp.querySelector('img')).toBeNull();
      expect(stamp.style.getPropertyValue('--stamp-field')).toBe(`var(--${stampTintFor('FR')})`);
      expect(stamp.querySelector('.scrap-postage-name').textContent).toBe(sceneCaption(sceneForPlace('FR')));
      expect(page().querySelector('[data-postmark] textPath').textContent).toBe('FRANCE');
      for (const art of page().querySelectorAll('[data-doodle], [data-map-scrap], [data-postage-stamp], .scrap-tape, .scrap-keep-area')) {
        expect(art.closest('[aria-hidden="true"]')).toBeTruthy();
      }
      unmount();
    }
  });

  it('draws each card’s own pieces', () => {
    const pieces = {
      kraft: ['.scrap-clip', '.scrap-swoosh', '.scrap-corner-doodle'],
      chalk: ['.scrap-swoosh', '.scrap-corner-doodle'],
      corners: ['.scrap-mount', '.scrap-corners', '.scrap-tag-string', '.scrap-about-tape', '.scrap-corner-doodle'],
      postcard: ['.scrap-collage', '.scrap-model-rose', '.scrap-postcard-corner', '.scrap-address'],
    };
    for (const paper of SCRAPBOOK_PAPERS) {
      const { unmount } = render(<ScrapbookEntry sight={sight()} landmark={EIFFEL} paper={paper} mapId='map-1' />);
      for (const piece of pieces[paper]) expect(page().querySelector(piece), `${paper} ${piece}`).toBeTruthy();
      expect(page().querySelector('.scrap-about-heading').textContent).toBe(paper === 'postcard' ? 'Wish you were here' : 'Good to know');
      unmount();
    }
  });

  it('has little things drawn and stuck round its edges, behind everything, none its own doodles', () => {
    for (const paper of SCRAPBOOK_PAPERS) {
      const { unmount } = render(<ScrapbookEntry sight={sight()} landmark={EIFFEL} paper={paper} mapId='map-1' />);
      const fluff = page().querySelector('[data-page-fluff]');
      expect(fluff.compareDocumentPosition(page().querySelector('.scrap-grid')) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
      const names = [...fluff.querySelectorAll('[data-spot]')].map((bit) => bit.getAttribute('data-doodle'));
      expect(names).toHaveLength(8);
      for (const own of [page().querySelector('.scrap-corner-doodle'), page().querySelector('.scrap-model-doodle')]) if (own) expect(names).not.toContain(own.getAttribute('data-doodle'));
      unmount();
    }
  });

  it('looks the same at every visit', () => {
    const shape = () => [...page().querySelectorAll('[data-doodle], .scrap-tape, [data-stickers]')].map((el) => el.getAttribute('data-doodle') || el.getAttribute('data-tone') || el.getAttribute('data-stickers'));
    const first = render(<ScrapbookEntry sight={sight()} landmark={EIFFEL} paper='corners' mapId='map-1' />);
    const before = shape();
    first.unmount();
    render(<ScrapbookEntry sight={sight()} landmark={EIFFEL} paper='corners' mapId='map-1' />);
    expect(shape()).toEqual(before);
  });

  it('shows its photo from Wikimedia Commons while its landmark has no model, standing still', () => {
    render(<ScrapbookEntry sight={sight({ landmarkId: 'lm-x', name: 'Somewhere quiet', isUnesco: true, moments: [] })} landmark={NO_MODEL} mapId='map-1' />);
    expect(page().querySelector('[data-sight-picture]').getAttribute('data-sight-picture')).toBe('photo');
    const print = page().querySelector('[data-commons-print]');
    expect(print.getAttribute('data-commons-print')).toBe('somewhere-quiet');
    expect(print.getAttribute('data-pop')).toBe('false');
    expect(factLabels()).toEqual(['World Heritage']);
    expect(page().querySelector('[data-sight-moments]')).toBeNull();
  });

  it('fetches its photos only once it nears the screen', () => {
    render(<ScrapbookEntry sight={sight()} landmark={EIFFEL} mapId='map-1' />);
    expect(getPhotoPage).not.toHaveBeenCalled();
    reach(page());
    expect(getPhotoPage).toHaveBeenCalledWith({ mapId: 'map-1', landmark: 'lm-eiffel', limit: 30, display: true });
  });

  it('says when a ticked sight with no photo was ticked, and that it has no photos', () => {
    render(<ScrapbookEntry sight={sight({ photoCount: 0, ticked: true, stampedOn: '2026-12-03' })} landmark={EIFFEL} mapId='map-1' />);
    expect(seenRows()).toEqual([
      ['Where', 'France'],
      ['Been here', '3 Dec 2026'],
    ]);
    expect(page().querySelector('[data-sight-prints="none"]')).toBeTruthy();
  });

  it('waits for the landmarks list with its passport name and an empty space for the picture', () => {
    render(<ScrapbookEntry sight={sight()} landmark={null} mapId='map-1' />);
    expect(page().querySelector('h3').textContent).toBe('Eiffel Tower');
    expect(page().querySelector('[data-sight-picture]').getAttribute('data-sight-picture')).toBe('photo');
    expect(page().querySelector('[data-commons-print]')).toBeNull();
    expect(page().querySelector('.scrap-model-empty')).toBeTruthy();
  });
});
