import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import BucketTickForm from '@/components/bucketList/BucketTickForm';
import BucketTickDialog from '@/components/bucketList/BucketTickDialog';
import { SplitUkProvider } from '@/hooks/useSplitUk';
import { getPhoto } from '@/api/travelApi';
import useLandmarks from '@/hooks/useLandmarks';

vi.mock('@/api/travelApi', () => ({ getPhoto: vi.fn() }));
vi.mock('@/hooks/useLandmarks', () => ({ default: vi.fn() }));
// An uploader that saves one photo when pressed, saying where it puts it and how many fit
vi.mock('@/components/photos/PhotoUploader', () => ({
  default: ({ onUploaded, countryCode, dropOnly, maxFiles, previews }) => (
    <button
      type='button'
      onClick={() => onUploaded({ id: 'new-1', thumbUrl: '/new.webp' })}
      data-drop-only={dropOnly ? 'yes' : 'no'}
      data-max-files={maxFiles}
      data-previews={previews ? 'yes' : 'no'}
    >
      {`Upload into ${countryCode || 'no country'}`}
    </button>
  ),
}));
// The photo album, chosen in: one photo
vi.mock('@/components/photos/album/AlbumPickerDialog', () => ({
  default: ({ chosen, onChange, onClose, max }) => (
    <div role='dialog' aria-label='Choose photos'>
      <span>{`Up to ${max}`}</span>
      <button type='button' onClick={() => onChange([...chosen, { id: 'p-album', thumbUrl: '/album.webp' }])}>
        Choose the album photo
      </button>
      <button type='button' onClick={onClose}>
        Done
      </button>
    </div>
  ),
}));
// The big map: a tap puts the pin on the Pyramids
vi.mock('@/components/moments/MomentSpotPicker', () => ({
  default: ({ onPick }) => (
    <button type='button' onClick={() => onPick({ latitude: 29.9792, longitude: 31.1342 })}>
      Use this spot
    </button>
  ),
}));

const KILI = { id: 'bucket-kili', title: 'Climb Kilimanjaro', countryCode: 'TZ', landmark: { id: 'lm-kili', name: 'Mount Kilimanjaro' } };
const DOLPHINS = { id: 'bucket-dolphins', title: 'Swim with dolphins', countryCode: null, landmark: null };
const TRIPS = [{ id: 'trip-safari', title: 'Safari 2016' }];
const OWN = [
  { id: 'trav-sam', name: 'Sam', ownsMap: true },
  { id: 'trav-alex', name: 'Alex', ownsMap: true },
];
const FAMILY = [...OWN, { id: 'trav-mia', name: 'Mia', ownsMap: false }];

const form = (props = {}) => {
  const handlers = { create: vi.fn().mockResolvedValue({ moment: { id: 'mo-1' } }), onSaved: vi.fn(), onCancel: vi.fn(), onMarkVisit: vi.fn().mockResolvedValue() };
  const view = render(<BucketTickForm item={KILI} photoSource={{ mapId: 'm1' }} visitStatusOf={() => 'VISITED'} {...handlers} {...props} />);
  return { ...view, ...handlers };
};
const tickOff = () => fireEvent.click(screen.getByRole('button', { name: 'Tick it off' }));

beforeEach(() => {
  vi.clearAllMocks();
  useLandmarks.mockReturnValue({ landmarks: [{ id: 'lm-kili', name: 'Mount Kilimanjaro' }] });
});
afterEach(() => {
  vi.unstubAllGlobals();
});

describe('BucketTickForm', () => {
  it('asks each thing under its own heading, starting at the item’s place', () => {
    form({ trips: TRIPS });
    expect(screen.getByLabelText('The story').value).toBe('');
    expect(screen.getByLabelText('When').value).toBe('NONE');
    expect(screen.getByLabelText('Trip').value).toBe('');
    expect(screen.getByLabelText(/^Country/).value).toBe('TZ');
    expect(screen.getByLabelText('Landmark').value).toBe('lm-kili');
    expect(screen.getByLabelText('Town or place').value).toBe('');
    expect(screen.getByLabelText('People met there')).toBeTruthy();
    expect(screen.getByRole('group', { name: 'Pin it on the map' })).toBeTruthy();
    expect(screen.getByRole('group', { name: /^Photos/ })).toBeTruthy();
    // The count on the photos' row, in words for screen readers
    expect(document.querySelector('[data-tick-photo-count]').textContent).toBe('0 / 20');
    expect(screen.getByText('0 of 20 chosen')).toBeTruthy();
    // The country's name on the small map
    expect(document.querySelector('[data-tick-map="TZ"] [data-tick-map-label]').textContent).toBe('TANZANIA');
  });

  it('sends the whole tick, then hears the answer', async () => {
    const { create, onSaved, onMarkVisit } = form({ trips: TRIPS });
    fireEvent.change(screen.getByLabelText('The story'), { target: { value: '  Sunrise at Uhuru Peak  ' } });
    fireEvent.change(screen.getByLabelText('When'), { target: { value: 'DAY' } });
    fireEvent.change(screen.getByLabelText('Day'), { target: { value: '2016-08-02' } });
    fireEvent.change(screen.getByLabelText('Trip'), { target: { value: 'trip-safari' } });
    fireEvent.change(screen.getByLabelText('Town or place'), { target: { value: 'Moshi' } });
    fireEvent.click(screen.getByLabelText('Hide from viewers'));
    tickOff();
    await waitFor(() => expect(onSaved).toHaveBeenCalledWith({ moment: { id: 'mo-1' } }));
    expect(create).toHaveBeenCalledWith({
      text: 'Sunrise at Uhuru Peak',
      happenedOn: '2016-08-02',
      datePrecision: 'DAY',
      countryCode: 'TZ',
      landmarkId: 'lm-kili',
      placeName: 'Moshi',
      spot: null,
      hidden: true,
      travellerIds: [],
      peopleMet: [],
      photoIds: [],
      tripId: 'trip-safari',
    });
    // Tanzania is visited already: nothing to mark
    expect(onMarkVisit).not.toHaveBeenCalled();
    expect(screen.queryByText(/as visited/)).toBeNull();
  });

  it('asks for a country first, and says why nothing was sent', async () => {
    const { create } = form({ item: DOLPHINS });
    expect(screen.getByLabelText(/^Country/).value).toBe('');
    expect(document.querySelector('[data-tick-map="empty"]').textContent).toBe('Choose the country, and it shows here.');
    tickOff();
    expect(await screen.findByText('Choose the country it happened in.')).toBeTruthy();
    expect(create).not.toHaveBeenCalled();
  });

  it('offers to mark a country with no status as visited, marked once the tick is saved', async () => {
    const { create, onMarkVisit, onSaved } = form({ item: DOLPHINS, visitStatusOf: (code) => (code === 'EG' ? null : 'VISITED') });
    fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: 'EG' } });
    const mark = screen.getByLabelText('Mark Egypt as visited');
    expect(mark.checked).toBe(true);
    tickOff();
    await waitFor(() => expect(onSaved).toHaveBeenCalled());
    expect(create).toHaveBeenCalledWith(expect.objectContaining({ countryCode: 'EG', landmarkId: null }));
    expect(onMarkVisit).toHaveBeenCalledWith('VISITED', 'EG');
    expect(onMarkVisit.mock.invocationCallOrder[0]).toBeGreaterThan(create.mock.invocationCallOrder[0]);
  });

  it('leaves the country as it is when the offer is unticked', async () => {
    const { onMarkVisit, onSaved } = form({ visitStatusOf: () => null });
    fireEvent.click(screen.getByLabelText('Mark Tanzania as visited'));
    tickOff();
    await waitFor(() => expect(onSaved).toHaveBeenCalled());
    expect(onMarkVisit).not.toHaveBeenCalled();
  });

  it('offers only the map’s other people as who it’s about; the map’s own never', async () => {
    const own = form({ travellers: OWN });
    expect(screen.queryByRole('group', { name: 'Who it’s about' })).toBeNull();
    own.unmount();
    const { create } = form({ travellers: FAMILY });
    const who = screen.getByRole('group', { name: 'Who it’s about' });
    expect(within(who).queryByRole('button', { name: 'Sam' })).toBeNull();
    fireEvent.click(within(who).getByRole('button', { name: 'Mia' }));
    tickOff();
    await waitFor(() => expect(create).toHaveBeenCalledWith(expect.objectContaining({ travellerIds: ['trav-mia'] })));
  });

  it('adds the people met there by the plus or Enter, and keeps a name typed but not added', async () => {
    const { create } = form();
    const name = screen.getByLabelText('People met there');
    const add = screen.getByRole('button', { name: 'Add this person' });
    expect(add.disabled).toBe(true);
    fireEvent.change(name, { target: { value: 'Joseph' } });
    fireEvent.click(add);
    fireEvent.change(name, { target: { value: 'Neema' } });
    fireEvent.keyDown(name, { key: 'Enter' });
    expect([...document.querySelectorAll('[data-person-met]')].map((el) => el.dataset.personMet)).toEqual(['Joseph', 'Neema']);
    fireEvent.click(screen.getByRole('button', { name: 'Take Joseph off' }));
    fireEvent.change(name, { target: { value: 'Baraka' } });
    tickOff();
    await waitFor(() => expect(create).toHaveBeenCalledWith(expect.objectContaining({ peopleMet: ['Neema', 'Baraka'] })));
  });

  it('chooses photos from the album, uploads new ones into the form’s country, and takes one off', async () => {
    const { create } = form({ uploader: { mapId: 'm1' } });
    fireEvent.click(screen.getByRole('button', { name: 'Choose from your albums' }));
    const album = await screen.findByRole('dialog', { name: 'Choose photos' });
    expect(within(album).getByText('Up to 20')).toBeTruthy();
    fireEvent.click(within(album).getByRole('button', { name: 'Choose the album photo' }));
    fireEvent.click(within(album).getByRole('button', { name: 'Done' }));

    // The upload opens in a dialog of its own over the form (19 Dec 2026, the user's wish, as
    // Life's One Shots' tick): only as many as still fit, each a small preview
    fireEvent.click(screen.getByRole('button', { name: 'Upload new photos' }));
    const uploads = screen.getByRole('dialog', { name: 'Upload photos' });
    expect(within(uploads).getByRole('status').textContent).toBe('1 of 20 chosen');
    const drop = within(uploads).getByRole('button', { name: 'Upload into TZ' });
    expect(drop.dataset.dropOnly).toBe('yes');
    expect(drop.dataset.maxFiles).toBe('19');
    expect(drop.dataset.previews).toBe('yes');
    fireEvent.click(drop);
    expect(within(uploads).getByRole('status').textContent).toBe('2 of 20 chosen');
    fireEvent.click(within(uploads).getByRole('button', { name: 'Done' }));
    expect(screen.queryByRole('dialog', { name: 'Upload photos' })).toBeNull();
    expect(document.querySelector('[data-tick-photo-count]').textContent).toBe('2 / 20');
    expect(screen.getByText('2 of 20 chosen')).toBeTruthy();

    fireEvent.click(screen.getByRole('button', { name: 'Take photo 1 off' }));
    tickOff();
    await waitFor(() => expect(create).toHaveBeenCalledWith(expect.objectContaining({ photoIds: ['new-1'] })));
  });

  it('pins the spot from the big map, shows it on the small one, and takes it off again', async () => {
    const { create } = form({ item: DOLPHINS, visitStatusOf: () => 'VISITED' });
    const choose = screen.getByRole('button', { name: 'Choose on map' });
    expect(choose.disabled).toBe(true);
    fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: 'EG' } });
    expect(document.querySelector('[data-tick-map="EG"] [data-tick-map-pin]')).toBeNull();
    fireEvent.click(choose);
    fireEvent.click(await screen.findByRole('button', { name: 'Use this spot' }));
    expect(document.querySelector('[data-tick-map="EG"] [data-tick-map-pin]')).toBeTruthy();
    expect(screen.getByText(/^Pinned at/)).toBeTruthy();
    const shared = screen.getByLabelText('Show the exact spot to everyone the map is shared with');
    expect(shared.checked).toBe(false);
    fireEvent.click(shared);
    tickOff();
    await waitFor(() => expect(create).toHaveBeenCalledWith(expect.objectContaining({ spot: { latitude: 29.9792, longitude: 31.1342, shared: true } })));

    fireEvent.click(screen.getByRole('button', { name: 'Take the pin off' }));
    expect(document.querySelector('[data-tick-map-pin]')).toBeNull();
  });

  it('pins the spot from where the device is, or from a chosen photo that knows', async () => {
    vi.stubGlobal('navigator', {
      ...navigator,
      geolocation: { getCurrentPosition: (ok) => ok({ coords: { latitude: -3.0758, longitude: 37.3533 } }) },
    });
    form({ uploader: { mapId: 'm1' } });
    // No photo chosen: nothing to read a place from
    expect(screen.getByRole('button', { name: 'Photo location' }).disabled).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Current location' }));
    expect(screen.getByText(/^Pinned at/)).toBeTruthy();

    fireEvent.click(screen.getByRole('button', { name: 'Upload new photos' }));
    fireEvent.click(screen.getByRole('button', { name: 'Upload into TZ' }));
    fireEvent.click(within(screen.getByRole('dialog', { name: 'Upload photos' })).getByRole('button', { name: 'Done' }));
    getPhoto.mockResolvedValue({ photo: { id: 'new-1', latitude: -3.2, longitude: 37.4 } });
    fireEvent.click(screen.getByRole('button', { name: 'Photo location' }));
    await waitFor(() => expect(getPhoto).toHaveBeenCalledWith('new-1'));
    await waitFor(() => expect(screen.getByText(/^Pinned at/).textContent).toContain('3.2'));
  });

  it('says when it couldn’t be ticked off, and Cancel closes', async () => {
    const { create, onSaved, onCancel } = form();
    create.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'No connection.' }));
    tickOff();
    expect(await screen.findByText('No connection.')).toBeTruthy();
    expect(onSaved).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }));
    expect(onCancel).toHaveBeenCalled();
  });

  it('offers the UK’s nations on a map that splits it', () => {
    render(
      <SplitUkProvider value>
        <BucketTickForm item={{ ...KILI, countryCode: 'XC', landmark: null }} create={vi.fn()} photoSource={{}} onSaved={vi.fn()} onCancel={vi.fn()} />
      </SplitUkProvider>,
    );
    expect(screen.getByLabelText(/^Country/).value).toBe('XC');
    expect(document.querySelector('[data-tick-map="XC"] [data-tick-map-label]').textContent).toBe('SCOTLAND');
  });
});

describe('BucketTickDialog', () => {
  it('is named for the thing ticked off, and only its close stamp or Cancel shuts it', () => {
    const onClose = vi.fn();
    render(<BucketTickDialog item={KILI} photoSource={{}} onTick={vi.fn()} onTicked={vi.fn()} onClose={onClose} />);
    const dialog = screen.getByRole('dialog', { name: 'Tick it off: Climb Kilimanjaro' });
    expect(dialog.querySelector('[data-tick-item]').textContent).toBe('Climb Kilimanjaro');
    fireEvent.mouseDown(dialog.parentElement);
    expect(onClose).not.toHaveBeenCalled();
    fireEvent.click(within(dialog).getByLabelText('Close'));
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('saves through the bucket list’s tick and hands on the answer', async () => {
    const onTick = vi.fn().mockResolvedValue({ moment: { id: 'mo-1' }, progress: { items: 3, done: 1 } });
    const onTicked = vi.fn();
    render(<BucketTickDialog item={KILI} photoSource={{}} onTick={onTick} onTicked={onTicked} onClose={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Tick it off' }));
    await waitFor(() => expect(onTicked).toHaveBeenCalledWith({ moment: { id: 'mo-1' }, progress: { items: 3, done: 1 } }));
    expect(onTick).toHaveBeenCalledWith('bucket-kili', expect.objectContaining({ countryCode: 'TZ' }));
  });
});
