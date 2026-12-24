// A sight's photos stuck on its scrapbook page (src/components/scrapbook/ScrapbookPrints.jsx;
// 15 Dec 2026): fetched only as the page nears the screen, a few as prints held as its card holds
// them, the rest behind "All N photos".
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import ScrapbookPrints from '@/components/scrapbook/ScrapbookPrints';
import { getPhotoPage } from '@/api/travelApi';
import { clearPanelCache } from '@/utils/data/panelCache';
import { hashOf } from '@/utils/passport/passportBook';
import { printTilt } from '@/utils/scrapbook/sights';

vi.mock('@/api/travelApi', () => ({ getPhotoPage: vi.fn() }));
vi.mock('@/components/photos/PhotoAlbumViewer', () => ({
  default: ({ photos, index, hasMore }) => (
    <div data-viewer='' data-index={index} data-count={photos.length} data-more={hasMore ? 'yes' : 'no'}>
      {photos[index].id}
    </div>
  ),
}));

const photo = (i) => ({
  id: `p${i}`,
  thumbUrl: `https://example.test/p${i}.jpg`,
  displayUrl: `https://example.test/p${i}-display.jpg`,
  caption: i === 1 ? 'Sunset' : null,
  takenAt: '2019-04-12T10:00:00.000Z',
});
const TAPES = [
  { tone: 'mint', pattern: 'dots' },
  { tone: 'blush', pattern: 'stripes' },
];
const sight = (photoCount) => ({ landmarkId: 'lm-eiffel', name: 'Eiffel Tower', photoCount, stampedOn: '2019-04-12', moments: [] });
// The viewer, once its code (lazy) has arrived
const viewerShown = () =>
  waitFor(() => {
    const viewer = document.querySelector('[data-viewer]');
    if (!viewer) throw new Error('No viewer yet');
    return viewer;
  });
const prints = () => [...document.querySelectorAll('[data-sight-print]')].map((b) => b.getAttribute('data-sight-print'));
const printsShown = () => [...document.querySelectorAll('.scrap-print')];

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
});

describe('ScrapbookPrints', () => {
  it('fetches nothing until the page is near the screen, holding the prints’ room meanwhile', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo(1), photo(2)], nextCursor: null });
    const { rerender } = render(<ScrapbookPrints mapId='map-1' sight={sight(2)} near={false} />);
    expect(getPhotoPage).not.toHaveBeenCalled();
    expect(document.querySelector('[data-sight-prints]').getAttribute('data-sight-prints')).toBe('loading');
    expect(printsShown()).toHaveLength(2);

    rerender(<ScrapbookPrints mapId='map-1' sight={sight(2)} near />);
    await waitFor(() => expect(prints()).toEqual(['p1', 'p2']));
    expect(getPhotoPage).toHaveBeenCalledWith({ mapId: 'map-1', landmark: 'lm-eiffel', limit: 30, display: true });
    expect(screen.getByLabelText('Open photo 1 of 2 of Eiffel Tower: Sunset')).toBeTruthy();
    expect(document.querySelector('[data-sight-all-photos]')).toBeNull();
  });

  it('shows six prints and the rest behind “All N photos”', async () => {
    getPhotoPage.mockResolvedValue({ photos: Array.from({ length: 8 }, (_, i) => photo(i + 1)), nextCursor: 'next' });
    render(<ScrapbookPrints mapId='map-1' sight={sight(40)} near />);
    await waitFor(() => expect(prints()).toHaveLength(6));
    fireEvent.click(screen.getByText('All 40 photos'));
    const viewer = await viewerShown();
    expect(viewer.getAttribute('data-index')).toBe('0');
    expect(viewer.getAttribute('data-count')).toBe('8');
    expect(viewer.getAttribute('data-more')).toBe('yes');
  });

  it('holds them as its card does: polaroids taped on kraft with a caption, tilted', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo(1), photo(2)], nextCursor: null });
    render(<ScrapbookPrints mapId='map-1' sight={sight(2)} near look='kraft' tapes={TAPES} />);
    await waitFor(() => expect(prints()).toHaveLength(2));
    expect(document.querySelector('[data-sight-prints]').getAttribute('data-look')).toBe('kraft');
    const [first, second] = printsShown();
    expect(first.getAttribute('data-look')).toBe('kraft');
    expect(first.querySelector('.scrap-tape').getAttribute('data-tone')).toBe('mint');
    expect(second.querySelector('.scrap-tape').getAttribute('data-tone')).toBe('blush');
    // Its caption, else the day it was taken
    expect([...document.querySelectorAll('.scrap-print-caption')].map((c) => c.textContent)).toEqual(['Sunset', '12 Apr 2019']);
    expect(first.style.getPropertyValue('--tilt')).toMatch(/^-?\d+(\.\d+)?deg$/);
  });

  it('puts the prints in black photo corners on ivory, straight and with no tape', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo(1), photo(2)], nextCursor: null });
    render(<ScrapbookPrints mapId='map-1' sight={sight(2)} near look='corners' tapes={TAPES} />);
    await waitFor(() => expect(prints()).toHaveLength(2));
    for (const print of printsShown()) {
      expect(print.querySelectorAll('.scrap-corners [data-corner]')).toHaveLength(4);
      expect(print.querySelector('.scrap-tape')).toBeNull();
      expect(print.style.getPropertyValue('--tilt')).toBe('0deg');
    }
    expect(document.querySelector('.scrap-print-caption')).toBeNull();
  });

  it('tapes the vintage card’s prints at both ends, and puts hearts on some of the black card’s', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo(1)], nextCursor: null });
    const { unmount } = render(<ScrapbookPrints mapId='map-1' sight={sight(1)} near look='postcard' tapes={TAPES} />);
    await waitFor(() => expect(prints()).toHaveLength(1));
    expect(printsShown()[0].querySelectorAll('.scrap-tape')).toHaveLength(2);
    unmount();

    clearPanelCache();
    getPhotoPage.mockResolvedValue({ photos: Array.from({ length: 6 }, (_, i) => photo(i + 1)), nextCursor: null });
    render(<ScrapbookPrints mapId='map-1' sight={sight(6)} near look='chalk' />);
    await waitFor(() => expect(prints()).toHaveLength(6));
    expect(document.querySelector('.scrap-tape')).toBeNull();
    // About one in three, chosen by the landmark and the print, the same every visit
    const hearts = [0, 1, 2, 3, 4, 5].filter((i) => hashOf(`heart:lm-eiffel:${i}`) % 3 === 0);
    expect(printsShown().map((print, i) => (print.querySelector('.scrap-print-heart') ? i : null)).filter((i) => i !== null)).toEqual(hearts);
  });

  it('opens the photo pressed full screen', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo(1), photo(2), photo(3)], nextCursor: null });
    render(<ScrapbookPrints mapId='map-1' sight={sight(3)} near />);
    await waitFor(() => expect(prints()).toHaveLength(3));
    fireEvent.click(screen.getByLabelText('Open photo 3 of 3 of Eiffel Tower'));
    const viewer = await viewerShown();
    expect(viewer.textContent).toBe('p3');
  });

  it('says a sight ticked with no photo has none, and asks for nothing', () => {
    render(<ScrapbookPrints mapId='map-1' sight={sight(0)} near />);
    expect(document.querySelector('[data-sight-prints="none"]').textContent).toBe('Been here, no photos of it on the map yet.');
    expect(getPhotoPage).not.toHaveBeenCalled();
  });

  it('says so when the photos can’t be loaded', async () => {
    getPhotoPage.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'No response from the server.' }));
    render(<ScrapbookPrints mapId='map-1' sight={sight(2)} near />);
    expect((await screen.findByRole('alert')).textContent).toBe('No response from the server.');
  });

  it('keeps a sight’s photos for the visit, so it shows them at once next time', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo(1)], nextCursor: null });
    const { unmount } = render(<ScrapbookPrints mapId='map-1' sight={sight(1)} near />);
    await waitFor(() => expect(prints()).toEqual(['p1']));
    unmount();
    render(<ScrapbookPrints mapId='map-1' sight={sight(1)} near />);
    expect(prints()).toEqual(['p1']);
    expect(getPhotoPage).toHaveBeenCalledTimes(1);
  });

  // The collage's prints taped at the other two corners: the 3rd and 5th (24 Dec 2026, the user's wish)
  it('tapes the vintage card’s 3rd and 5th prints at the other corners', async () => {
    getPhotoPage.mockResolvedValue({ photos: Array.from({ length: 6 }, (_, i) => photo(i + 1)), nextCursor: null });
    render(<ScrapbookPrints mapId='map-1' sight={sight(6)} near look='postcard' tapes={TAPES} />);
    await waitFor(() => expect(prints()).toHaveLength(6));
    expect(printsShown().map((print) => print.hasAttribute('data-tape-flip'))).toEqual([false, false, true, false, true, false]);
    for (const print of printsShown()) expect(print.querySelectorAll('.scrap-tape')).toHaveLength(2);
  });

  it('flips no tape on the other cards', async () => {
    getPhotoPage.mockResolvedValue({ photos: Array.from({ length: 6 }, (_, i) => photo(i + 1)), nextCursor: null });
    for (const look of ['kraft', 'chalk', 'corners']) {
      const { unmount } = render(<ScrapbookPrints mapId='map-1' sight={sight(6)} near look={look} tapes={TAPES} />);
      await waitFor(() => expect(prints()).toHaveLength(6));
      expect(document.querySelector('[data-tape-flip]'), look).toBeNull();
      unmount();
    }
  });
});

// A country's own page's photos (24 Dec 2026): the map's photos of the country, how many not
// known till they come
describe('ScrapbookPrints for a country', () => {
  const FRANCE = { id: 'country:FR', name: 'France' };

  it('holds a full set of frames till the photos come, and asks for the country’s once near', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo(1), photo(2)], nextCursor: null });
    const { rerender } = render(<ScrapbookPrints mapId='map-1' sight={FRANCE} country='FR' near={false} look='postcard' />);
    expect(getPhotoPage).not.toHaveBeenCalled();
    expect(document.querySelector('[data-sight-prints]').getAttribute('data-sight-prints')).toBe('loading');
    expect(printsShown()).toHaveLength(6);

    rerender(<ScrapbookPrints mapId='map-1' sight={FRANCE} country='FR' near look='postcard' />);
    await waitFor(() => expect(prints()).toEqual(['p1', 'p2']));
    expect(getPhotoPage).toHaveBeenCalledWith({ mapId: 'map-1', country: 'FR', limit: 30, display: true });
    expect(document.querySelector('[data-sight-prints]').getAttribute('data-sight-prints')).toBe('ready');
    // How many there are isn't known, so the label doesn't say
    expect(screen.getByLabelText('Open photo 1 of France: Sunset')).toBeTruthy();
    expect(screen.getByLabelText('Open photo 2 of France')).toBeTruthy();
    expect(document.querySelector('[data-sight-all-photos]')).toBeNull();
  });

  it('tilts its prints by its page', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo(1), photo(2)], nextCursor: null });
    render(<ScrapbookPrints mapId='map-1' sight={FRANCE} country='FR' near look='postcard' />);
    await waitFor(() => expect(prints()).toHaveLength(2));
    expect(printsShown().map((print) => print.style.getPropertyValue('--tilt'))).toEqual([`${printTilt('country:FR', 0)}deg`, `${printTilt('country:FR', 1)}deg`]);
  });

  it('says when the map has no photos of the country', async () => {
    getPhotoPage.mockResolvedValue({ photos: [], nextCursor: null });
    render(<ScrapbookPrints mapId='map-1' sight={FRANCE} country='FR' near />);
    await waitFor(() => expect(document.querySelector('[data-sight-prints="none"]')).toBeTruthy());
    expect(document.querySelector('[data-sight-prints="none"]').textContent).toBe('No photos of France on the map yet.');
  });

  it('offers “All the photos” when there are more than six', async () => {
    getPhotoPage.mockResolvedValue({ photos: Array.from({ length: 7 }, (_, i) => photo(i + 1)), nextCursor: null });
    render(<ScrapbookPrints mapId='map-1' sight={FRANCE} country='FR' near />);
    await waitFor(() => expect(prints()).toHaveLength(6));
    fireEvent.click(screen.getByText('All the photos'));
    const viewer = await viewerShown();
    expect(viewer.getAttribute('data-index')).toBe('0');
    expect(viewer.getAttribute('data-count')).toBe('7');
  });

  it('offers “All the photos” when the server has more to send, even with six or fewer', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo(1), photo(2), photo(3)], nextCursor: 'next' });
    render(<ScrapbookPrints mapId='map-1' sight={FRANCE} country='FR' near />);
    await waitFor(() => expect(prints()).toHaveLength(3));
    expect(screen.getByText('All the photos')).toBeTruthy();
    fireEvent.click(screen.getByText('All the photos'));
    expect((await viewerShown()).getAttribute('data-more')).toBe('yes');
  });

  it('says so when the country’s photos can’t be loaded', async () => {
    getPhotoPage.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'No response from the server.' }));
    render(<ScrapbookPrints mapId='map-1' sight={FRANCE} country='FR' near />);
    expect((await screen.findByRole('alert')).textContent).toBe('No response from the server.');
    expect(document.querySelector('[data-sight-prints="none"]')).toBeNull();
  });

  it('keeps the country’s photos for the visit, none included, so it says so at once next time', async () => {
    getPhotoPage.mockResolvedValue({ photos: [], nextCursor: null });
    const { unmount } = render(<ScrapbookPrints mapId='map-1' sight={FRANCE} country='FR' near />);
    await waitFor(() => expect(document.querySelector('[data-sight-prints="none"]')).toBeTruthy());
    unmount();
    render(<ScrapbookPrints mapId='map-1' sight={FRANCE} country='FR' near />);
    expect(document.querySelector('[data-sight-prints="none"]')).toBeTruthy();
    expect(getPhotoPage).toHaveBeenCalledTimes(1);
  });
});
