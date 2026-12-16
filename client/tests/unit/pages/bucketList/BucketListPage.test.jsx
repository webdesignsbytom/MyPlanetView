// The bucket list's own page (src/pages/bucketList/BucketListPage.jsx; 10 Dec 2026): written and
// changed off the map, ticked off on it.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor, within } from '@testing-library/react';
import BucketListPage from '@/pages/bucketList/BucketListPage';
import { addBucketItem, deleteBucketItem, getBucketList, reorderBucketList, updateBucketItem } from '@/api/travelApi';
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

const open = (at = '/maps/m1/bucket-list', path = MAP_BUCKET_LIST_PAGE_URL) => renderPage(<BucketListPage />, { path, at, auth: signedIn() });

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  useMustVerifyEmail.mockReturnValue(false);
  useDefaultMap.mockReturnValue({ mapId: null, noMap: false, error: null });
  getBucketList.mockResolvedValue(reply([KISS, DOLPHINS, LIGHTS]));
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
    const kiss = document.querySelector('[data-bucket-row="b1"]');
    expect(kiss.getAttribute('data-bucket-done')).toBe('true');
    expect(kiss.textContent).toContain('Eiffel Tower, France');
    expect(kiss.textContent).toContain('Done: 14 Apr 2019 · Eiffel Tower, France');
    expect(document.querySelector('[data-bucket-row="b2"]').textContent).toContain('Anywhere warm will do.');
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

  it('changes a thing in place', async () => {
    open();
    fireEvent.click(await screen.findByRole('button', { name: `Change ${DOLPHINS.title}` }));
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
    const ask = screen.getByRole('group', { name: `Delete ${KISS.title}?` });
    expect(ask.textContent).toContain('Its tick goes too; its photos stay on the map.');
    deleteBucketItem.mockResolvedValue({ deleted: true });
    fireEvent.click(within(ask).getByRole('button', { name: 'Delete it' }));
    await waitFor(() => expect(rows()).toEqual(['b2', 'b3']));
    expect(deleteBucketItem).toHaveBeenCalledWith('m1', 'b1');
  });

  it('shows a viewer the list alone, with nothing to add or change', async () => {
    getBucketList.mockResolvedValue(reply([KISS, DOLPHINS], { ...MAP, canEdit: false }));
    open();
    await waitFor(() => expect(rows()).toEqual(['b1', 'b2']));
    expect(screen.queryByRole('form', { name: 'Add to the bucket list' })).toBeNull();
    expect(screen.queryByRole('button', { name: /^(Move|Change|Delete) / })).toBeNull();
  });

  it('tells an editor whose email isn’t verified why they can’t write it', async () => {
    useMustVerifyEmail.mockReturnValue(true);
    open();
    await screen.findByText(/write the bucket list/);
    expect(screen.queryByRole('form', { name: 'Add to the bucket list' })).toBeNull();
    expect(screen.queryByRole('button', { name: /^Move / })).toBeNull();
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
