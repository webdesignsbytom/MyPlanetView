import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import TripView from '@/components/trips/TripView';
import { clearPanelCache, recall, remember } from '@/utils/data/panelCache';
import TripMiniMap from '@/components/trips/TripMiniMap';
import TripMoments from '@/components/trips/TripMoments';
import TripPhotosSection from '@/components/trips/TripPhotosSection';
import useSplitUk from '@/hooks/useSplitUk';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import useMomentPage from '@/hooks/useMomentPage';
import usePhotoPage from '@/hooks/usePhotoPage';
import useGalleryOffers from '@/hooks/useGalleryOffers';
import usePlannedTripPlace from '@/hooks/usePlannedTripPlace';
import WorldMap from '@/components/map/WorldMap';
import useMapViewport from '@/hooks/useMapViewport';
import { SiteLookContext } from '@/components/site/siteLook';
import { tripMapBox } from '@/utils/trips/tripMapBox';
import { tripStopMarks } from '@/utils/trips/tripStopSpots';
import { preloadMapTripList } from '@/hooks/useMapTripList';
import MomentList from '@/components/moments/MomentList';
import { createTraveller, getTrip } from '@/api/travelApi';

vi.mock('@/api/travelApi', () => ({ createTraveller: vi.fn(), getTrip: vi.fn() }));
vi.mock('@/hooks/useMustVerifyEmail', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useMomentPage', () => ({ default: vi.fn() }));
vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useGalleryOffers', () => ({ default: vi.fn() }));
vi.mock('@/hooks/usePlannedTripPlace', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useMapViewport', () => ({ default: vi.fn(() => ({})) }));
vi.mock('@/hooks/useMapTripList', () => ({ preloadMapTripList: vi.fn() }));
vi.mock('@/components/map/WorldMap', () => ({ default: vi.fn(({ label }) => <svg data-world-map aria-label={label} />) }));
vi.mock('@/components/map/MapBackground', () => ({ default: () => null }));
vi.mock('@/components/moments/MomentList', () => ({
  default: vi.fn(({ onOpenPhoto, emptyText }) => (
    <div data-moment-list>
      {emptyText}
      <button type='button' onClick={() => onOpenPhoto({ id: 'ph1' }, { photos: [{ id: 'ph1' }] })}>
        Open a moment photo
      </button>
    </div>
  )),
}));
vi.mock('@/components/photos/PhotoViewer', () => ({
  default: ({ photoId, canEdit, locked, list, onChanged, onDeleted }) => (
    <div data-photo-viewer={photoId} data-can-edit={String(Boolean(canEdit))} data-locked={String(Boolean(locked))} data-list={JSON.stringify(list)}>
      {onChanged ? (
        <button type='button' onClick={() => onChanged({ id: photoId, caption: 'Edited' })}>
          Edit the photo
        </button>
      ) : null}
      {onDeleted ? (
        <button type='button' onClick={() => onDeleted(photoId)}>
          Delete the photo
        </button>
      ) : null}
    </div>
  ),
}));
vi.mock('@/components/photos/PrintDownload', () => ({ default: ({ scope }) => <div data-print-download={scope.tripId} /> }));
vi.mock('@/components/shows/ShareShow', () => ({
  default: ({ mapId, source, defaultTitle }) => <div data-share-show={mapId} data-source={JSON.stringify(source)} data-title={defaultTitle} />,
}));
vi.mock('@/components/photos/PhotoUploader', () => ({
  default: ({ tripId, defaultCountryCode, onUploaded }) => (
    <div data-uploader={tripId} data-country={defaultCountryCode}>
      <button type='button' onClick={() => onUploaded?.({ id: 'p-new' })}>
        Finish an upload
      </button>
    </div>
  ),
}));
vi.mock('@/components/map/lazyMapPanels', () => ({
  Slideshow: ({ title, adEvery }) => <div data-slideshow={title} data-ad-every={adEvery} />,
  ShareDialog: ({ resource, id, canLeave, throughMap, manages }) => (
    <div data-share-dialog={`${resource}:${id}`} data-can-leave={String(canLeave)} data-through-map={throughMap ?? ''} data-manages={String(manages)} />
  ),
}));
vi.mock('@/components/offers/TravelDesk', () => ({ default: ({ countryCodes }) => <div data-travel-desk={countryCodes.join(',')} /> }));
// TripView's own children are tested on their own; here, what it gives each
vi.mock('@/components/trips/TripHeader', () => ({
  default: ({ canEdit, locked, onChanged, onShare, onDelete, tripsHref, travelDesk, myMaps }) => (
    <header data-trip-header data-can-edit={String(canEdit)} data-locked={String(locked)}>
      {myMaps}
      <button type='button' onClick={() => onChanged({ title: 'Renamed' })}>
        Save the header
      </button>
      {tripsHref ? <span data-trips-href={tripsHref}>All trips</span> : null}
      {onShare ? (
        <button type='button' onClick={onShare}>
          Share the trip
        </button>
      ) : null}
      {onDelete ? (
        <button type='button' onClick={onDelete}>
          Delete the trip
        </button>
      ) : null}
      {travelDesk}
    </header>
  ),
}));
vi.mock('@/components/trips/TripStopList', () => ({
  default: ({ canEdit, onChanged }) => (
    <div data-stop-list={String(canEdit)}>
      <button type='button' onClick={() => onChanged({ stops: [] })}>
        Save a stop
      </button>
    </div>
  ),
}));
vi.mock('@/components/trips/TripMyMaps', () => ({ default: ({ locked }) => <div data-my-maps={String(locked)} /> }));
vi.mock('@/components/trips/TripSeen', () => ({ default: ({ shareCode }) => <div data-trip-seen-stub={shareCode ?? ''} /> }));

const TRIP = {
  id: 't1',
  mapId: 'm1',
  title: 'Italian summer',
  status: 'COMPLETED',
  role: 'OWNER',
  canDelete: true,
  stops: [
    { id: 's1', countryCode: 'IT', position: 0 },
    { id: 's2', countryCode: 'FR', position: 1 },
  ],
  travellers: [{ id: 'tr1', name: 'Charlie' }],
};
const pageOf = (photos, extra = {}) => ({
  photos,
  loading: false,
  error: null,
  nextCursor: null,
  loadMore: vi.fn(),
  movePhoto: vi.fn(() => Promise.resolve()),
  addPhotos: vi.fn(),
  replacePhoto: vi.fn(),
  removePhoto: vi.fn(),
  ...extra,
});
const PHOTOS = [
  { id: 'p1', caption: 'Rome', thumbUrl: '/1.jpg' },
  { id: 'p2', caption: 'Nice', thumbUrl: '/2.jpg' },
];

beforeEach(() => {
  vi.clearAllMocks();
  useMustVerifyEmail.mockReturnValue(false);
  useMomentPage.mockReturnValue({ moments: [] });
  usePhotoPage.mockReturnValue(pageOf(PHOTOS));
  useGalleryOffers.mockReturnValue(null);
  usePlannedTripPlace.mockReturnValue(null);
});

describe('TripMiniMap', () => {
  it('draws the trip’s countries and numbered stops, named as a route', () => {
    const { container } = render(<TripMiniMap trip={TRIP} />);
    expect(screen.getByLabelText('Route map: Italy, then France')).toBeTruthy();
    const props = WorldMap.mock.lastCall[0];
    expect(props.visitsByCode).toEqual({ IT: 'VISITED', FR: 'VISITED' });
    // Each stop placed and labelled (no landmark or place named: no landmarks fetched)
    expect(props.stopMarks).toEqual(tripStopMarks(TRIP.stops));
    expect(props.stopMarks.map((mark) => mark.label)).toEqual(['Italy', 'France']);
    // A bit taller than the world's shape (19 Dec 2026, the user's wish): 3:2 on a phone, 16:9 from sm
    expect(container.querySelector('[data-map-style="animated"]').className).toContain('aspect-[3/2] sm:aspect-[16/9]');
  });

  // 15 Dec 2026, the user's wishes: it was a still picture of the whole world, its stops tiny
  it('moves like the map page’s, opening on the trip’s countries, with zoom buttons', () => {
    const { container } = render(<TripMiniMap trip={TRIP} />);
    const props = WorldMap.mock.lastCall[0];
    expect(props.panZoom).toBeUndefined();
    expect(props.keyboardHint).toContain('0 shows the whole trip again');
    const options = useMapViewport.mock.lastCall[0];
    // The wheel still scrolls the page
    expect(options.wheelZoom).toBe(false);
    expect(options.home).toEqual(tripMapBox(TRIP.stops));
    expect(options.home.w).toBeLessThan(400);
    const zoom = container.querySelector('[data-trip-map-zoom]');
    expect(zoom.querySelector('[aria-label="Zoom in"]')).toBeTruthy();
    expect(zoom.querySelector('[aria-label="Zoom out"]')).toBeTruthy();
    expect(zoom.querySelector('[aria-label="Show the whole trip"]')).toBeTruthy();
    // Over the map's corner on every screen (19 Dec 2026, the user's wish), a fifth smaller on a phone
    expect(zoom.className).toContain('absolute bottom-2 right-2');
    expect(zoom.className).not.toContain('sm:absolute');
    expect(zoom.className).toContain('max-sm:[zoom:0.8]');
    expect(zoom.parentElement.contains(container.querySelector('[data-map-style]'))).toBe(true);
  });

  it('opens on the world with no stops', () => {
    const { container } = render(<TripMiniMap trip={{ ...TRIP, stops: [] }} />);
    expect(useMapViewport.mock.lastCall[0].home).toBeNull();
    expect(container.querySelector('[aria-label="Show the whole world"]')).toBeTruthy();
  });

  it('is the atlas card, rounded, on an atlas page, the map’s own corners rounded', () => {
    const { container, unmount } = render(
      <SiteLookContext.Provider value='atlas'>
        <TripMiniMap trip={TRIP} />
      </SiteLookContext.Provider>,
    );
    expect(container.querySelector('[data-trip-map]').className).toContain('atlas-card');
    expect(container.querySelector('[data-map-style]').className).toContain('rounded-xl');
    unmount();
    const poster = render(<TripMiniMap trip={TRIP} />);
    expect(poster.container.querySelector('[data-trip-map]').className).toContain('ticket-edge');
    expect(poster.container.querySelector('[data-trip-map]').className).toContain('rounded-lg');
  });

  it('marks a planned trip’s countries as “want to go”, and says when there are no stops', () => {
    render(<TripMiniMap trip={{ ...TRIP, status: 'PLANNED', stops: [] }} />);
    expect(screen.getByLabelText('Italian summer: no stops yet')).toBeTruthy();
    render(<TripMiniMap trip={{ ...TRIP, status: 'PLANNED' }} />);
    expect(WorldMap.mock.lastCall[0].visitsByCode).toEqual({ IT: 'WANT_TO_GO', FR: 'WANT_TO_GO' });
  });

  it('follows the viewer’s Antarctica setting unless the trip stops there', () => {
    const { container, rerender } = render(<TripMiniMap trip={TRIP} showAntarctica={false} />);
    expect(WorldMap.mock.lastCall[0].showAntarctica).toBe(false);
    expect(container.querySelector('[data-map-style]').className).toContain('aspect-[3/2]');
    rerender(<TripMiniMap trip={{ ...TRIP, stops: [{ id: 's', countryCode: 'AQ' }] }} showAntarctica={false} />);
    expect(WorldMap.mock.lastCall[0].showAntarctica).toBe(true);
  });

  it('draws the Black and white style in greys', () => {
    const { container } = render(<TripMiniMap trip={TRIP} styleId='mono' />);
    expect(container.querySelector('[data-map-style="mono"]').className).toContain('grayscale');
  });
});

describe('TripMoments', () => {
  it('lists the trip’s moments for its editors, with its photos and travellers in the form', () => {
    render(<TripMoments trip={TRIP} canEdit onTripChange={() => {}} />);
    expect(screen.getByText('Moments')).toBeTruthy();
    expect(useMomentPage).toHaveBeenCalledWith({ tripId: 't1' });
    const props = MomentList.mock.lastCall[0];
    expect(props.canEdit).toBe(true);
    expect(props.showCountry).toBe(true);
    // The moments' photos edge to edge, no frame (20 Dec 2026, the user's wish)
    expect(props.plainPhotos).toBe(true);
    expect(props.form).toMatchObject({ mapId: 'm1', tripId: 't1', defaultCountryCode: 'IT', photoSource: { tripId: 't1' } });
    expect(typeof props.form.onAddTraveller).toBe('function');
  });

  // 1 Jan 2027, the user's decision: a bucket list tick is the map owner's alone to change
  it('lets its moments change a bucket list tick only for the map’s owner', () => {
    for (const [role, owns] of [['OWNER', true], ['CO_OWNER', false], ['EDITOR', false]]) {
      const { unmount } = render(<TripMoments trip={{ ...TRIP, role }} canEdit onTripChange={() => {}} />);
      expect(MomentList.mock.lastCall[0].canEditTicks).toBe(owns);
      unmount();
    }
  });

  it('shows a share link’s moments, read only', () => {
    render(<TripMoments trip={TRIP} canEdit shareCode='ABCD' onTripChange={() => {}} />);
    expect(useMomentPage).toHaveBeenCalledWith({ shareCode: 'ABCD' });
    expect(MomentList.mock.lastCall[0].canEdit).toBe(false);
    expect(MomentList.mock.lastCall[0].form.uploader).toBeNull();
  });

  // 15 Dec 2026, the user's wish: two boxes in a moment's form, "choose from albums" and "upload images"
  it('gives a moment’s form an uploader onto the trip, saying when photos arrive, on a map that takes them', () => {
    const onPhotosUploaded = vi.fn();
    const rules = { locked: false, photosPerCountry: 30 };
    const { unmount } = render(<TripMoments trip={{ ...TRIP, uploadRules: rules }} canEdit onTripChange={() => {}} onPhotosUploaded={onPhotosUploaded} />);
    expect(MomentList.mock.lastCall[0].form.uploader).toEqual({ mapId: 'm1', tripId: 't1', uploadRules: rules, isOwner: true, onUploaded: onPhotosUploaded });
    unmount();
    render(<TripMoments trip={{ ...TRIP, uploadRules: { locked: true } }} canEdit onTripChange={() => {}} />);
    expect(MomentList.mock.lastCall[0].form.uploader).toBeNull();
    render(<TripMoments trip={TRIP} canEdit={false} onTripChange={() => {}} />);
    expect(MomentList.mock.lastCall[0].form.uploader).toBeNull();
  });

  it('lets only the map’s editors add a baby, then reads the trip again', async () => {
    createTraveller.mockResolvedValue({ traveller: { id: 'baby' } });
    getTrip.mockResolvedValue({ trip: { ...TRIP, title: 'Fresh' } });
    const onTripChange = vi.fn();
    render(<TripMoments trip={TRIP} canEdit onTripChange={onTripChange} />);
    const traveller = await MomentList.mock.lastCall[0].form.onAddTraveller({ name: 'Mia', birthCountryCode: 'IT' });
    expect(traveller).toEqual({ id: 'baby' });
    expect(createTraveller).toHaveBeenCalledWith('m1', { name: 'Mia', birthCountryCode: 'IT' });
    expect(onTripChange).toHaveBeenCalledWith({ ...TRIP, title: 'Fresh' });
    render(<TripMoments trip={{ ...TRIP, canDelete: false }} canEdit onTripChange={() => {}} />);
    expect(MomentList.mock.lastCall[0].form.onAddTraveller).toBeUndefined();
  });

  // 23 Nov 2026: day by day, once the trip has a start date
  it('lays the moments out day by day on a dated trip, the days a level above the moments', () => {
    render(<TripMoments trip={{ ...TRIP, startDate: '2025-07-02', endDate: '2025-07-16' }} canEdit onTripChange={() => {}} />);
    const props = MomentList.mock.lastCall[0];
    expect(props.headingLevel).toBe(4);
    const days = props.groupMoments([{ id: 'm', title: 'Safari', happenedOn: '2025-07-04', datePrecision: 'DAY' }]);
    expect(days.map((d) => d.title)).toEqual(['Day 3 · Friday 4 July 2025']);
    expect(props.emptyText).toContain('a safari, a hike, a meal');

    render(<TripMoments trip={TRIP} canEdit onTripChange={() => {}} />);
    expect(MomentList.mock.lastCall[0].groupMoments).toBeNull();
    expect(MomentList.mock.lastCall[0].headingLevel).toBe(3);
  });

  it('opens a moment’s photo over its moment’s photos', () => {
    render(<TripMoments trip={TRIP} canEdit={false} onTripChange={() => {}} />);
    fireEvent.click(screen.getByText('Open a moment photo'));
    expect(document.querySelector('[data-photo-viewer="ph1"]').getAttribute('data-list')).toBe('{"photos":[{"id":"ph1"}]}');
  });
});

describe('TripPhotosSection', () => {
  const section = (props = {}) => render(<TripPhotosSection trip={TRIP} canEdit {...props} />, { wrapper: MemoryRouter });

  it('lists the trip’s photos with their screen-sized copies, and opens one in the viewer', () => {
    section();
    expect(usePhotoPage).toHaveBeenCalledWith({ tripId: 't1', display: true });
    fireEvent.click(screen.getByLabelText('Open Nice'));
    const viewer = document.querySelector('[data-photo-viewer="p2"]');
    expect(viewer.getAttribute('data-can-edit')).toBe('true');
    expect(viewer.getAttribute('data-list')).toBe('{"filters":{"tripId":"t1","display":true},"adverts":null}');
  });

  // 20 Dec 2026, the user's wish: "none of the images on this page should have this yellow border
  // colour. the images should be edge to edge with no border"
  it('shows the photos edge to edge with no frame, under a title on the lighter paper', () => {
    render(
      <SiteLookContext.Provider value='atlas'>
        <TripPhotosSection trip={TRIP} canEdit />
      </SiteLookContext.Provider>,
      { wrapper: MemoryRouter },
    );
    const tiles = document.querySelectorAll('[data-plain-photo]');
    expect(tiles).toHaveLength(2);
    const strip = document.querySelector('[data-card-strip]');
    expect(strip.querySelector('.paper-aged').textContent).toContain('Photos');
  });

  it('gives editors Add photos, the uploader starting on the first stop’s country', { timeout: 20000 }, async () => {
    section();
    fireEvent.click(screen.getByText('Add photos'));
    expect(screen.getByText('Add photos to Italian summer')).toBeTruthy();
    await waitFor(() => expect(document.querySelector('[data-uploader="t1"]').getAttribute('data-country')).toBe('IT'), { timeout: 10000 });
  });

  it('reads its photos again when a moment’s form uploads some', () => {
    const reload = vi.fn();
    usePhotoPage.mockReturnValue(pageOf(PHOTOS, { reload }));
    const { rerender } = section();
    expect(reload).not.toHaveBeenCalled();
    rerender(<TripPhotosSection trip={TRIP} canEdit photosVersion={1} />);
    expect(reload).toHaveBeenCalledTimes(1);
  });

  it('says a locked map takes no photos', () => {
    section({ trip: { ...TRIP, uploadRules: { locked: true } } });
    expect(screen.queryByText('Add photos')).toBeNull();
  });

  // 22 Dec 2026, the user's wish: "these buttons can all be on the same row when they will fit"
  it('puts Add photos, the download and the slideshow on one row from md', () => {
    section();
    const row = document.querySelector('[data-trip-photo-buttons]');
    expect(row.className.split(' ')).toEqual(expect.arrayContaining(['md:grid-flow-col', 'md:justify-start']));
    expect(row.textContent).toContain('Add photos');
    expect(row.querySelector('[data-print-download="t1"]')).toBeTruthy();
    expect(row.querySelector('[data-share-show]')).toBeTruthy();
  });

  it('keeps the row for the download on a locked map, with no Add photos in it', () => {
    section({ trip: { ...TRIP, uploadRules: { locked: true } } });
    const row = document.querySelector('[data-trip-photo-buttons]');
    expect(row.textContent).not.toContain('Add photos');
    expect(row.querySelector('[data-print-download="t1"]')).toBeTruthy();
  });

  it('offers rearranging and the download to editors only', () => {
    section();
    expect(screen.getByText('Rearrange photos')).toBeTruthy();
    expect(document.querySelector('[data-print-download="t1"]')).toBeTruthy();
  });

  // A slideshow of some of its photos, with its own link (25 Nov 2026): the map's editors
  it('offers the map’s editors a slideshow of its photos to share', () => {
    section();
    const share = document.querySelector('[data-share-show]');
    expect(share.getAttribute('data-share-show')).toBe('m1');
    expect(JSON.parse(share.getAttribute('data-source'))).toEqual({ tripId: 't1', display: true });
    expect(share.getAttribute('data-title')).toBe('Italian summer');
  });

  it('not to a trip-only editor, who can’t delete it either', () => {
    section({ trip: { ...TRIP, role: 'EDITOR', canDelete: false } });
    expect(document.querySelector('[data-share-show]')).toBeNull();
  });

  it('lets an unverified editor download but not change anything', () => {
    section({ canEdit: false, locked: true });
    expect(screen.queryByText('Add photos')).toBeNull();
    expect(screen.queryByText('Rearrange photos')).toBeNull();
    expect(document.querySelector('[data-print-download]')).toBeTruthy();
    expect(document.querySelector('[data-share-show]')).toBeNull();
    fireEvent.click(screen.getByLabelText('Open Rome'));
    expect(document.querySelector('[data-photo-viewer]').getAttribute('data-locked')).toBe('true');
  });

  it('shows a share link’s photos with no editing or download', () => {
    section({ canEdit: false, shareCode: 'ABCD' });
    expect(usePhotoPage).toHaveBeenCalledWith({ shareCode: 'ABCD', display: true });
    expect(screen.queryByText('Add photos')).toBeNull();
    expect(document.querySelector('[data-print-download]')).toBeNull();
    expect(document.querySelector('[data-share-show]')).toBeNull();
    fireEvent.click(screen.getByLabelText('Open Rome'));
    expect(document.querySelector('[data-photo-viewer]').getAttribute('data-can-edit')).toBe('false');
  });

  it('plays the trip’s slideshow, with its offer every', () => {
    section({ trip: { ...TRIP, ads: { every: 12 } } });
    fireEvent.click(screen.getByLabelText('Slideshow of Italian summer'));
    const show = document.querySelector('[data-slideshow]');
    expect(show.getAttribute('data-slideshow')).toBe('Slideshow: Italian summer');
    expect(show.getAttribute('data-ad-every')).toBe('12');
    expect(useGalleryOffers.mock.lastCall[0]).toMatchObject({ every: 12, slotKey: 'trip:t1' });
  });

  it('has no slideshow without photos', () => {
    usePhotoPage.mockReturnValue(pageOf([]));
    section();
    expect(screen.getByText('No photos from this trip yet.')).toBeTruthy();
    expect(screen.queryByLabelText('Slideshow of Italian summer')).toBeNull();
  });
});

describe('TripView', () => {
  const view = (props = {}) => render(<TripView trip={TRIP} onTripChange={() => {}} currentUser={{ id: 'u1' }} {...props} />, { wrapper: MemoryRouter });

  it('lays out the trip, editable by its editors', () => {
    view({ onDelete: vi.fn() });
    expect(document.querySelector('[data-trip-header]').getAttribute('data-can-edit')).toBe('true');
    expect(document.querySelector('[data-stop-list]').getAttribute('data-stop-list')).toBe('true');
    expect(screen.getByLabelText('Route map: Italy, then France')).toBeTruthy();
    expect(document.querySelector('[data-travel-desk]').getAttribute('data-travel-desk')).toBe('IT,FR');
  });

  it('gives the UK’s nations to everything under it when the map splits the UK', () => {
    let seen = null;
    const Probe = () => {
      seen = useSplitUk();
      return null;
    };
    WorldMap.mockImplementationOnce(() => <Probe />);
    view({ trip: { ...TRIP, splitUk: true } });
    expect(seen).toBe(true);
  });

  it('locks an unverified editor, saying why where the controls would be', () => {
    useMustVerifyEmail.mockReturnValue(true);
    view();
    const header = document.querySelector('[data-trip-header]');
    expect(header.getAttribute('data-can-edit')).toBe('false');
    expect(header.getAttribute('data-locked')).toBe('true');
  });

  it('only views through a share link', () => {
    view({ shareCode: 'ABCD', currentUser: null });
    expect(document.querySelector('[data-trip-header]').getAttribute('data-can-edit')).toBe('false');
    expect(screen.queryByText('Share the trip')).toBeNull();
    // No way back to a map that isn't theirs
    expect(document.querySelector('[data-call-to-action]')).toBeNull();
  });

  // 20 Dec 2026, the user's wish: "we need a return to map cta at the bottom of a trip page"
  it('ends with the way back to its map, the ticket with a photo of a map, last on the page', () => {
    const { container } = view({ trip: { ...TRIP, canOpenMap: true, mapName: 'Charlie & Alex' } });
    const banner = container.querySelector('[data-call-to-action]');
    expect(banner.parentElement.lastElementChild).toBe(banner);
    expect(banner.querySelector('h2').textContent).toBe('Back to the map');
    expect(banner.textContent).toContain('See this trip among the rest of Charlie & Alex.');
    expect(banner.querySelector('a').getAttribute('href')).toBe('/maps/m1');
    // Every banner back to the map's ticket since 20 Dec 2026 (the user's wish)
    expect(banner.classList.contains('stub-ticket')).toBe(true);
    expect(banner.querySelector('[data-call-to-action-photo="world-map"]')).toBeTruthy();
  });

  // Job 3 (10 Dec 2026): "Make your own travel map, free" for someone signed out on a share link
  it('asks someone signed out on a share link to make their own, with the owner’s code', () => {
    view({ shareCode: 'ABCD', currentUser: null, invite: { from: 'Charlie', code: 'CHARLIE2345' } });
    const tag = document.querySelector('[data-make-your-own="trip"]');
    expect(tag.textContent).toBe('Make your own travel map, free');
    expect(tag.getAttribute('href')).toBe('/sign-up?code=CHARLIE2345&utm_source=shared&utm_medium=trip');
  });

  it('never asks a signed-in viewer, or on the trip’s own page', () => {
    view({ shareCode: 'ABCD', invite: null });
    expect(document.querySelector('[data-make-your-own]')).toBeNull();
    view();
    expect(document.querySelector('[data-make-your-own]')).toBeNull();
  });

  it('opens the share dialog for a signed-in viewer', async () => {
    view();
    fireEvent.click(screen.getByText('Share the trip'));
    await waitFor(() => expect(document.querySelector('[data-share-dialog="trips:t1"]')).toBeTruthy());
  });

  // 1 Jan 2027, the browser test run's finding 39: leaving the trip only for someone on it
  // (the reply's canLeave); someone on its map alone is pointed to the map by its name
  it('gives the share dialog whether you can leave the trip, else the map you see it through', async () => {
    const shared = async (trip) => {
      const { unmount } = view({ trip: { ...TRIP, role: 'VIEWER', mapName: 'Riley’s travels', ...trip } });
      fireEvent.click(screen.getByText('Share the trip'));
      await waitFor(() => expect(document.querySelector('[data-share-dialog="trips:t1"]')).toBeTruthy());
      const dialog = document.querySelector('[data-share-dialog]');
      const props = { canLeave: dialog.getAttribute('data-can-leave'), throughMap: dialog.getAttribute('data-through-map') };
      unmount();
      return props;
    };
    expect(await shared({ canLeave: false, canOpenMap: true })).toEqual({ canLeave: 'false', throughMap: 'Riley’s travels' });
    expect(await shared({ canLeave: true, canOpenMap: true })).toEqual({ canLeave: 'true', throughMap: 'Riley’s travels' });
    // On the trip alone: no map to point to
    expect(await shared({ canLeave: true, canOpenMap: false })).toEqual({ canLeave: 'true', throughMap: '' });
    // An older reply without it: no leaving offered
    expect(await shared({ canOpenMap: true })).toEqual({ canLeave: 'false', throughMap: 'Riley’s travels' });
  });

  // 2 Jan 2027, the user: "give editors sharing too": the map's editors manage the trip's sharing,
  // never someone on the trip alone, though their role on it can be editor too, so the reply says
  it('gives the share dialog whether you manage the trip’s sharing, as its reply says', async () => {
    const manages = async (trip) => {
      const { unmount } = view({ trip: { ...TRIP, role: 'EDITOR', ...trip } });
      fireEvent.click(screen.getByText('Share the trip'));
      await waitFor(() => expect(document.querySelector('[data-share-dialog="trips:t1"]')).toBeTruthy());
      const said = document.querySelector('[data-share-dialog]').getAttribute('data-manages');
      unmount();
      return said;
    };
    expect(await manages({ canManageSharing: true })).toBe('true');
    expect(await manages({ canManageSharing: false })).toBe('false');
    // An older reply without it: not offered
    expect(await manages({})).toBe('false');
  });

  // 1 Jan 2027, the browser test run's finding 31: changes made away from the map page didn't show
  // on it, from what it had kept of the map (utils/data/panelCache.js forgetMap)
  describe('a change here drops what the map page kept of the trip’s map', () => {
    const album = (mapId) => `photos:${JSON.stringify([mapId, null, null, null, false, 30, true])}`;
    const tripPhotos = `photos:${JSON.stringify([null, 't1', null, null, false, 30, true])}`;
    const keepAll = () => {
      remember(album('m1'), { photos: [], nextCursor: null, total: 6 });
      remember('mapTrips:m1', []);
      remember(tripPhotos, { photos: [], nextCursor: null, total: 2 });
      remember(album('m2'), { photos: [], nextCursor: null, total: 4 });
    };
    const dropped = () => {
      expect(recall(album('m1'))).toBeNull();
      expect(recall('mapTrips:m1')).toBeNull();
      expect(recall(tripPhotos)).toBeNull();
      // Another map's stay
      expect(recall(album('m2'))).toEqual({ photos: [], nextCursor: null, total: 4 });
    };

    beforeEach(() => clearPanelCache());

    it('nothing goes just from opening the trip', () => {
      keepAll();
      view();
      expect(recall(album('m1'))).not.toBeNull();
      expect(recall(tripPhotos)).not.toBeNull();
    });

    it('the trip saved from its header or its stops, the trip handed on as before', () => {
      const onTripChange = vi.fn();
      view({ onTripChange });
      keepAll();
      fireEvent.click(screen.getByText('Save the header'));
      dropped();
      expect(onTripChange).toHaveBeenCalledWith({ title: 'Renamed' });
      keepAll();
      fireEvent.click(screen.getByText('Save a stop'));
      dropped();
      expect(onTripChange).toHaveBeenCalledWith({ stops: [] });
    });

    it('a moment saved or deleted, or photos uploaded from its form', () => {
      // The Photos card reads its list again after the form's uploads
      const reload = vi.fn();
      usePhotoPage.mockReturnValue(pageOf(PHOTOS, { reload }));
      view();
      keepAll();
      act(() => MomentList.mock.lastCall[0].onChanged());
      dropped();
      keepAll();
      act(() => MomentList.mock.lastCall[0].form.uploader.onUploaded());
      dropped();
      expect(reload).toHaveBeenCalled();
    });

    it('photos added, edited or deleted in the Photos card', async () => {
      view();
      keepAll();
      fireEvent.click(screen.getByText('Add photos'));
      fireEvent.click(await screen.findByText('Finish an upload', {}, { timeout: 10000 }));
      dropped();
      fireEvent.click(screen.getByLabelText('Close'));
      keepAll();
      fireEvent.click(screen.getByLabelText('Open Nice'));
      fireEvent.click(screen.getByText('Edit the photo'));
      dropped();
      keepAll();
      fireEvent.click(screen.getByText('Delete the photo'));
      dropped();
    });
  });

  // 15 Dec 2026, the user's wish: a dialog asking, not a box under the header
  it('asks in a dialog before deleting the trip, and says why it failed', async () => {
    const onDelete = vi.fn().mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Not yours to delete.' }));
    view({ onDelete });
    fireEvent.click(screen.getByText('Delete the trip'));
    const dialog = screen.getByRole('dialog');
    expect(dialog.getAttribute('aria-modal')).toBe('true');
    expect(dialog.parentElement.parentElement).toBe(document.body);
    expect(dialog.textContent).toContain('Delete this trip?');
    expect(dialog.textContent).toContain('Delete Italian summer and its stops? Its photos stay on the map.');
    fireEvent.click(screen.getByText('Cancel'));
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(onDelete).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Delete the trip'));
    fireEvent.click(screen.getByText('Yes, delete the trip'));
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(onDelete).toHaveBeenCalledTimes(1);
    expect(await screen.findByText('Not yours to delete.')).toBeTruthy();
  });

  // 15 Dec 2026, the user's report: "im stuck on this one page"; since 21 Dec 2026 (the user's
  // wish) "All trips" opens the map's trips page, its list fetched as this page opens
  it('links the header’s “All trips” to the map’s trips page, its list fetched as the page opens', () => {
    view({ trip: { ...TRIP, canOpenMap: true, mapName: 'Charlie & Alex' } });
    expect(preloadMapTripList).toHaveBeenCalledWith('m1');
    expect(screen.getByText('All trips').getAttribute('data-trips-href')).toBe('/maps/m1/trips');
    expect(screen.queryByRole('dialog')).toBeNull();
  });

  it('has no trips list through a share link, or for someone who can’t open the map', () => {
    view({ trip: { ...TRIP, canOpenMap: true }, shareCode: 'ABCD' });
    expect(screen.queryByText('All trips')).toBeNull();
    view({ trip: { ...TRIP, canOpenMap: false } });
    expect(screen.queryByText('All trips')).toBeNull();
    expect(preloadMapTripList).not.toHaveBeenCalled();
  });

  it('shows “On your maps” for a group trip the viewer could add', () => {
    const { unmount } = view();
    expect(document.querySelector('[data-my-maps]')).toBeNull();
    unmount();
    view({ trip: { ...TRIP, canAddToMyMap: true } });
    expect(document.querySelector('[data-my-maps]').getAttribute('data-my-maps')).toBe('false');
  });
});
