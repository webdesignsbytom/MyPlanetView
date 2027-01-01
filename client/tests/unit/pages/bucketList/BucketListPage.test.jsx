// The bucket list's own page (src/pages/bucketList/BucketListPage.jsx; 10 Dec 2026): written and
// changed off the map, ticked off on it, and since 20 Dec 2026 here too (a row's ring).
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor, within } from '@testing-library/react';
import BucketListPage from '@/pages/bucketList/BucketListPage';
import { addBucketItem, createMoment, deleteBucketItem, getBucketList, getMap, getMapTrips, putVisit, reorderBucketList, updateBucketItem } from '@/api/travelApi';
import useDefaultMap from '@/hooks/useDefaultMap';
import { preloadBucketList } from '@/hooks/useBucketList';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import { clearPanelCache } from '@/utils/data/panelCache';
import { BUCKET_LIST_PAGE_URL, MAP_BUCKET_LIST_PAGE_URL } from '@/utils/constants/routes';
import { elsewhere, headings, onlyMain, renderPage, signedIn } from '../renderPage';

vi.mock('@/api/travelApi', () => ({
  getBucketList: vi.fn(),
  addBucketItem: vi.fn(),
  updateBucketItem: vi.fn(),
  deleteBucketItem: vi.fn(),
  reorderBucketList: vi.fn(),
  createMoment: vi.fn(),
  deleteMoment: vi.fn(),
  getMap: vi.fn(),
  getMapTrips: vi.fn(),
  putVisit: vi.fn(),
}));
vi.mock('@/hooks/useDefaultMap', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useMustVerifyEmail', () => ({ default: vi.fn(() => false) }));
vi.mock('@/hooks/useLandmarks', () => ({
  default: (code) => ({ landmarks: code === 'TZ' ? [{ id: 'lm-kili', name: 'Mount Kilimanjaro' }] : [], loading: false }),
}));

const MAP = { id: 'm1', name: 'Our travels', splitUk: false, canEdit: true };
const item = (id, title, extra = {}) => ({ id, title, notes: null, countryCode: null, landmark: null, done: false, moment: null, ...extra });
const KISS = item('b1', 'Kiss at the top of the Eiffel Tower', {
  countryCode: 'FR',
  landmark: { id: 'lm-eiffel', name: 'Eiffel Tower' },
  done: true,
  moment: { id: 'mo-1', happenedOn: '2019-04-14', datePrecision: 'DAY', countryCode: 'FR', landmark: { id: 'lm-eiffel', name: 'Eiffel Tower' }, photos: [] },
});
const DOLPHINS = item('b2', 'Swim with dolphins', { notes: 'Anywhere warm will do.' });
const LIGHTS = item('b3', 'See the Northern Lights', { countryCode: 'IS' });
const reply = (items, map = MAP) => ({ map, items, progress: { items: items.length, done: items.filter((it) => it.done).length } });
const rows = () => [...document.querySelectorAll('[data-bucket-row]')].map((li) => li.getAttribute('data-bucket-row'));
// What ticking a thing off reads of the map (GET /maps/:mapId): no photos to upload, Iceland not
// been to yet
const MAP_DETAIL = { id: 'm1', name: 'Our travels', role: 'OWNER', splitUk: false, travellers: [], visits: [], uploadRules: null, locked: false };

const open = (at = '/maps/m1/bucket-list', path = MAP_BUCKET_LIST_PAGE_URL) => renderPage(<BucketListPage />, { path, at, auth: signedIn() });

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  useMustVerifyEmail.mockReturnValue(false);
  useDefaultMap.mockReturnValue({ mapId: null, noMap: false, error: null });
  getBucketList.mockResolvedValue(reply([KISS, DOLPHINS, LIGHTS]));
  getMap.mockResolvedValue({ map: MAP_DETAIL });
  getMapTrips.mockResolvedValue({ trips: [] });
  putVisit.mockResolvedValue({ visit: { countryCode: 'IS', status: 'VISITED' } });
});

describe('BucketListPage', () => {
  it('has one main and one h1, and lists the map’s things in order with how far it is', async () => {
    open();
    await waitFor(() => expect(rows()).toEqual(['b1', 'b2', 'b3']));
    expect(onlyMain().count).toBe(1);
    expect(headings()).toEqual(['Bucket list']);
    expect(getBucketList).toHaveBeenCalledWith('m1');
    // The numbers card under the hero (16 Dec 2026, the user's design)
    expect(document.querySelector('[data-bucket-stat="items"]').textContent).toBe('3 Experiences on your list');
    expect(document.querySelector('[data-bucket-stat="done"]').textContent).toBe('1 Completed adventure');
    expect(document.querySelector('[data-bucket-stat="left"]').textContent).toBe('2 Still to explore');
    // As tickets, the design lab's Option 4 (16 Dec 2026, the user's wish)
    expect(document.querySelector('[data-bucket-stats]').getAttribute('data-card-option')).toBe('tickets');
    expect(document.querySelector('[data-bucket-stat="done"]').closest('.bucket-ticket').className).toContain('text-atlas-cream');
    const kiss = document.querySelector('[data-bucket-row="b1"]');
    expect(kiss.getAttribute('data-bucket-done')).toBe('true');
    expect(kiss.querySelector('[data-bucket-place]').textContent).toBe('Eiffel Tower, France');
    expect(kiss.querySelector('[data-bucket-day]').textContent).toBe('Done on 14 Apr 2019');
    expect(document.querySelector('[data-bucket-row="b2"]').textContent).toContain('Anywhere warm will do.');
  });

  // 17 Dec 2026, the user's wish: this page is how every page but the map looks, the cream paper
  // and navy cards in light mode, the navy and cream cards in dark (the device's setting,
  // in the stylesheets: styles/index.css's atlas-page, styles/bucketList.css), so the page draws
  // its words in the ground's colours and has no look of its own; its title has the gold swash
  it('draws its words in the ground’s colours, its title over the gold swash', async () => {
    open();
    await waitFor(() => expect(rows()).toEqual(['b1', 'b2', 'b3']));
    const main = document.querySelector('main');
    expect(main.hasAttribute('data-bucket-look')).toBe(false);
    expect(document.querySelector('[data-site-page]').hasAttribute('data-ground')).toBe(false);
    expect(document.querySelector('[data-bucket-hero]').className).toContain('text-ground-ink');
    const h1 = screen.getByRole('heading', { level: 1 });
    expect(h1.className).toContain('text-ground-title');
    expect(h1.nextElementSibling.hasAttribute('data-gold-swash')).toBe(true);
    expect(screen.getByRole('heading', { level: 2, name: 'Your bucket list' }).className).toContain('text-ground-title');
    // The numbers card's numbers gold on its navy tickets, navy on the cream ones in dark mode;
    // its buttons navy in both, with gold words in dark mode, "Add an experience" gold
    const number = document.querySelector('[data-bucket-stat="done"] strong');
    expect(number.className).toContain('text-(--atlas-gold)');
    expect(number.className).toContain('dark:text-(--atlas-deep)');
    expect(document.querySelector('[data-bucket-map-link]').className).toMatch(/from-\(--atlas-raised\).*dark:text-\(--atlas-gold\)/);
    expect(document.querySelector('[data-bucket-add]').className).toContain('from-(--atlas-gold-bright)');
    // The filters: the site's raised quiet buttons (cream pills in dark mode), the chosen one gold
    expect(document.querySelector('[data-bucket-filter="todo"]').className).toContain('bucket-filter-off');
    expect(document.querySelector('[data-bucket-filter="all"]').className).toContain('from-(--atlas-gold-bright)');
  });

  // 16 Dec 2026, the user's wish: the add form in the site's look for forms, the sign-in pages' pass
  it('adds things on the site’s boarding pass, its title a second-level heading', async () => {
    open();
    const pass = await waitFor(() => {
      const found = document.querySelector('[data-bucket-add-pass] [data-boarding-pass]');
      expect(found).toBeTruthy();
      return found;
    });
    expect(within(pass).getByRole('heading', { level: 2, name: 'Add to the list' })).toBeTruthy();
    expect(pass.textContent).toContain('My Planet View · Bucket list');
    expect(within(pass).getByRole('form', { name: 'Add to the bucket list' })).toBeTruthy();
    expect(screen.getByRole('region', { name: 'Add to the list' })).toBeTruthy();
  });

  // 14 Dec 2026, the user's wish: fetched in the background once signed in (useSignedInPreloads),
  // so the page opens with it, no spinner, and checks for changes quietly
  it('opens your own list at once from the copy fetched after signing in, then asks again quietly', async () => {
    await preloadBucketList('m1');
    useDefaultMap.mockReturnValue({ mapId: 'm1', noMap: false, error: null });
    getBucketList.mockResolvedValue(reply([KISS, DOLPHINS]));
    open('/bucket-list', BUCKET_LIST_PAGE_URL);
    expect(screen.queryByText('Opening the bucket list…')).toBeNull();
    expect(rows()).toEqual(['b1', 'b2', 'b3']);
    await waitFor(() => expect(rows()).toEqual(['b1', 'b2']));
    expect(getBucketList).toHaveBeenCalledTimes(2);
  });

  // 16 Dec 2026, the user's wish: one map site wide
  it('remembers the map whose list is open as the last map', async () => {
    localStorage.clear();
    open();
    await waitFor(() => expect(JSON.parse(localStorage.getItem('mpv:lastMap'))).toEqual({ userId: 'user-1', mapId: 'm1' }));
  });

  it('goes back to the map with the bucket list’s panel to open', async () => {
    open();
    const back = await screen.findByText('View on map');
    fireEvent.click(back);
    expect(elsewhere().getAttribute('data-elsewhere')).toBe('/maps/m1');
    expect(JSON.parse(elsewhere().textContent)).toEqual({ openPanel: 'bucket' });
  });

  // 16 Dec 2026, the user's design: the numbers card's "Add an experience" and "Manage list"
  it('takes you down to the form’s first field, or to the list’s heading', async () => {
    open();
    const add = await screen.findByText('Add an experience');
    fireEvent.click(add);
    const form = screen.getByRole('form', { name: 'Add to the bucket list' });
    expect(document.activeElement).toBe(within(form).getByLabelText(/What is it/));
    fireEvent.click(screen.getByText('Manage list'));
    expect(document.activeElement.tagName).toBe('H2');
    expect(document.activeElement.textContent).toBe('Your bucket list');
  });

  it('adds a thing with a place and a landmark, then clears the form', async () => {
    open();
    const form = await screen.findByRole('form', { name: 'Add to the bucket list' });
    addBucketItem.mockResolvedValue({ item: item('b4', 'Climb Kilimanjaro', { countryCode: 'TZ', landmark: { id: 'lm-kili', name: 'Mount Kilimanjaro' } }) });
    fireEvent.change(within(form).getByLabelText(/What is it/), { target: { value: '  Climb Kilimanjaro ' } });
    fireEvent.change(within(form).getByLabelText('Where'), { target: { value: 'TZ' } });
    fireEvent.change(within(form).getByLabelText('Landmark'), { target: { value: 'lm-kili' } });
    fireEvent.change(within(form).getByLabelText('A note'), { target: { value: 'In the dry season' } });
    fireEvent.click(within(form).getByRole('button', { name: 'Add it' }));
    await waitFor(() => expect(rows()).toEqual(['b1', 'b2', 'b3', 'b4']));
    expect(addBucketItem).toHaveBeenCalledWith('m1', { title: 'Climb Kilimanjaro', countryCode: 'TZ', landmarkId: 'lm-kili', notes: 'In the dry season' });
    expect(within(form).getByLabelText(/What is it/).value).toBe('');
    expect(screen.getByText('Climb Kilimanjaro added.')).toBeTruthy();
  });

  it('asks what a thing is before adding it', async () => {
    open();
    const form = await screen.findByRole('form', { name: 'Add to the bucket list' });
    fireEvent.click(within(form).getByRole('button', { name: 'Add it' }));
    expect(await within(form).findByText('Say what it is.')).toBeTruthy();
    expect(addBucketItem).not.toHaveBeenCalled();
  });

  it('moves a thing up and down, never past the ends', async () => {
    open();
    await waitFor(() => expect(rows()).toEqual(['b1', 'b2', 'b3']));
    expect(screen.getByRole('button', { name: `Move ${KISS.title} up` }).disabled).toBe(true);
    expect(screen.getByRole('button', { name: `Move ${LIGHTS.title} down` }).disabled).toBe(true);
    reorderBucketList.mockResolvedValue({});
    fireEvent.click(screen.getByRole('button', { name: `Move ${LIGHTS.title} up` }));
    await waitFor(() => expect(rows()).toEqual(['b1', 'b3', 'b2']));
    expect(reorderBucketList).toHaveBeenCalledWith('m1', ['b1', 'b3', 'b2']);
    expect(await screen.findByText(`${LIGHTS.title} moved up.`)).toBeTruthy();
  });

  // 2 Jan 2027, the browser test run's finding 18: after a move, focus went back to the top of
  // the page (the arrow was disabled while the move saved). It stays on the same arrow of the
  // thing moved, in its new place, or its other arrow once that one is disabled at an end
  describe('keeping focus on the thing moved', () => {
    const arrow = (id, way) => document.querySelector(`[data-bucket-row="${id}"] [data-bucket-move="${way}"]`);
    const press = (id, way) => {
      arrow(id, way).focus();
      fireEvent.click(arrow(id, way));
    };

    it('stays on the same arrow while the move saves and after, a second press meanwhile ignored', async () => {
      getBucketList.mockResolvedValue(reply([KISS, DOLPHINS, LIGHTS, item('b4', 'Climb Kilimanjaro')]));
      open();
      await waitFor(() => expect(rows()).toEqual(['b1', 'b2', 'b3', 'b4']));
      let save;
      reorderBucketList.mockReturnValue(
        new Promise((resolve) => {
          save = resolve;
        }),
      );
      press('b3', 'up');
      expect(rows()).toEqual(['b1', 'b3', 'b2', 'b4']);
      expect(document.activeElement).toBe(arrow('b3', 'up'));
      expect(arrow('b3', 'up').disabled).toBe(false);
      fireEvent.click(arrow('b3', 'up'));
      expect(reorderBucketList).toHaveBeenCalledTimes(1);
      save({});
      expect(await screen.findByText(`${LIGHTS.title} moved up.`)).toBeTruthy();
      expect(document.activeElement).toBe(arrow('b3', 'up'));
      reorderBucketList.mockResolvedValue({});
      press('b3', 'down');
      await waitFor(() => expect(rows()).toEqual(['b1', 'b2', 'b3', 'b4']));
      expect(document.activeElement).toBe(arrow('b3', 'down'));
    });

    it('goes to the other arrow once the thing reaches the top or the bottom', async () => {
      reorderBucketList.mockResolvedValue({});
      open();
      await waitFor(() => expect(rows()).toEqual(['b1', 'b2', 'b3']));
      press('b2', 'up');
      await waitFor(() => expect(rows()).toEqual(['b2', 'b1', 'b3']));
      expect(arrow('b2', 'up').disabled).toBe(true);
      expect(document.activeElement).toBe(arrow('b2', 'down'));
      press('b1', 'down');
      await waitFor(() => expect(rows()).toEqual(['b2', 'b3', 'b1']));
      expect(arrow('b1', 'down').disabled).toBe(true);
      expect(document.activeElement).toBe(arrow('b1', 'up'));
    });
  });

  it('changes a thing in place', async () => {
    open();
    fireEvent.click(await screen.findByRole('button', { name: `Edit ${DOLPHINS.title}` }));
    const form = screen.getByRole('form', { name: `Change ${DOLPHINS.title}` });
    updateBucketItem.mockResolvedValue({ item: { ...DOLPHINS, title: 'Swim with wild dolphins' } });
    fireEvent.change(within(form).getByLabelText(/What is it/), { target: { value: 'Swim with wild dolphins' } });
    fireEvent.click(within(form).getByRole('button', { name: 'Save' }));
    await waitFor(() => expect(document.querySelector('[data-bucket-row="b2"]').textContent).toContain('Swim with wild dolphins'));
    expect(updateBucketItem).toHaveBeenCalledWith('m1', 'b2', { title: 'Swim with wild dolphins', countryCode: null, landmarkId: null, notes: 'Anywhere warm will do.' });
  });

  it('deletes a thing after asking, saying a done one’s tick goes too', async () => {
    open();
    fireEvent.click(await screen.findByRole('button', { name: `Delete ${KISS.title}` }));
    // Asked in the middle of the screen (16 Dec 2026, the user's design), as the map's panel asks
    const ask = screen.getByRole('dialog', { name: 'Delete this from the list?' });
    expect(ask.textContent).toContain('and its tick with it. Its photos stay on the map.');
    deleteBucketItem.mockResolvedValue({ deleted: true });
    fireEvent.click(within(ask).getByRole('button', { name: 'Delete' }));
    await waitFor(() => expect(rows()).toEqual(['b2', 'b3']));
    expect(deleteBucketItem).toHaveBeenCalledWith('m1', 'b1');
    expect(screen.queryByRole('dialog')).toBeNull();
    await waitFor(() => expect(document.activeElement.textContent).toBe('Your bucket list'));
  });

  // 16 Dec 2026, the user's design: "All", "To do" and "Completed" over the rows
  it('shows all, what’s still to do or what’s done, moving things only while all show', async () => {
    open();
    await waitFor(() => expect(rows()).toEqual(['b1', 'b2', 'b3']));
    const filter = (id) => document.querySelector(`[data-bucket-filter="${id}"]`);
    expect([filter('all'), filter('todo'), filter('done')].map((b) => b.textContent)).toEqual(['All (3)', 'To do (2)', 'Completed (1)']);
    expect(filter('all').getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(filter('todo'));
    expect(rows()).toEqual(['b2', 'b3']);
    expect(filter('todo').getAttribute('aria-pressed')).toBe('true');
    expect(screen.queryByRole('button', { name: /^Move / })).toBeNull();
    expect(screen.getByRole('button', { name: `Edit ${DOLPHINS.title}` })).toBeTruthy();
    fireEvent.click(filter('done'));
    expect(rows()).toEqual(['b1']);
    fireEvent.click(filter('all'));
    expect(rows()).toEqual(['b1', 'b2', 'b3']);
    expect(screen.getByRole('button', { name: `Move ${DOLPHINS.title} up` })).toBeTruthy();
  });

  it('says so when a filter has nothing in it', async () => {
    getBucketList.mockResolvedValue(reply([DOLPHINS]));
    open();
    await waitFor(() => expect(rows()).toEqual(['b2']));
    fireEvent.click(document.querySelector('[data-bucket-filter="done"]'));
    expect(rows()).toEqual([]);
    expect(document.querySelector('[data-bucket-empty="done"]').textContent).toBe('Nothing ticked off yet.');
  });

  // 19 Dec 2026, the user's wish: "a bit boring when you have nothing in your bucket list. how
  // about a empty ticket"
  it('shows an empty list as a blank ticket whose button goes to the add form’s first field', async () => {
    getBucketList.mockResolvedValue(reply([]));
    open();
    const ticket = await waitFor(() => {
      const found = document.querySelector('[data-bucket-empty="all"]');
      expect(found).toBeTruthy();
      return found;
    });
    expect(ticket.className).toContain('bucket-row');
    expect(document.querySelector('[data-bucket-filter]')).toBeNull();
    // the space before the hidden words is optional: see BucketEmptyTicket.test.jsx
    fireEvent.click(within(ticket).getByRole('button', { name: /^Create ?your first adventure$/ }));
    expect(document.activeElement).toBe(screen.getByLabelText(/What is it\?/));
  });

  it('shows a viewer an empty list as a blank ticket with nothing to press', async () => {
    getBucketList.mockResolvedValue(reply([], { ...MAP, canEdit: false }));
    open();
    const ticket = await waitFor(() => {
      const found = document.querySelector('[data-bucket-empty="all"]');
      expect(found).toBeTruthy();
      return found;
    });
    expect(ticket.textContent).toContain('Nothing on the list yet');
    expect(within(ticket).queryByRole('button')).toBeNull();
  });

  it('shows a viewer the list alone, with nothing to add or change', async () => {
    getBucketList.mockResolvedValue(reply([KISS, DOLPHINS], { ...MAP, canEdit: false }));
    open();
    await waitFor(() => expect(rows()).toEqual(['b1', 'b2']));
    expect(screen.queryByRole('form', { name: 'Add to the bucket list' })).toBeNull();
    expect(screen.queryByRole('button', { name: /^(Move|Edit|Delete|Tick off) / })).toBeNull();
    // Nothing of the map is read for a tick a viewer can't make
    expect(getMap).not.toHaveBeenCalled();
  });

  it('tells an editor whose email isn’t verified why they can’t write it', async () => {
    useMustVerifyEmail.mockReturnValue(true);
    open();
    await screen.findByText(/write the bucket list/);
    expect(screen.queryByRole('form', { name: 'Add to the bucket list' })).toBeNull();
    expect(screen.queryByRole('button', { name: /^Move / })).toBeNull();
    expect(screen.queryByRole('button', { name: /^Tick off / })).toBeNull();
  });

  // 20 Dec 2026, the user's wish: "i should be able to click the circle on the left to mark it as
  // done. and a modal will open like on the map page to add any images or info"
  it('ticks a thing off from its ring with the map’s own dialog, then marks its country visited', async () => {
    open();
    await waitFor(() => expect(rows()).toEqual(['b1', 'b2', 'b3']));
    // What the dialog needs of the map is read as the list shows, so it opens at once
    await waitFor(() => expect(getMap).toHaveBeenCalledWith('m1'));
    expect(getMapTrips).toHaveBeenCalledWith('m1');
    // A done thing's tick is no button
    expect(screen.queryByRole('button', { name: `Tick off ${KISS.title}` })).toBeNull();
    fireEvent.click(await screen.findByRole('button', { name: 'Tick off See the Northern Lights' }));
    const dialog = await screen.findByRole('dialog', { name: 'Tick it off: See the Northern Lights' });
    expect(within(dialog).getByText('The story')).toBeTruthy();
    expect(within(dialog).getByRole('button', { name: 'Choose from your albums' })).toBeTruthy();
    const mark = within(dialog).getByLabelText('Mark Iceland as visited');
    expect(mark.checked).toBe(true);

    createMoment.mockResolvedValue({ moment: { id: 'mo-2', happenedOn: null, datePrecision: null, countryCode: 'IS' } });
    getBucketList.mockResolvedValue(reply([KISS, DOLPHINS, { ...LIGHTS, done: true, moment: { id: 'mo-2', countryCode: 'IS', photos: [] } }]));
    fireEvent.change(within(dialog).getByLabelText('The story'), { target: { value: 'Green skies over Þingvellir.' } });
    fireEvent.click(within(dialog).getByRole('button', { name: 'Tick it off' }));

    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull());
    expect(createMoment).toHaveBeenCalledWith('m1', expect.objectContaining({ bucketItemId: 'b3', countryCode: 'IS', text: 'Green skies over Þingvellir.' }));
    await waitFor(() => expect(putVisit).toHaveBeenCalledWith('m1', 'IS', { status: 'VISITED' }));
    expect(document.querySelector('[data-bucket-row="b3"]').getAttribute('data-bucket-done')).toBe('true');
    expect(screen.getByText('See the Northern Lights ticked off.')).toBeTruthy();
    expect(document.activeElement.textContent).toBe('Your bucket list');
    // The map read again, its visits and photo counts changed
    await waitFor(() => expect(getMap).toHaveBeenCalledTimes(2));
  });

  it('finds your own map at /bucket-list, and offers to set one up when there’s none', async () => {
    useDefaultMap.mockReturnValue({ mapId: 'm1', noMap: false, error: null });
    const first = open(BUCKET_LIST_PAGE_URL, BUCKET_LIST_PAGE_URL);
    await waitFor(() => expect(rows()).toEqual(['b1', 'b2', 'b3']));
    expect(useDefaultMap).toHaveBeenCalledWith(true);
    fireEvent.click(screen.getByText('View on map'));
    expect(elsewhere().getAttribute('data-elsewhere')).toBe('/map');
    first.unmount();

    useDefaultMap.mockReturnValue({ mapId: null, noMap: true, error: null });
    open(BUCKET_LIST_PAGE_URL, BUCKET_LIST_PAGE_URL);
    expect(await screen.findByText('You don’t have a map yet.')).toBeTruthy();
    expect(screen.getByText('Set up my map')).toBeTruthy();
  });
});
