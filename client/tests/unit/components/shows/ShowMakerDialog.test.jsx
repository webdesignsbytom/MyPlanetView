// "Make a slideshow" (components/shows/; 25 Nov 2026, the user's wish; saved since 27 Nov
// 2026; docs/API.md "Photo slideshows"): choose photos, a title, the order and the speed, then
// save it with its link, as many as the map's plan keeps
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import ShowMakerDialog from '@/components/shows/ShowMakerDialog';
import ShareShow from '@/components/shows/ShareShow';
import { createPhotoShow, getMapPhotoShows } from '@/api/photoShowsApi';
import usePhotoPage from '@/hooks/usePhotoPage';
import usePhotoTags from '@/hooks/usePhotoTags';
import { UpgradeDialogContext } from '@/hooks/useUpgradeDialog';
import { trackKeepsakeMade } from '@/utils/analytics/siteActions';
import { clearPanelCache } from '@/utils/data/panelCache';
import { keepPhotoShows, keptPhotoShows } from '@/utils/shows/showsCache';

vi.mock('@/api/photoShowsApi', () => ({ createPhotoShow: vi.fn(), getMapPhotoShows: vi.fn() }));
vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
vi.mock('@/hooks/usePhotoTags', () => ({ default: vi.fn(() => ({ tags: null, loading: false, error: null, setTags: () => {} })) }));
vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({ ...(await importOriginal()), trackKeepsakeMade: vi.fn() }));

const PHOTOS = [
  { id: 'p-new', thumbUrl: '/n.jpg', takenAt: '2025-08-01T10:00:00.000Z', caption: 'Beach' },
  { id: 'p-old', thumbUrl: '/o.jpg', takenAt: '2019-03-01T10:00:00.000Z', caption: 'Castle' },
  { id: 'p-hidden', thumbUrl: '/h.jpg', takenAt: '2020-01-01T10:00:00.000Z', caption: 'Secret', hidden: true },
  { id: 'v-1', kind: 'VIDEO', thumbUrl: '/v.jpg', takenAt: null, caption: 'Waves', durationS: 30 },
];
const SHOW = { id: 's1', code: 'SPN2-SHW8-TRP5', title: 'Portugal', seconds: 8, photoIds: ['p-old', 'p-new'], photoCount: 2 };

const tile = (id) => document.querySelector(`[data-show-photo="${id}"]`);
const makeButton = () => screen.getByText('Save the slideshow').closest('button');
const saved = (n, limit = 25, plan = 'REGULAR') => ({ shows: Array.from({ length: n }, (_, i) => ({ id: `s${i}` })), limit, plan });

let more;
beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  more = vi.fn();
  usePhotoPage.mockReturnValue({ photos: PHOTOS, loading: false, error: null, nextCursor: 'c1', loadMore: more });
  usePhotoTags.mockReturnValue({ tags: null, loading: false, error: null, setTags: () => {} });
  createPhotoShow.mockResolvedValue({ show: SHOW });
  getMapPhotoShows.mockResolvedValue(saved(1));
});

const open = (props = {}) => {
  const onClose = vi.fn();
  render(
    <MemoryRouter>
      <ShowMakerDialog mapId='map-1' source={{ mapId: 'map-1', country: 'PT', display: true }} defaultTitle='Portugal' onClose={onClose} {...props} />
    </MemoryRouter>,
  );
  return { onClose };
};

describe('ShowMakerDialog', () => {
  it('lists the photos to choose from the gallery it was opened from, its title filled in', () => {
    open();
    expect(document.querySelector('[role="dialog"]').textContent).toContain('Make a slideshow');
    expect(usePhotoPage).toHaveBeenCalledWith({ mapId: 'map-1', country: 'PT', display: true });
    expect(screen.getByLabelText('Title').value).toBe('Portugal');
    expect(screen.getByText('None chosen yet')).toBeTruthy();
    expect(makeButton().disabled).toBe(true);
    // A hidden photo can't go in, and says so
    expect(tile('p-hidden').disabled).toBe(true);
    expect(tile('p-hidden').textContent).toContain('hidden: it can’t go in a slideshow');
    // A video says what it is
    expect(tile('v-1').textContent).toContain('Video, 30 seconds: Waves');
    fireEvent.click(screen.getByText('Show more photos'));
    expect(more).toHaveBeenCalled();
  });

  // 19 Dec 2026, the user's wish: the photos side by side, no frames and no gaps
  it('lays the photos edge to edge with no frame, a chosen one shown by its tick', () => {
    open();
    const list = document.querySelector('[data-show-photos]');
    expect(list.className).not.toMatch(/\bgap-/);
    expect(tile('p-new').className).not.toMatch(/\bborder/);
    expect(tile('p-new').querySelector('svg')).toBeNull();
    fireEvent.click(tile('p-new'));
    expect(tile('p-new').getAttribute('aria-pressed')).toBe('true');
    expect(tile('p-new').className).not.toMatch(/\bborder/);
    expect(tile('p-new').querySelector('svg')).not.toBeNull();
    // "Hidden" lies over its photo's foot, so every row is as tall as the next
    const hiddenWord = [...tile('p-hidden').parentElement.children].find((el) => el.textContent === 'Hidden');
    expect(hiddenWord.className).toContain('absolute');
  });

  // docs/history/HISTORY.md job 11: a slideshow of a tag's photos
  it('narrows the photos to one of the map’s tags, and shows no filter on a map without tags', () => {
    const { unmount } = render(
      <MemoryRouter>
        <ShowMakerDialog mapId='map-1' source={{ mapId: 'map-1', display: true }} defaultTitle='All' onClose={() => {}} />
      </MemoryRouter>,
    );
    expect(document.querySelector('[data-tag-filter]')).toBeNull();
    unmount();
    usePhotoTags.mockReturnValue({ tags: [{ tag: 'sunset', count: 3 }, { tag: 'Food', count: 1 }], loading: false, error: null, setTags: () => {} });
    open();
    const select = document.querySelector('[data-tag-filter] select');
    expect([...select.options].map((o) => o.textContent)).toEqual(['Any tag', 'sunset (3 photos)', 'Food (1 photo)']);
    fireEvent.change(select, { target: { value: 'sunset' } });
    expect(usePhotoPage).toHaveBeenLastCalledWith({ mapId: 'map-1', country: 'PT', display: true, search: { tag: 'sunset' } });
    fireEvent.change(select, { target: { value: '' } });
    expect(usePhotoPage).toHaveBeenLastCalledWith({ mapId: 'map-1', country: 'PT', display: true });
  });

  it('ticks photos and saves it with its link, oldest first by default, at the speed chosen', async () => {
    open();
    fireEvent.click(tile('p-new'));
    fireEvent.click(tile('p-old'));
    expect(tile('p-new').getAttribute('aria-pressed')).toBe('true');
    expect(screen.getByText('2 chosen')).toBeTruthy();
    fireEvent.change(screen.getByLabelText('Each photo stays up for'), { target: { value: '8' } });
    fireEvent.click(makeButton());
    await waitFor(() => expect(createPhotoShow).toHaveBeenCalled());
    expect(createPhotoShow).toHaveBeenCalledWith('map-1', { title: 'Portugal', photoIds: ['p-old', 'p-new'], seconds: 8 });
    // Saved: its link to copy or open, and where it's kept
    expect(await screen.findByText(/“Portugal” is saved: 2 photos/)).toBeTruthy();
    expect(trackKeepsakeMade).toHaveBeenCalledTimes(1);
    expect(trackKeepsakeMade).toHaveBeenCalledWith('slideshow');
    expect(screen.getByText(/kept in the photo album’s “Saved slideshows”/)).toBeTruthy();
    expect(screen.getByLabelText('Link to Portugal').value).toBe(`${window.location.origin}/show/SPN2-SHW8-TRP5`);
    const openIt = screen.getByLabelText('Open Portugal (opens in a new tab)');
    expect(openIt.textContent).toBe('Open it');
    expect(openIt.getAttribute('target')).toBe('_blank');
  });

  it('plays them in the order chosen when asked, with the usual title for an empty one', async () => {
    open({ defaultTitle: '' });
    fireEvent.click(tile('p-new'));
    fireEvent.click(tile('v-1'));
    fireEvent.click(tile('p-old'));
    fireEvent.click(screen.getByLabelText('The order I chose them in'));
    fireEvent.click(makeButton());
    await waitFor(() => expect(createPhotoShow).toHaveBeenCalled());
    expect(createPhotoShow.mock.calls[0][1]).toEqual({ title: 'A slideshow', photoIds: ['p-new', 'v-1', 'p-old'], seconds: 5 });
  });

  it('chooses all it can and clears them, never a hidden one', () => {
    open();
    fireEvent.click(screen.getByText('Choose all'));
    expect(screen.getByText('3 chosen')).toBeTruthy();
    expect(tile('p-hidden').getAttribute('aria-pressed')).toBe('false');
    fireEvent.click(screen.getByText('Clear'));
    expect(screen.getByText('None chosen yet')).toBeTruthy();
  });

  // Photos chosen in the photo album first (17 Dec 2026, the user's redesign): ticked to start
  // with, never a hidden one
  it('starts with the photos chosen in the album ticked', () => {
    open({ startWith: [PHOTOS[1], PHOTOS[2]] });
    expect(screen.getByText('1 chosen')).toBeTruthy();
    expect(tile('p-old').getAttribute('aria-pressed')).toBe('true');
    expect(tile('p-hidden').getAttribute('aria-pressed')).toBe('false');
  });

  it('says why it couldn’t be made, and stays open', async () => {
    createPhotoShow.mockRejectedValue(Object.assign(new Error('no'), { friendlyMessage: 'Offline.' }));
    open();
    fireEvent.click(tile('p-old'));
    fireEvent.click(makeButton());
    expect(await screen.findByText('Offline.')).toBeTruthy();
    expect(screen.getByLabelText('Title')).toBeTruthy();
    expect(trackKeepsakeMade).not.toHaveBeenCalled();
  });

  // 27 Nov 2026, the user's wish: 2, 10 or 25 saved a map, by its plan (2, 25 or 100 since 29 Nov 2026)
  it('says how many the map has saved of what its plan keeps', async () => {
    open();
    expect((await screen.findByText('1 of 25 saved on this map')).hasAttribute('data-shows-saved')).toBe(true);
    expect(getMapPhotoShows).toHaveBeenCalledWith('map-1');
    // Saving one counts it
    fireEvent.click(tile('p-old'));
    fireEvent.click(makeButton());
    await screen.findByText('Make another');
    fireEvent.click(screen.getByText('Make another'));
    expect(screen.getByText('2 of 25 saved on this map')).toBeTruthy();
  });

  // 14 Dec 2026: the map page keeps the list (utils/shows/showsCache.js), so the count shows at
  // once, and a new one joins it, so the share dialog lists it with no spinner
  it('counts from the list the map page kept at once, and adds the one it saves to it', async () => {
    keepPhotoShows('map-1', saved(1));
    getMapPhotoShows.mockReturnValue(new Promise(() => {}));
    open();
    expect(screen.getByText('1 of 25 saved on this map')).toBeTruthy();
    fireEvent.click(tile('p-old'));
    fireEvent.click(makeButton());
    await screen.findByText('Make another');
    expect(keptPhotoShows('map-1').shows.map((show) => show.id)).toEqual(['s1', 's0']);
  });

  it('says so before anything is chosen once the map is full, and offers the plans below First Class', async () => {
    getMapPhotoShows.mockResolvedValue(saved(2, 2, 'FREE'));
    const { unmount } = render(
      <MemoryRouter>
        <ShowMakerDialog mapId='map-1' source={{ mapId: 'map-1' }} onClose={() => {}} />
      </MemoryRouter>,
    );
    const note = await waitFor(() => {
      const found = document.querySelector('[data-shows-full]');
      expect(found).toBeTruthy();
      return found;
    });
    expect(note.textContent).toContain('2 of 2 slideshows saved on this map. Delete one, or upgrade to save more.');
    expect(note.textContent).toContain('They’re in the photo album, under “Saved slideshows”.');
    expect(screen.getByText('See the plans').getAttribute('href')).toBe('/pricing');
    fireEvent.click(tile('p-old'));
    expect(makeButton().disabled).toBe(true);
    unmount();

    getMapPhotoShows.mockResolvedValue(saved(100, 100, 'PREMIUM'));
    open();
    await waitFor(() => expect(document.querySelector('[data-shows-full]')?.textContent).toContain('Delete one to save another.'));
    expect(screen.queryByText('See the plans')).toBeNull();
  });

  // The upgrade dialog (7 Dec 2026, the user's wish): on a page that hosts it, the full note
  // opens it with the map's numbers, and so does a refusal naming the limit
  it('full, with the upgrade dialog on the page: “Keep more slideshows” opens it with the numbers', async () => {
    getMapPhotoShows.mockResolvedValue(saved(2, 2, 'FREE'));
    const show = vi.fn();
    render(
      <MemoryRouter>
        <UpgradeDialogContext.Provider value={show}>
          <ShowMakerDialog mapId='map-1' source={{ mapId: 'map-1' }} onClose={() => {}} />
        </UpgradeDialogContext.Provider>
      </MemoryRouter>,
    );
    fireEvent.click(await screen.findByText('Keep more slideshows'));
    expect(show).toHaveBeenCalledWith({ used: 2, max: 2, mapPlan: 'FREE', limit: 'photoShows' });
    expect(screen.queryByText('See the plans')).toBeNull();
  });

  it('a refusal naming the limit opens the upgrade dialog with the server’s words', async () => {
    const show = vi.fn();
    createPhotoShow.mockRejectedValue(
      Object.assign(new Error('x'), { friendlyMessage: '2 of 2 slideshows saved.', planLimit: { limit: 'photoShows', used: 2, max: 2 } }),
    );
    render(
      <MemoryRouter>
        <UpgradeDialogContext.Provider value={show}>
          <ShowMakerDialog mapId='map-1' source={{ mapId: 'map-1' }} onClose={() => {}} />
        </UpgradeDialogContext.Provider>
      </MemoryRouter>,
    );
    fireEvent.click(tile('p-old'));
    fireEvent.click(makeButton());
    await waitFor(() => expect(show).toHaveBeenCalledWith({ limit: 'photoShows', used: 2, max: 2, message: '2 of 2 slideshows saved.' }));
    expect(screen.getByText('2 of 2 slideshows saved.')).toBeTruthy();
  });

  it('lets the server decide when the count can’t be read', async () => {
    getMapPhotoShows.mockRejectedValue(new Error('offline'));
    open();
    fireEvent.click(tile('p-old'));
    await waitFor(() => expect(getMapPhotoShows).toHaveBeenCalled());
    expect(document.querySelector('[data-shows-saved], [data-shows-full]')).toBeNull();
    expect(makeButton().disabled).toBe(false);
  });

  it('makes another, or closes', async () => {
    const { onClose } = open();
    fireEvent.click(tile('p-old'));
    fireEvent.click(makeButton());
    await screen.findByText('Make another');
    fireEvent.click(screen.getByText('Make another'));
    expect(screen.getByText('None chosen yet')).toBeTruthy();
    fireEvent.click(screen.getByText('Cancel'));
    expect(onClose).toHaveBeenCalled();
  });

  it('copies the link, and says so', async () => {
    const writeText = vi.fn().mockResolvedValue();
    Object.defineProperty(navigator, 'clipboard', { value: { writeText }, configurable: true });
    open();
    fireEvent.click(tile('p-old'));
    fireEvent.click(makeButton());
    fireEvent.click(await screen.findByLabelText('Copy the link to Portugal'));
    expect(await screen.findByText('Copied: paste it to whoever you like.')).toBeTruthy();
    expect(writeText).toHaveBeenCalledWith(`${window.location.origin}/show/SPN2-SHW8-TRP5`);
    delete navigator.clipboard;
  });
});

describe('ShareShow', () => {
  it('is a button that opens the maker over the page', async () => {
    render(
      <MemoryRouter>
        <ShareShow mapId='map-1' source={{ tripId: 't1', display: true }} defaultTitle='Lisbon' />
      </MemoryRouter>,
    );
    expect(document.querySelector('[role="dialog"]')).toBeNull();
    fireEvent.click(screen.getByText('Make a slideshow').closest('button'));
    expect(await screen.findByLabelText('Title')).toBeTruthy();
    expect(screen.getByLabelText('Title').value).toBe('Lisbon');
  });
});
