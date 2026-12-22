import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import AnniversaryTag from '@/components/moments/AnniversaryTag';
import MomentCard from '@/components/moments/MomentCard';
import MomentList from '@/components/moments/MomentList';
import MomentStamp from '@/components/moments/MomentStamp';
import { deleteMoment, getMomentPage } from '@/api/travelApi';

vi.mock('@/api/travelApi', () => ({ deleteMoment: vi.fn(), getMomentPage: vi.fn() }));
vi.mock('@/components/moments/MomentForm', () => ({
  default: ({ moment, onSaved, onCancel }) => (
    <div data-moment-form={moment ? moment.id : 'new'}>
      <button type='button' onClick={() => onSaved({ ...(moment || { id: 'new-1' }), title: 'Saved' })}>
        Save the form
      </button>
      <button type='button' onClick={onCancel}>
        Cancel the form
      </button>
    </div>
  ),
}));

beforeEach(() => vi.clearAllMocks());

const MOMENT = {
  id: 'mo1',
  kind: 'ENGAGEMENT',
  title: 'Engaged',
  text: 'Under the tower.',
  happenedOn: '2019-06-14',
  datePrecision: 'DAY',
  countryCode: 'FR',
  landmark: { id: 'eiffel', name: 'Eiffel Tower' },
  placeName: 'Paris',
  travellerIds: ['t1', 't2', 't3'],
  photos: [
    { id: 'ph1', thumbUrl: '/1.jpg' },
    { id: 'ph2', thumbUrl: '/2.jpg' },
  ],
  tripId: 'trip1',
};
const TRAVELLERS = [
  { id: 't1', name: 'Charlie' },
  { id: 't2', name: 'Alex' },
  { id: 't3', name: 'Mia' },
];

const card = (props = {}) => render(<ul><MomentCard moment={MOMENT} travellers={TRAVELLERS} onEdit={vi.fn()} onDeleted={vi.fn()} {...props} /></ul>);

describe('MomentStamp', () => {
  it('is a decorative stamp, with a picture even for a kind it doesn’t know', () => {
    const { container } = render(<MomentStamp kind='NOT_A_KIND' className='h-8 w-8' />);
    const stamp = container.firstChild;
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.className).toContain('h-8 w-8');
    expect(stamp.querySelector('svg')).toBeTruthy();
  });
});

describe('MomentCard', () => {
  it('shows the title at its heading level, then kind, date and place, the story and who it’s about', () => {
    card({ headingLevel: 3 });
    const heading = screen.getByText('Engaged');
    expect(heading.tagName).toBe('H3');
    expect(screen.getByText('Engagement · 14 Jun 2019 · Eiffel Tower, Paris')).toBeTruthy();
    expect(screen.getByText('Under the tower.')).toBeTruthy();
    expect(screen.getByText('With Charlie, Alex and Mia')).toBeTruthy();
  });

  it('says “No date” for an undated moment, and adds the country in a trip’s list', () => {
    card({ moment: { ...MOMENT, happenedOn: null, datePrecision: null, landmark: null, placeName: null, travellerIds: ['t1', 't2'] }, showCountry: true });
    expect(screen.getByText('Engagement · No date · France')).toBeTruthy();
    expect(screen.getByText('With Charlie and Alex')).toBeTruthy();
  });

  // 15 Dec 2026, the user's wish: "this is mayas personal map, its already known all of these are with maya"
  it('never says it was “with” the map’s own people, only with the others', () => {
    card({ travellers: [{ id: 't1', name: 'Charlie', ownsMap: true }, { id: 't2', name: 'Alex', ownsMap: true }, { id: 't3', name: 'Mia' }] });
    expect(screen.getByText('With Mia')).toBeTruthy();
    expect(screen.queryByText(/Charlie|Alex/)).toBeNull();
  });

  // 15 Dec 2026, the user's wish: the people met there, typed by name
  it('names the people met there after the map’s other travellers', () => {
    card({
      moment: { ...MOMENT, peopleMet: ['Ketut', 'Made'] },
      travellers: [{ id: 't1', name: 'Charlie', ownsMap: true }, { id: 't2', name: 'Alex', ownsMap: true }, { id: 't3', name: 'Mia' }],
    });
    expect(screen.getByText('With Mia, Ketut and Made')).toBeTruthy();
  });

  it('names the people met alone on a solo map', () => {
    card({ moment: { ...MOMENT, travellerIds: ['t1'], peopleMet: ['Joseph, our driver'] }, travellers: [{ id: 't1', name: 'Maya', ownsMap: true }] });
    expect(screen.getByText('With Joseph, our driver')).toBeTruthy();
  });

  it('has no “With” line on a map whose people are all its own (a solo map)', () => {
    card({ moment: { ...MOMENT, travellerIds: ['t1'] }, travellers: [{ id: 't1', name: 'Maya', ownsMap: true }] });
    expect(screen.queryByText(/^With /)).toBeNull();
    expect(screen.queryByText('Maya')).toBeNull();
  });

  it('names its trip when the trips are given', () => {
    card({ trips: [{ id: 'trip1', title: 'Paris in June' }] });
    expect(screen.getByText('On Paris in June')).toBeTruthy();
  });

  it('links a pinned spot to Google Maps, with who sees it for editors', () => {
    card({ moment: { ...MOMENT, spot: { latitude: 48.8584, longitude: 2.2945, shared: false } }, canEdit: true });
    const link = screen.getByText('See the spot on Google Maps').closest('a');
    expect(link.getAttribute('href')).toBe('https://www.google.com/maps/search/?api=1&query=48.858400%2C2.294500');
    expect(link.getAttribute('target')).toBe('_blank');
    expect(link.getAttribute('referrerpolicy')).toBe('no-referrer');
    expect(link.parentElement.textContent).toContain('Only you and the map’s editors see this spot');
  });

  it('says a hidden moment is hidden', () => {
    card({ moment: { ...MOMENT, hidden: true } });
    expect(screen.getByText('Hidden from viewers')).toBeTruthy();
  });

  it('opens a photo with the moment’s photos as its list', () => {
    const onOpenPhoto = vi.fn();
    card({ onOpenPhoto });
    fireEvent.click(screen.getByLabelText('Open photo 2 of Engaged'));
    expect(onOpenPhoto).toHaveBeenCalledWith(MOMENT.photos[1], { photos: MOMENT.photos });
  });

  it('shows the photos as plain tiles when they can’t be opened', () => {
    card();
    expect(screen.getByLabelText('Photos of Engaged').querySelectorAll('img').length).toBe(2);
    expect(screen.queryByLabelText('Open photo 1 of Engaged')).toBeNull();
  });

  // 16 Dec 2026, the user's wish: in a country's ticket only the landmarks are prints
  // 21 Dec 2026, the user's wish: every photo's frame white
  it('frames its photos in white, or with `plainPhotos` shows them alone', () => {
    const framed = card({ onOpenPhoto: vi.fn() });
    const tile = screen.getByLabelText('Open photo 1 of Engaged');
    expect(tile.className).toContain('border-photo-white');
    expect(tile.className).not.toContain('poster-cream');
    expect(tile.hasAttribute('data-plain-photo')).toBe(false);
    framed.unmount();

    const { container } = card({ onOpenPhoto: vi.fn(), plainPhotos: true });
    const plain = screen.getByLabelText('Open photo 1 of Engaged');
    expect(plain.className).not.toContain('border');
    expect(plain.className).not.toContain('bg-poster-cream');
    expect(container.querySelectorAll('[data-plain-photo]')).toHaveLength(2);
  });

  it('shows plain tiles that can’t be opened without a frame too', () => {
    const { container } = card({ plainPhotos: true });
    const tiles = container.querySelectorAll('[data-plain-photo]');
    expect(tiles).toHaveLength(2);
    expect([...tiles].every((t) => !t.className.includes('border'))).toBe(true);
  });

  // 19 Dec 2026, the user's wish: the photos "edge to edge", not starting right of the stamp
  it('sets its photos across the card’s whole width, under the stamp too', () => {
    const { container } = card({ onOpenPhoto: vi.fn(), plainPhotos: true });
    const list = screen.getByLabelText('Photos of Engaged');
    const article = container.querySelector('article');
    expect(list.parentElement).toBe(article);
    expect(list.className.split(' ')).toContain('col-span-full');
    expect(list.hasAttribute('data-moment-photos')).toBe(true);
  });

  // 18 Dec 2026, the user's wish: no gap between a country ticket's photos, across or down
  it('sets plain photos side by side with no gap, framed ones a little apart', () => {
    const framed = card({ onOpenPhoto: vi.fn() });
    expect(screen.getByLabelText('Photos of Engaged').className).toContain('gap-1.5');
    framed.unmount();

    card({ onOpenPhoto: vi.fn(), plainPhotos: true });
    const list = screen.getByLabelText('Photos of Engaged');
    expect(list.className).toContain('gap-0');
    expect(list.className).not.toContain('gap-1.5');
    // A focused photo sits over its neighbours, so its ring shows
    expect(screen.getByLabelText('Open photo 1 of Engaged').className).toContain('focus-visible:z-10');
  });

  // 15 Dec 2026, the user's wish: small icons in the card's top right, and a pop-up in the middle
  // of the screen to confirm a delete
  it('gives editors Edit and Delete as round icons in its corner, Delete asking first in a pop-up', async () => {
    deleteMoment.mockResolvedValue({});
    const onEdit = vi.fn();
    const onDeleted = vi.fn();
    const { container } = card({ canEdit: true, onEdit, onDeleted });
    const corner = container.querySelector('[data-moment-actions]');
    expect(corner.className).toContain('absolute');
    expect([...corner.querySelectorAll('button')].map((b) => b.getAttribute('aria-label'))).toEqual(['Edit Engaged', 'Delete Engaged']);
    expect(corner.querySelector('[data-moment-delete]').className).toContain('btn-danger');
    expect(corner.textContent).toBe('');
    fireEvent.click(screen.getByLabelText('Edit Engaged'));
    expect(onEdit).toHaveBeenCalled();
    fireEvent.click(screen.getByLabelText('Delete Engaged'));
    const dialog = screen.getByRole('dialog', { name: 'Delete this moment?' });
    expect(dialog.textContent).toContain('Engaged will be deleted. It can’t be brought back.');
    // In the page's body, so in the middle of the screen whatever the card is in
    expect(container.contains(dialog)).toBe(false);
    fireEvent.click(screen.getByText('Cancel'));
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(deleteMoment).not.toHaveBeenCalled();
    fireEvent.click(screen.getByLabelText('Delete Engaged'));
    fireEvent.click(screen.getByText('Delete'));
    await waitFor(() => expect(onDeleted).toHaveBeenCalledWith('mo1'));
  });

  it('says why a delete failed', async () => {
    deleteMoment.mockRejectedValue(new Error('x'));
    card({ canEdit: true });
    fireEvent.click(screen.getByLabelText('Delete Engaged'));
    fireEvent.click(screen.getByText('Delete'));
    expect(await screen.findByText('The moment could not be deleted.')).toBeTruthy();
  });

  it('gives viewers neither', () => {
    card();
    expect(screen.queryByLabelText('Edit Engaged')).toBeNull();
    expect(screen.queryByLabelText('Delete Engaged')).toBeNull();
  });

  it('takes focus on its title when just saved', () => {
    card({ focusTitle: true });
    expect(document.activeElement.textContent).toBe('Engaged');
  });
});

describe('MomentList', () => {
  const listOf = (moments, extra = {}) => ({
    moments,
    loading: false,
    error: null,
    nextCursor: null,
    loadMore: vi.fn(),
    saved: vi.fn(),
    removed: vi.fn(),
    ...extra,
  });

  it('says when there are none, and shows a failure', () => {
    const { rerender } = render(<MomentList list={listOf([])} emptyText='Nothing yet.' />);
    expect(screen.getByText('Nothing yet.')).toBeTruthy();
    rerender(<MomentList list={listOf([], { error: 'No connection.' })} emptyText='Nothing yet.' />);
    expect(screen.getByText('No connection.').getAttribute('role')).toBe('alert');
    expect(screen.queryByText('Nothing yet.')).toBeNull();
  });

  it('lists the moments, with “Show more moments” while there are more', () => {
    const list = listOf([MOMENT], { nextCursor: 'c2' });
    render(<MomentList list={list} />);
    expect(screen.getByText('Engaged')).toBeTruthy();
    fireEvent.click(screen.getByText('Show more moments'));
    expect(list.loadMore).toHaveBeenCalled();
  });

  it('hands `plainPhotos` to its moments, framing them otherwise', () => {
    const { container, rerender } = render(<MomentList list={listOf([MOMENT])} onOpenPhoto={vi.fn()} />);
    expect(container.querySelector('[data-plain-photo]')).toBeNull();
    rerender(<MomentList list={listOf([MOMENT])} onOpenPhoto={vi.fn()} plainPhotos />);
    expect(container.querySelectorAll('[data-plain-photo]')).toHaveLength(2);
  });

  // 19 Dec 2026, the user's wish: its own loading stamp, never a plain spinner
  it('shows its loading stamp while loading', () => {
    const { container } = render(<MomentList list={listOf([], { loading: true })} />);
    expect(screen.getByText('Loading moments…')).toBeTruthy();
    const loader = container.querySelector('[data-list-loading="moments"]');
    expect(loader.getAttribute('role')).toBe('status');
    expect(loader.querySelector('[data-busy-ring]')).toBeTruthy();
  });

  it('gives editors “Add a moment”, which opens the form in place and saves into the list', () => {
    const list = listOf([]);
    const onChanged = vi.fn();
    render(<MomentList list={list} canEdit onChanged={onChanged} />);
    fireEvent.click(screen.getByText('Add a moment'));
    expect(screen.getByLabelText('Add a moment').getAttribute('aria-label')).toBe('Add a moment');
    expect(document.querySelector('[data-moment-form="new"]')).toBeTruthy();
    fireEvent.click(screen.getByText('Save the form'));
    expect(list.saved).toHaveBeenCalledWith({ id: 'new-1', title: 'Saved' });
    expect(onChanged).toHaveBeenCalled();
    expect(document.querySelector('[data-moment-form]')).toBeNull();
  });

  it('edits a moment in place, and takes a deleted one out', async () => {
    deleteMoment.mockResolvedValue({});
    const list = listOf([MOMENT]);
    const onChanged = vi.fn();
    render(<MomentList list={list} canEdit onChanged={onChanged} />);
    fireEvent.click(screen.getByLabelText('Edit Engaged'));
    expect(screen.getByLabelText('Edit Engaged').tagName).toBe('SECTION');
    fireEvent.click(screen.getByText('Cancel the form'));
    expect(document.querySelector('[data-moment-form]')).toBeNull();
    fireEvent.click(screen.getByLabelText('Delete Engaged'));
    fireEvent.click(screen.getByText('Delete'));
    await waitFor(() => expect(list.removed).toHaveBeenCalledWith('mo1'));
    expect(onChanged).toHaveBeenCalled();
  });

  it('draws a header first, with the empty line under it', () => {
    render(<MomentList list={listOf([])} header={<h3>Moments</h3>} canEdit emptyText='None here.' />);
    const header = screen.getByText('Moments');
    expect(header.parentElement.textContent).toContain('None here.');
    expect(screen.getByText('Add a moment')).toBeTruthy();
  });

  // 15 Dec 2026, the user's wish: on a country's ticket, a round blue button with a plus
  it('gives a ticket’s “Add a moment” as a round blue plus beside the heading', () => {
    render(<MomentList list={listOf([])} header={<h3>Moments</h3>} canEdit inPanel emptyText='None here.' />);
    const plus = screen.getByLabelText('Add a moment');
    expect(plus.tagName).toBe('BUTTON');
    expect(plus.textContent).toBe('');
    expect(plus.className).toContain('btn-paper');
    expect(plus.className).toContain('rounded-full');
    expect(plus.hasAttribute('data-add-moment')).toBe(true);
    // Level with the heading, on every screen
    expect(plus.parentElement.className).toContain('col-start-2 row-start-1');
    expect(screen.getByText('Moments').parentElement.className).toContain('col-start-1 row-start-1');
    fireEvent.click(plus);
    expect(document.querySelector('[data-moment-form="new"]')).not.toBeNull();
    // In its place, the red cross that closes the form (15 Dec 2026, the user's wish)
    expect(document.querySelector('[data-add-moment]').getAttribute('data-add-moment')).toBe('cancel');
  });

  it('keeps the words on “Add a moment” away from a map panel (a trip’s page)', () => {
    render(<MomentList list={listOf([])} header={<h3>Moments</h3>} canEdit emptyText='None here.' />);
    expect(screen.getByText('Add a moment').tagName).toBe('BUTTON');
    expect(document.querySelector('[data-add-moment]')).toBeNull();
  });

  it('folds to its header alone, keeping a half-written form', () => {
    const { rerender } = render(<MomentList list={listOf([MOMENT])} header={<h3>Moments</h3>} canEdit collapsed bodyId='body-1' />);
    const body = document.getElementById('body-1');
    expect(body.hidden).toBe(true);
    expect(body.textContent).toContain('Engaged');
    expect(body.textContent).toContain('Add a moment');
    expect(screen.getByText('Moments').closest('[hidden]')).toBeNull();
    rerender(<MomentList list={listOf([MOMENT])} header={<h3>Moments</h3>} canEdit bodyId='body-1' />);
    expect(body.hidden).toBe(false);
    fireEvent.click(screen.getByText('Add a moment'));
    expect(document.querySelector('[data-moment-form]')).not.toBeNull();
    rerender(<MomentList list={listOf([MOMENT])} header={<h3>Moments</h3>} canEdit collapsed bodyId='body-1' />);
    expect(body.hidden).toBe(true);
    expect(document.querySelector('[data-moment-form]')).not.toBeNull();
  });

  it('hides the empty line under the header while folded', () => {
    render(<MomentList list={listOf([])} header={<h3>Moments</h3>} emptyText='None here.' collapsed />);
    expect(screen.getByText('None here.').hidden).toBe(true);
  });

  it('gives viewers no “Add a moment”', () => {
    render(<MomentList list={listOf([MOMENT])} />);
    expect(screen.queryByText('Add a moment')).toBeNull();
  });
});

describe('AnniversaryTag', () => {
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ['Date'] });
    vi.setSystemTime(new Date(2026, 5, 14, 9, 0));
  });
  afterEach(() => vi.useRealTimers());

  const ANNIVERSARIES = [
    { id: 'a', kind: 'WEDDING', title: 'Our wedding', happenedOn: '2016-06-14', countryCode: 'IT' },
    { id: 'b', kind: 'NOTE', title: 'Another', happenedOn: '2020-06-14', countryCode: 'FR' },
  ];

  it('asks for today’s anniversaries and says the newest, opening its country', async () => {
    getMomentPage.mockResolvedValue({ moments: ANNIVERSARIES });
    const onOpenCountry = vi.fn();
    render(<AnniversaryTag mapId='m1' onOpenCountry={onOpenCountry} />);
    const tag = await waitFor(() => {
      const found = document.querySelector('[data-anniversary-tag]');
      if (!found) throw new Error('not yet');
      return found;
    });
    expect(getMomentPage).toHaveBeenCalledWith({ mapId: 'm1', anniversary: '2026-06-14' });
    expect(tag.getAttribute('aria-label')).toBe('On this day');
    expect(tag.textContent).toContain('10 years ago today: Our wedding');
    expect(tag.textContent).toContain('(and 1 more)');
    fireEvent.click(screen.getByText('Open Italy'));
    expect(onOpenCountry).toHaveBeenCalledWith('IT');
  });

  it('shows nothing when no moment’s day has come round', async () => {
    getMomentPage.mockResolvedValue({ moments: [] });
    const { container } = render(<AnniversaryTag mapId='m1' onOpenCountry={() => {}} />);
    await waitFor(() => expect(getMomentPage).toHaveBeenCalled());
    expect(container.innerHTML).toBe('');
  });

  it('stays closed for the rest of the day once closed', async () => {
    getMomentPage.mockResolvedValue({ moments: ANNIVERSARIES.slice(0, 1) });
    const { unmount } = render(<AnniversaryTag mapId='m1' onOpenCountry={() => {}} />);
    fireEvent.click(await screen.findByLabelText('Close: on this day'));
    expect(document.querySelector('[data-anniversary-tag]')).toBeNull();
    expect(sessionStorage.getItem('mpv:anniversaryTagClosed')).toBe('m1:2026-06-14');
    unmount();
    getMomentPage.mockClear();
    render(<AnniversaryTag mapId='m1' onOpenCountry={() => {}} />);
    expect(getMomentPage).not.toHaveBeenCalled();
  });
});
