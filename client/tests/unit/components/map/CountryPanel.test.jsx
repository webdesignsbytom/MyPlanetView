import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import CountryPanel from '@/components/map/CountryPanel';
import usePhotoPage from '@/hooks/usePhotoPage';
import usePhotoGroups from '@/hooks/usePhotoGroups';
import useMomentPage from '@/hooks/useMomentPage';
import useLandmarks from '@/hooks/useLandmarks';
import { getSubdivisions } from '@/api/travelApi';
import { SplitUkProvider } from '@/hooks/useSplitUk';
import { OwnCountryNamesProvider } from '@/hooks/useOwnCountryNames';
import { formatDay } from '@/utils/functions/dates';
import { UPRIGHT_PHONE_QUERY } from '@/utils/layout/phone';
import { stubMatchMedia, withProviders } from './helpers';

vi.mock('@/api/travelApi', () => ({ getSubdivisions: vi.fn() }));
vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
vi.mock('@/hooks/usePhotoGroups', () => ({ default: vi.fn(() => ({ groups: null, loading: false, error: null })) }));
vi.mock('@/hooks/useMomentPage', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useLandmarks', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useGalleryOffers', () => ({ default: () => null }));
vi.mock('@/hooks/usePlannedTripPlace', () => ({ default: () => null }));
// The ticket's big parts have tests of their own: stand-ins that say what they got
vi.mock('@/components/moments/MomentList', () => ({
  default: ({ canEdit, canEditTicks, emptyText, header, collapsed, bodyId, form, plainPhotos }) => (
    <div
      data-moment-list
      data-can-edit={String(canEdit)}
      data-can-edit-ticks={String(canEditTicks)}
      data-empty={emptyText}
      data-collapsed={String(collapsed)}
      data-body-id={bodyId}
      data-form-uploader={form?.uploader ? form.uploader.mapId : ''}
      data-plain-photos={String(Boolean(plainPhotos))}
    >
      {header}
    </div>
  ),
}));
vi.mock('@/components/photos/PhotoGrid', () => ({
  default: ({ photos, onOpen, onMove, emptyText, plain }) => (
    <div data-photo-grid data-empty={emptyText} data-movable={String(Boolean(onMove))} data-plain={String(Boolean(plain))}>
      {photos.map((p) => (
        <button key={p.id} type='button' onClick={() => onOpen(p)}>
          {`photo ${p.id}`}
        </button>
      ))}
    </div>
  ),
}));
vi.mock('@/components/photos/PrintDownload', () => ({ default: () => <span data-print-download /> }));
vi.mock('@/components/shows/ShareShow', () => ({ default: ({ mapId, source, defaultTitle }) => <span data-share-show={mapId} data-country={source.country} data-title={defaultTitle} /> }));
vi.mock('@/components/offers/TravelDesk', () => ({ default: ({ countryCodes }) => <span data-travel-desk={countryCodes.join(',')} /> }));
vi.mock('@/components/postcards/SendPostcard', () => ({
  default: ({ countryCode, placeName, photoFilters }) => <span data-send-postcard={countryCode} data-place={placeName} data-photos={photoFilters ? photoFilters.country : ''} />,
}));
vi.mock('@/components/map/CountryLandmarks', () => ({
  default: ({ countryCode }) => (
    <span data-landmarks={countryCode}>
      <h3 id={`landmarks-${countryCode}`} tabIndex={-1}>
        Landmarks
      </h3>
    </span>
  ),
}));

const list = (items = []) => ({ photos: items, moments: items, loading: false, error: null, nextCursor: null, loadMore: vi.fn(), reload: vi.fn(), movePhoto: vi.fn() });

const open = (props = {}, { splitUk = false, ownNames = false } = {}) => {
  const onSetVisit = vi.fn().mockResolvedValue({});
  const onClose = vi.fn();
  const result = render(
    withProviders(
      <SplitUkProvider value={splitUk}>
        <OwnCountryNamesProvider value={ownNames}>
          <CountryPanel code='FR' visit={null} canEdit={false} onSetVisit={onSetVisit} photoSource={{ mapId: 'map-1' }} onOpenPhoto={vi.fn()} onClose={onClose} {...props} />
        </OwnCountryNamesProvider>
      </SplitUkProvider>,
    ),
  );
  const ticket = result.container.querySelector('[data-map-panel]');
  return { ...result, ticket, onSetVisit, onClose, stub: () => ticket?.querySelector('aside') };
};

let photos;
let moments;
beforeEach(() => {
  vi.clearAllMocks();
  photos = list();
  moments = list();
  usePhotoPage.mockImplementation(() => photos);
  useMomentPage.mockImplementation(() => moments);
  useLandmarks.mockReturnValue({ landmarks: [], loading: false, error: null });
  // Never answering, unless a test says otherwise, so no count lands after a test
  getSubdivisions.mockReturnValue(new Promise(() => {}));
  // Wide screens by default: the status controls sit in the stub
  stubMatchMedia((query) => query.startsWith('(min-width: 768px)'));
});

describe('CountryPanel', () => {
  it('shows nothing for a place it doesn’t know', () => {
    const { ticket } = open({ code: 'ZZ' });
    expect(ticket).toBeNull();
  });

  // 13 Dec 2026, the user's wish: names in their own language and script, the viewer's setting
  it('titles the ticket with the place’s own name when the viewer chose that, the rest in English', () => {
    const { ticket } = open({ code: 'DE', canEdit: true }, { ownNames: true });
    const heading = ticket.querySelector('h2');
    expect(heading.textContent).toBe('Deutschland');
    expect(heading.getAttribute('lang')).toBe('de');
    // Closed by its English name, its controls in English
    expect(ticket.querySelector('button[aria-label="Close Germany"]')).toBeTruthy();
    expect(ticket.textContent).toContain('Been there?');
  });

  it('keeps the English title otherwise, and for a place with no own name', () => {
    const germany = open({ code: 'DE' }).ticket.querySelector('h2');
    expect(germany.textContent).toBe('Germany');
    expect(germany.hasAttribute('lang')).toBe(false);
    expect(open({ code: 'AQ' }, { ownNames: true }).ticket.querySelector('h2').textContent).toBe('Antarctica');
  });

  it('is the country’s ticket: its name, continent, poster and guide', () => {
    const { ticket } = open();
    expect(ticket.querySelector('h2').textContent).toBe('France');
    expect(ticket.textContent).toContain('Europe');
    expect(ticket.querySelector('aside a').getAttribute('href')).toBe('/travel/europe/france');
  });

  it('tells a viewer how the map stands with it, and when they first went', () => {
    const { ticket } = open({ visit: { status: 'VISITED', firstVisitedOn: '2018-07-14' } });
    expect(ticket.textContent).toContain(`Visited, first on ${formatDay('2018-07-14')}`);
    expect(ticket.querySelector('select')).toBeNull();
    // Nor can they write a note
    expect(ticket.querySelector('textarea')).toBeNull();
  });

  it('puts an editor’s "Been there?" in the stub on wide screens, and saves a status', async () => {
    const { stub, onSetVisit } = open({ canEdit: true });
    const select = stub().querySelector('select');
    expect(select).not.toBeNull();
    fireEvent.change(select, { target: { value: 'LIVED' } });
    // Newly lived in: never dated by itself (14 Dec 2026, the user's wish; it was today)
    await waitFor(() => expect(onSetVisit).toHaveBeenCalledWith('FR', 'LIVED', undefined));
    fireEvent.change(select, { target: { value: '' } });
    await waitFor(() => expect(onSetVisit).toHaveBeenLastCalledWith('FR', null, undefined));
  });

  // 2 Jan 2027, the browser test run's finding 9: opening "Been there?" scrolled the ticket, cutting
  // its title off at the top (jsdom lays nothing out, so the ticket gets a scroll of its own here)
  it.each([
    ['in the stub on wide screens', true],
    ['at the head of the content on phones', false],
  ])('keeps the ticket where it is while "Been there?" opens, %s', async (_where, wide) => {
    if (!wide) stubMatchMedia(() => false);
    const { ticket, onSetVisit } = open({ canEdit: true });
    const select = ticket.querySelector('[data-status-controls] select');
    let top = 0;
    Object.defineProperty(ticket, 'scrollTop', { configurable: true, get: () => top, set: (value) => { top = value; } });
    fireEvent.pointerDown(select);
    top = 30;
    fireEvent.scroll(ticket);
    expect(ticket.scrollTop).toBe(0);
    // A choice made, the ticket scrolls as ever
    fireEvent.change(select, { target: { value: 'VISITED' } });
    await waitFor(() => expect(onSetVisit).toHaveBeenCalledWith('FR', 'VISITED', undefined));
    top = 30;
    fireEvent.scroll(ticket);
    expect(ticket.scrollTop).toBe(30);
  });

  // 14 Dec 2026, the user's wish: "Dont auto add date when visted after saying you have been to
  // a country. Or lived in". Sending none keeps a date the place has (the server's PUT)
  it('sends no date with a status: a date the country has stays, and none is added', async () => {
    const dated = open({ canEdit: true, visit: { status: 'WANT_TO_GO', firstVisitedOn: '2010-04-01' } });
    fireEvent.change(dated.stub().querySelector('select'), { target: { value: 'VISITED' } });
    await waitFor(() => expect(dated.onSetVisit).toHaveBeenCalledWith('FR', 'VISITED', undefined));
    dated.unmount();
    const fresh = open({ canEdit: true });
    fireEvent.change(fresh.stub().querySelector('select'), { target: { value: 'VISITED' } });
    await waitFor(() => expect(fresh.onSetVisit).toHaveBeenCalledWith('FR', 'VISITED', undefined));
    expect(fresh.stub().querySelector('input[type="date"]')).toBeNull();
    fresh.unmount();
    const wish = open({ canEdit: true });
    fireEvent.change(wish.stub().querySelector('select'), { target: { value: 'WANT_TO_GO' } });
    await waitFor(() => expect(wish.onSetVisit).toHaveBeenCalledWith('FR', 'WANT_TO_GO', undefined));
  });

  // In the stub (23 Nov 2026), and on phones as well (27 Nov 2026, the user's wish: it was taller there)
  it('makes the dropdown and the date a step slimmer, in the stub and on phones alike', () => {
    const wide = open({ canEdit: true, visit: { status: 'VISITED' } });
    expect(wide.stub().querySelector('[data-status-controls]').className).toContain('[&_.app-select]:py-1 [&_input]:py-1');
    wide.unmount();
    stubMatchMedia(() => false);
    const { ticket, stub } = open({ canEdit: true, visit: { status: 'VISITED' } });
    expect(stub().querySelector('[data-status-controls]')).toBeNull();
    expect(ticket.querySelector('[data-status-controls]').className).toContain('[&_.app-select]:py-1 [&_input]:py-1');
  });

  // 18 Dec 2026, the user's wish: half the gap between "Been there?" and "First went" and their
  // boxes, these two only, not every field on the site
  it('sets "Been there?" and "First went" half the usual gap above their boxes', () => {
    const { stub } = open({ canEdit: true, visit: { status: 'VISITED' } });
    const fieldOf = (label) => [...stub().querySelectorAll('label')].find((l) => l.textContent === label).parentElement;
    for (const label of ['Been there?', 'First went']) {
      expect(fieldOf(label).className).toContain('gap-y-1');
      expect(fieldOf(label).className).not.toContain('gap-y-2');
    }
  });

  // 19 Dec 2026, the user's wish: on a phone "these two inputs ... can share a row"
  it('sets "Been there?" and "First went" side by side outside the stub, the dropdown alone the whole width', () => {
    const columns = (ticket) => ticket.querySelector('[data-status-controls]').className.split(' ');
    const wide = open({ canEdit: true, visit: { status: 'VISITED' } });
    expect(columns(wide.ticket)).not.toContain('grid-cols-2');
    wide.unmount();

    stubMatchMedia(() => false);
    const dated = open({ canEdit: true, visit: { status: 'VISITED' } });
    expect(columns(dated.ticket)).toContain('grid-cols-2');
    expect(dated.ticket.querySelector('[data-status-controls] input[type="date"]')).not.toBeNull();
    dated.unmount();
    const { ticket } = open({ canEdit: true, visit: { status: 'WANT_TO_GO' } });
    expect(columns(ticket)).not.toContain('grid-cols-2');
  });

  it('puts the controls at the head of the content on phones', () => {
    stubMatchMedia(() => false);
    const { stub, ticket } = open({ canEdit: true });
    expect(stub().querySelector('select')).toBeNull();
    expect(ticket.querySelector('select')).not.toBeNull();
  });

  it('asks when they first went once visited, and keeps the date with a new status', async () => {
    const { ticket, onSetVisit } = open({ canEdit: true, visit: { status: 'VISITED', firstVisitedOn: '2018-07-14' } });
    const date = ticket.querySelector('input[type="date"]');
    expect(date.value).toBe('2018-07-14');
    fireEvent.change(ticket.querySelector('aside select'), { target: { value: 'LIVED' } });
    await waitFor(() => expect(onSetVisit).toHaveBeenCalledWith('FR', 'LIVED', undefined));
    // No "Clear date" link (15 Dec 2026, the user's wish): emptied and left, the date goes
    expect(screen.queryByText('Clear date')).toBeNull();
    fireEvent.change(date, { target: { value: '' } });
    fireEvent.blur(date);
    expect(onSetVisit).toHaveBeenLastCalledWith('FR', 'VISITED', { firstVisitedOn: null });
  });

  // The map page celebrates a first visit (24 Nov 2026): it hears of each new status saved here
  it('tells the map page of a status saved from the ticket, with what it was before', async () => {
    const onVisitMarked = vi.fn();
    const { ticket, onSetVisit } = open({ canEdit: true, visit: { status: 'WANT_TO_GO', firstVisitedOn: null }, onVisitMarked });
    fireEvent.change(ticket.querySelector('aside select'), { target: { value: 'VISITED' } });
    // Undated (14 Dec 2026, the user's wish), so the stamp has no date either
    await waitFor(() => expect(onVisitMarked).toHaveBeenCalledWith('FR', 'WANT_TO_GO', 'VISITED', null));
    expect(onSetVisit).toHaveBeenCalledTimes(1);
  });

  it('tells it nothing when only the date changes, or the save fails', async () => {
    const onVisitMarked = vi.fn();
    const { ticket, onSetVisit } = open({ canEdit: true, visit: { status: 'VISITED', firstVisitedOn: '2018-07-14' }, onVisitMarked });
    const date = ticket.querySelector('input[type="date"]');
    fireEvent.change(date, { target: { value: '' } });
    fireEvent.blur(date);
    await waitFor(() => expect(onSetVisit).toHaveBeenCalledTimes(1));
    onSetVisit.mockRejectedValue(new Error('offline'));
    fireEvent.change(ticket.querySelector('aside select'), { target: { value: 'LIVED' } });
    await waitFor(() => expect(ticket.querySelector('[role="alert"]')).not.toBeNull());
    expect(onVisitMarked).not.toHaveBeenCalled();
  });

  it('says why a status didn’t save', async () => {
    const { ticket, onSetVisit } = open({ canEdit: true });
    onSetVisit.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Offline.' }));
    fireEvent.change(ticket.querySelector('aside select'), { target: { value: 'VISITED' } });
    await waitFor(() => expect(ticket.querySelector('[role="alert"]').textContent).toBe('Offline.'));
  });

  // 15 Dec 2026, the user's wish: the note's box was always open; a round pen opens it
  it('gives an editor a pen for the note once the country has a status, which opens its box', () => {
    const { ticket } = open({ canEdit: true });
    expect(ticket.querySelector('[data-notes-toggle]')).toBeNull();
    expect(ticket.querySelector('textarea')).toBeNull();
    const marked = open({ canEdit: true, visit: { status: 'WANT_TO_GO', notes: 'Go in May' } });
    // Closed to start with: the note written reads as text
    expect(marked.ticket.querySelector('textarea')).toBeNull();
    expect(marked.ticket.textContent).toContain('Go in May');
    const pen = marked.ticket.querySelector('[data-notes-toggle]');
    expect(pen.getAttribute('aria-label')).toBe('Notes');
    expect(pen.getAttribute('aria-expanded')).toBe('false');
    fireEvent.click(pen);
    expect(pen.getAttribute('aria-expanded')).toBe('true');
    const box = marked.ticket.querySelector('textarea');
    expect(box.value).toBe('Go in May');
    expect(document.activeElement).toBe(box);
    expect(document.getElementById(pen.getAttribute('aria-controls'))).toBe(marked.ticket.querySelector('[data-notes-form]'));
    fireEvent.click(pen);
    expect(marked.ticket.querySelector('textarea')).toBeNull();
  });

  it('saves a note with the visit’s status', async () => {
    const { ticket, onSetVisit } = open({ canEdit: true, visit: { status: 'WANT_TO_GO' } });
    fireEvent.click(ticket.querySelector('[data-notes-toggle]'));
    fireEvent.change(ticket.querySelector('textarea'), { target: { value: 'Cherry blossom' } });
    fireEvent.click(screen.getByText('Save note'));
    await waitFor(() => expect(onSetVisit).toHaveBeenCalledWith('FR', 'WANT_TO_GO', { notes: 'Cherry blossom' }));
  });

  // 19 Dec 2026, the user's wish: "close the input once saved"
  it('closes the note’s box once saved, the focus back on its pen, with a “Note saved” stamp', async () => {
    const { ticket, onSetVisit } = open({ canEdit: true, visit: { status: 'WANT_TO_GO' } });
    onSetVisit.mockResolvedValue({});
    const pen = ticket.querySelector('[data-notes-toggle]');
    fireEvent.click(pen);
    fireEvent.change(ticket.querySelector('textarea'), { target: { value: 'Cherry blossom' } });
    fireEvent.click(screen.getByText('Save note'));
    await waitFor(() => expect(ticket.querySelector('textarea')).toBeNull());
    expect(pen.getAttribute('aria-expanded')).toBe('false');
    expect(screen.getByText('Note saved')).toBeTruthy();
    await waitFor(() => expect(document.activeElement).toBe(pen));
  });

  it('shows moments only once the country is visited, or has some already', () => {
    expect(open().ticket.querySelector('[data-moment-list]')).toBeNull();
    const visited = open({ visit: { status: 'VISITED' }, canEdit: true, mapId: 'map-1' });
    const momentList = visited.ticket.querySelector('[data-moment-list]');
    expect(momentList.getAttribute('data-empty')).toBe('No moments in France yet.');
    expect(momentList.getAttribute('data-can-edit')).toBe('true');
    moments = list([{ id: 'm1' }]);
    expect(open().ticket.querySelector('[data-moment-list]')).not.toBeNull();
  });

  // 1 Jan 2027, the user's decision: a bucket list tick is the map owner's alone to change
  it('lets its moments change a bucket list tick only for the map’s owner', () => {
    const ticks = (props) => open({ visit: { status: 'VISITED' }, canEdit: true, mapId: 'map-1', ...props }).ticket.querySelector('[data-moment-list]').getAttribute('data-can-edit-ticks');
    expect(ticks({})).toBe('false');
    expect(ticks({ canEditTicks: true })).toBe('true');
  });

  // 15 Dec 2026, the user's wishes: twice the room above the moments, then "the gap between these
  // 3 things isnt even" (the trip planned there, the moments, the album)
  it('puts twice the gap above the first of its lists, and the ticket’s gap between them', () => {
    const room = (ticket) =>
      ['[data-planned-trips]', '[data-ticket-list="moments"]', '[data-ticket-list="album"]'].map((sel) => {
        const part = ticket.querySelector(sel);
        return part ? part.className.split(' ').filter((c) => c === 'pt-4' || c === 'pb-1').join(' ') || '-' : null;
      });
    const trip = { id: 't1', title: 'Trip to France', status: 'PLANNED', startDate: null, endDate: null, canOpen: true };
    // The planned trip first (with as much room under its last line as the folding headings have)
    expect(room(open({ visit: { status: 'VISITED' }, plannedTrips: [trip] }).ticket)).toEqual(['pt-4 pb-1', '-', '-']);
    // No trip: the moments first
    expect(room(open({ visit: { status: 'VISITED' } }).ticket)).toEqual([null, 'pt-4', '-']);
    // No moments either: the album
    expect(room(open().ticket)).toEqual([null, null, 'pt-4']);
  });

  it('folds the moments away with the arrow on their heading, the same on every ticket for the visit', () => {
    sessionStorage.clear();
    const first = open({ visit: { status: 'VISITED' } });
    const toggle = first.ticket.querySelector('[data-moments-toggle]');
    const momentList = first.ticket.querySelector('[data-moment-list]');
    // The heading is the button, and still names the section
    expect(toggle.closest('h3').id).toBe('moments-FR');
    expect(toggle.textContent).toBe('Moments');
    expect(toggle.getAttribute('aria-expanded')).toBe('true');
    expect(toggle.getAttribute('aria-controls')).toBe('moments-body-FR');
    expect(momentList.getAttribute('data-body-id')).toBe('moments-body-FR');
    expect(momentList.getAttribute('data-collapsed')).toBe('false');
    // Up to close, down to open (27 Nov 2026, the user's wish)
    expect(toggle.querySelector('svg').getAttribute('class')).toContain('rotate-180');

    fireEvent.click(toggle);
    expect(toggle.getAttribute('aria-expanded')).toBe('false');
    expect(momentList.getAttribute('data-collapsed')).toBe('true');
    expect(toggle.querySelector('svg').getAttribute('class')).not.toContain('rotate-');
    expect(sessionStorage.getItem('mpv:momentsClosed')).toBe('1');
    first.unmount();

    // Another ticket opens folded, and opening it again is remembered too
    const second = open({ code: 'IT', visit: { status: 'VISITED' } });
    const again = second.ticket.querySelector('[data-moments-toggle]');
    expect(again.getAttribute('aria-expanded')).toBe('false');
    fireEvent.click(again);
    expect(second.ticket.querySelector('[data-moment-list]').getAttribute('data-collapsed')).toBe('false');
    expect(sessionStorage.getItem('mpv:momentsClosed')).toBeNull();
  });

  it('lists the country’s photos, opening one with its gallery', () => {
    photos = list([{ id: 'p1' }]);
    const onOpenPhoto = vi.fn();
    const { ticket } = open({ onOpenPhoto });
    expect(usePhotoPage.mock.calls[0][0]).toMatchObject({ mapId: 'map-1', country: 'FR', enabled: true });
    // What the map page loaded shows for the whole visit, never only 20 minutes (19 Dec 2026, the
    // user's wish: the ticket's photos and moments loaded again behind a loader)
    expect(usePhotoPage.mock.calls[0][0].showFor).toBe(Infinity);
    expect(useMomentPage.mock.calls[0][0].showFor).toBe(Infinity);
    expect(usePhotoGroups.mock.calls[0][0].showFor).toBe(Infinity);
    expect(ticket.querySelector('[data-photo-grid]').getAttribute('data-empty')).toBe('No photos from France yet.');
    expect(ticket.querySelector('[data-photo-grid]').getAttribute('data-movable')).toBe('false');
    fireEvent.click(screen.getByText('photo p1'));
    // The gallery's advert slots go with it (none here)
    expect(onOpenPhoto).toHaveBeenCalledWith({ id: 'p1' }, { filters: expect.objectContaining({ country: 'FR' }), adverts: null });
  });

  // 16 Dec 2026, the user's wish: only the landmarks are prints in a white frame
  it('shows the album’s and the moments’ photos with no frame', () => {
    photos = list([{ id: 'p1' }]);
    const { ticket } = open({ visit: { status: 'VISITED' } });
    expect(ticket.querySelector('[data-photo-grid]').getAttribute('data-plain')).toBe('true');
    expect(ticket.querySelector('[data-moment-list]').getAttribute('data-plain-photos')).toBe('true');
  });

  it('plays, adds photos and plans a trip, for an editor', () => {
    photos = list([{ id: 'p1' }]);
    const onPlay = vi.fn();
    const onAddPhotos = vi.fn();
    const onPlanTrip = vi.fn();
    const { ticket } = open({ canEdit: true, onPlay, onAddPhotos, onPlanTrip });
    fireEvent.click(screen.getByText('Play slideshow'));
    fireEvent.click(screen.getByLabelText('Add photos'));
    fireEvent.click(screen.getByText('Plan a trip'));
    expect(onPlay).toHaveBeenCalledWith('FR');
    expect(onAddPhotos).toHaveBeenCalledWith('FR');
    expect(onPlanTrip).toHaveBeenCalledWith('FR');
    expect(ticket.querySelector('[data-print-download]')).not.toBeNull();
    expect(ticket.querySelector('[data-travel-desk]').getAttribute('data-travel-desk')).toBe('FR');
  });

  // 15 Dec 2026, the user's wish: the row at the top, above the note, with the pen in it and
  // "Add photos" a round icon
  it('puts the slideshow, adding photos, planning a trip and the note’s pen in a row at the top, the download and desk below', () => {
    photos = list([{ id: 'p1' }]);
    const { ticket } = open({ canEdit: true, visit: { status: 'VISITED', notes: 'Go in May' }, onPlay: vi.fn(), onAddPhotos: vi.fn(), onPlanTrip: vi.fn() });
    const actions = ticket.querySelector('[data-ticket-buttons]');
    expect([...actions.querySelectorAll('button')].map((b) => b.getAttribute('aria-label') || b.textContent)).toEqual(['Play slideshow', 'Add photos', 'Plan a trip', 'Notes']);
    // The round ones are icons alone, named for screen readers
    expect(actions.querySelector('[data-add-photos]').textContent).toBe('');
    expect(actions.querySelector('[data-notes-toggle]').textContent).toBe('');
    const grid = ticket.querySelector('[data-photo-grid]');
    const before = (a, b) => Boolean(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
    expect(before(actions, grid)).toBe(true);
    expect(before(actions, screen.getByText('Go in May'))).toBe(true);
    expect(before(actions, ticket.querySelector('[data-moment-list]'))).toBe(true);
    expect(actions.querySelector('[data-print-download], [data-travel-desk], [data-share-show]')).toBeNull();
    expect(before(grid, ticket.querySelector('[data-print-download]'))).toBe(true);
    // A slideshow of some of the country's photos, with its own link (25 Nov 2026), beside the download
    const share = ticket.querySelector('[data-share-show]');
    expect(before(grid, share)).toBe(true);
    expect(share.getAttribute('data-country')).toBe('FR');
    expect(share.getAttribute('data-title')).toBe('France');
    expect(before(grid, ticket.querySelector('[data-travel-desk]'))).toBe(true);
    // A postcard from here (26 Nov 2026), with the place's photos to choose from
    const postcard = ticket.querySelector('[data-send-postcard]');
    expect(before(grid, postcard)).toBe(true);
    expect(postcard.getAttribute('data-send-postcard')).toBe('FR');
    expect(postcard.getAttribute('data-place')).toBe('France');
    expect(postcard.getAttribute('data-photos')).toBe('FR');
  });

  // 25 Dec 2026, the user's wish: "a plan icon or button" on the ticket of a place a trip is planned to
  it('puts a round suitcase to the trip planned there in the row, the soonest of several, for a viewer too', () => {
    const soon = { id: 't1', title: 'Trip to France', status: 'PLANNED', startDate: '2027-05-01', endDate: null, canOpen: true };
    const later = { id: 't2', title: 'France again', status: 'PLANNED', startDate: '2027-09-01', endDate: null, canOpen: true };
    let view = open({ canEdit: true, onAddPhotos: vi.fn(), onPlanTrip: vi.fn(), plannedTrips: [soon] });
    const row = view.ticket.querySelector('[data-ticket-buttons]');
    let suitcase = row.querySelector('a[data-planned-trip-button]');
    expect(suitcase.getAttribute('aria-label')).toBe('Planned trip: Trip to France');
    expect(suitcase.getAttribute('href')).toBe('/trips/t1');
    expect(suitcase.textContent).toBe('');
    // Beside "Plan a trip"
    expect([...row.querySelectorAll('button, a')].map((b) => b.getAttribute('aria-label') || b.textContent)).toEqual([
      'Add photos',
      'Plan a trip',
      'Planned trip: Trip to France',
    ]);
    view.unmount();

    view = open({ plannedTrips: [soon, later] });
    suitcase = view.ticket.querySelector('[data-ticket-buttons] [data-planned-trip-button]');
    expect(suitcase.getAttribute('aria-label')).toBe('Next planned trip: Trip to France');
    expect(suitcase.getAttribute('href')).toBe('/trips/t1');
    view.unmount();
  });

  it('has no suitcase with no trip planned there, or only a group trip the viewer can’t open', () => {
    const theirs = { id: 'g1', title: 'Their trip', status: 'PLANNED', startDate: null, endDate: null, canOpen: false };
    for (const plannedTrips of [[], [theirs]]) {
      const { ticket, unmount } = open({ canEdit: true, onPlanTrip: vi.fn(), plannedTrips });
      expect(ticket.querySelector('[data-planned-trip-button]')).toBeNull();
      unmount();
    }
  });

  // 19 Dec 2026, the user's wish: the row under the photos a size smaller (15px), its buttons alone
  it('sets the download, slideshow, postcard and desk row’s lettering a size smaller', () => {
    photos = list([{ id: 'p1' }]);
    const { ticket } = open({ canEdit: true, visit: { status: 'VISITED' } });
    const row = ticket.querySelector('[data-ticket-more-buttons]');
    expect(row.className.split(' ')).toContain('[&>span>button]:[--btn-size:0.9375rem]');
    // 25 Dec 2026, the user's wish: its two-line labels' lines a little closer (18px), a pixel
    // more padding so a one-line button keeps its height
    expect(row.className.split(' ')).toEqual(expect.arrayContaining(['[&>span>button]:[--btn-leading:1.125rem]', '[&>span>button]:[--btn-pad-y:0.4375rem]']));
    for (const part of ['[data-print-download]', '[data-share-show]', '[data-send-postcard]', '[data-travel-desk]']) {
      expect(row.contains(ticket.querySelector(part))).toBe(true);
    }
    // Gone when none is there (a viewer, and no partner offers for the place: 29 Dec 2026)
    expect(row.className.split(' ')).toContain('empty:hidden');
  });

  // 27 Nov 2026, the user's wish: a place not been to loaded its photos behind a spinner, for nothing
  it('fetches no photos or moments where the map says there are none', () => {
    open({ canEdit: true, lists: { photos: 'none', moments: 'none' } });
    expect(usePhotoPage.mock.calls.at(-1)[0].enabled).toBe(false);
    expect(useMomentPage.mock.calls.at(-1)[0].enabled).toBe(false);
  });

  it('fetches them where the map says there are some, or may be (a viewer’s visited place)', () => {
    open({ lists: { photos: 'maybe', moments: 'some' } });
    expect(usePhotoPage.mock.calls.at(-1)[0].enabled).toBe(true);
    expect(useMomentPage.mock.calls.at(-1)[0].enabled).toBe(true);
    vi.clearAllMocks();
    // Without the map's word, as before
    open();
    expect(usePhotoPage.mock.calls.at(-1)[0].enabled).toBe(true);
    expect(useMomentPage.mock.calls.at(-1)[0].enabled).toBe(true);
  });

  it('offers a postcard only from a place visited or lived in', () => {
    for (const visit of [null, { status: 'WANT_TO_GO' }]) {
      const { ticket, unmount } = open({ canEdit: true, visit });
      expect(ticket.querySelector('[data-send-postcard]')).toBeNull();
      unmount();
    }
    for (const status of ['VISITED', 'LIVED']) {
      const { ticket, unmount } = open({ canEdit: true, visit: { status } });
      expect(ticket.querySelector('[data-send-postcard]').getAttribute('data-send-postcard')).toBe('FR');
      unmount();
    }
  });

  it('on a phone gives the slideshow a row of its own, and "Plan a trip" the next with the round ones', () => {
    stubMatchMedia(() => false);
    photos = list([{ id: 'p1' }]);
    const { ticket } = open({ canEdit: true, visit: { status: 'VISITED' }, onPlay: vi.fn(), onAddPhotos: vi.fn(), onPlanTrip: vi.fn() });
    const row = ticket.querySelector('[data-ticket-buttons]');
    const cells = [...row.children];
    expect(cells[0].textContent).toBe('Play slideshow');
    expect(cells[0].style.gridColumn).toBe('1 / -1');
    // Its two rows as far apart as the ticket's parts (gap-4), so every row is evenly spaced (19
    // Dec 2026, the user's wish)
    expect(row.className.split(' ')).toContain('gap-y-4');
    expect(ticket.querySelector('[data-ticket-scroll]').className.split(' ')).toContain('gap-4');
    expect(cells.slice(1).map((cell) => cell.querySelector('button')).map((b) => b.getAttribute('aria-label') || b.textContent)).toEqual(['Plan a trip', 'Add photos', 'Notes']);
  });

  // 15 Dec 2026, the user's wishes: the photos are the "Album", headed as Moments are
  it('heads Moments and the Album alike, a capital at the start only', () => {
    const { ticket } = open({ visit: { status: 'VISITED' } });
    const albumHeading = ticket.querySelector('#photos-FR');
    const momentsHeading = ticket.querySelector('#moments-FR');
    expect(albumHeading.textContent).toBe('Album');
    expect(albumHeading.className).not.toContain('uppercase');
    expect(momentsHeading.className).not.toContain('uppercase');
    expect(albumHeading.className).toBe(momentsHeading.className);
    // The grid is named by it
    expect(ticket.querySelector('[aria-labelledby="photos-FR"]')).not.toBeNull();
  });

  it('folds the album away with the arrow on its heading, the same on every ticket for the visit', () => {
    sessionStorage.clear();
    photos = list([{ id: 'p1' }]);
    const first = open({ visit: { status: 'VISITED' } });
    const toggle = first.ticket.querySelector('[data-album-toggle]');
    const body = first.ticket.querySelector('[data-album-body]');
    expect(toggle.closest('h3').id).toBe('photos-FR');
    expect(toggle.getAttribute('aria-expanded')).toBe('true');
    expect(toggle.getAttribute('aria-controls')).toBe(body.id);
    expect(body.hidden).toBe(false);
    expect(body.contains(first.ticket.querySelector('[data-photo-grid]'))).toBe(true);

    fireEvent.click(toggle);
    expect(toggle.getAttribute('aria-expanded')).toBe('false');
    // Hidden, never taken off the page: a half-chosen trip album stays chosen
    expect(body.hidden).toBe(true);
    expect(first.ticket.querySelector('[data-photo-grid]')).not.toBeNull();
    expect(sessionStorage.getItem('mpv:albumClosed')).toBe('1');
    // The moments keep their own fold
    expect(sessionStorage.getItem('mpv:momentsClosed')).toBeNull();
    first.unmount();

    const second = open({ code: 'IT', visit: { status: 'VISITED' } });
    const again = second.ticket.querySelector('[data-album-toggle]');
    expect(again.getAttribute('aria-expanded')).toBe('false');
    fireEvent.click(again);
    expect(second.ticket.querySelector('[data-album-body]').hidden).toBe(false);
    expect(sessionStorage.getItem('mpv:albumClosed')).toBeNull();
  });

  it('ends the row with a round button down to the landmarks, when the place has some', () => {
    photos = list([{ id: 'p1' }]);
    const none = open({ canEdit: true, visit: { status: 'VISITED' }, onPlay: vi.fn(), onAddPhotos: vi.fn(), onPlanTrip: vi.fn() });
    expect(none.ticket.querySelector('[data-go-to-landmarks]')).toBeNull();
    none.unmount();

    useLandmarks.mockReturnValue({ landmarks: [{ id: 'l1' }], loading: false, error: null });
    const { ticket } = open({ canEdit: true, visit: { status: 'VISITED' }, onPlay: vi.fn(), onAddPhotos: vi.fn(), onPlanTrip: vi.fn() });
    expect(useLandmarks).toHaveBeenCalledWith('FR');
    const row = ticket.querySelector('[data-ticket-buttons]');
    expect([...row.querySelectorAll('button')].map((b) => b.getAttribute('aria-label') || b.textContent)).toEqual([
      'Play slideshow',
      'Add photos',
      'Plan a trip',
      'Notes',
      'Go to the landmarks',
    ]);
    const button = row.querySelector('[data-go-to-landmarks]');
    expect(button.textContent).toBe('');
    const heading = ticket.querySelector('#landmarks-FR');
    // Only the ticket's content scrolls, never the boxes round it (15 Dec 2026, the user's
    // report: the header and close stamp slid out of reach)
    heading.scrollIntoView = vi.fn();
    const box = heading.closest('[data-ticket-scroll]');
    expect(box).toBeTruthy();
    box.scrollTo = vi.fn();
    box.getBoundingClientRect = () => ({ top: 100 });
    heading.getBoundingClientRect = () => ({ top: 700 });
    Object.defineProperty(box, 'scrollTop', { value: 50, configurable: true });
    fireEvent.click(button);
    expect(heading.scrollIntoView).not.toHaveBeenCalled();
    // From where it is, the heading's distance below the box's top (jsdom has no padding)
    expect(box.scrollTo).toHaveBeenCalledWith({ top: 650, behavior: 'smooth' });
    expect(document.activeElement).toBe(heading);
  });

  // 15 Dec 2026, the user's wish: two boxes in a moment's form, "choose from albums" and "upload images"
  it('hands a moment’s form the map page’s uploader, or none', () => {
    const uploader = { mapId: 'map-1', onUploaded: vi.fn() };
    const withOne = open({ canEdit: true, mapId: 'map-1', visit: { status: 'VISITED' }, uploader }).ticket;
    expect(withOne.querySelector('[data-moment-list]').getAttribute('data-form-uploader')).toBe('map-1');
    cleanup();
    const without = open({ canEdit: true, mapId: 'map-1', visit: { status: 'VISITED' } }).ticket;
    expect(without.querySelector('[data-moment-list]').getAttribute('data-form-uploader')).toBe('');
  });

  // 15 Dec 2026, the user's wishes: "dividing lines between the buttons, the capital and the
  // landmarks", then "a border above Life's One Shots"
  it('draws a thin line between the buttons, the capital, the landmarks and Life’s One Shots, only between parts that are there', () => {
    const lines = (ticket) => [...ticket.querySelectorAll('[data-ticket-rule]')];
    const after = (el) => el.nextElementSibling;
    useLandmarks.mockReturnValue({ landmarks: [{ id: 'l1' }], loading: false, error: null });
    // France: a capital, landmarks, and One Shots usually seen there (flamingos, the ibex…), still
    // to see for an editor
    const all = open({ code: 'FR', canEdit: true }).ticket;
    const [first, second, third] = lines(all);
    expect(lines(all)).toHaveLength(3);
    expect(first.getAttribute('aria-hidden')).toBe('true');
    expect(first.className).toContain('atlas-rule');
    expect(after(first).hasAttribute('data-country-capitals')).toBe(true);
    expect(after(second).hasAttribute('data-landmarks')).toBe(true);
    expect(after(third).getAttribute('data-one-shots-here')).toBe('FR');
    cleanup();

    // A capital and no landmarks: a line above the capital, and one above the One Shots
    useLandmarks.mockReturnValue({ landmarks: [], loading: false, error: null });
    const noLandmarks = lines(open({ code: 'FR', canEdit: true }).ticket);
    expect(noLandmarks).toHaveLength(2);
    expect(after(noLandmarks[0]).hasAttribute('data-country-capitals')).toBe(true);
    expect(after(noLandmarks[1]).hasAttribute('data-one-shots-here')).toBe(true);
    cleanup();

    // A viewer, with nothing seen there: no One Shots, so no line for them (21 Dec 2026, the
    // user's wish: what's still to see is no visitor's)
    const viewer = open({ code: 'FR' }).ticket;
    expect(viewer.querySelector('[data-one-shots-here]')).toBeNull();
    expect(lines(viewer)).toHaveLength(1);
    cleanup();

    // None of them (the North Pole): no line
    expect(lines(open({ code: 'XN' }).ticket)).toHaveLength(0);
  });

  it('goes down to the landmarks without the glide when motion is reduced, and offers it to a viewer too', () => {
    stubMatchMedia((query) => query.startsWith('(min-width: 768px)') || query === '(prefers-reduced-motion: reduce)');
    useLandmarks.mockReturnValue({ landmarks: [{ id: 'l1' }], loading: false, error: null });
    const { ticket } = open();
    const row = ticket.querySelector('[data-ticket-buttons]');
    expect([...row.querySelectorAll('button')].map((b) => b.getAttribute('aria-label'))).toEqual(['Go to the landmarks']);
    const heading = ticket.querySelector('#landmarks-FR');
    const box = heading.closest('[data-ticket-scroll]');
    box.scrollTo = vi.fn();
    fireEvent.click(row.querySelector('[data-go-to-landmarks]'));
    expect(box.scrollTo).toHaveBeenCalledWith({ top: 0, behavior: 'auto' });
    expect(document.activeElement).toBe(heading);
  });

  // 15 Dec 2026, the user's report: a key pressed after a click drew a focus ring round it
  it('shows no focus ring on the Moments arrow after a press, until it loses focus', () => {
    const { ticket } = open({ visit: { status: 'VISITED' } });
    const toggle = ticket.querySelector('[data-moments-toggle]');
    expect(toggle.className).toContain('data-[pointer-focus]:outline-none!');
    fireEvent.pointerDown(toggle);
    expect(toggle.hasAttribute('data-pointer-focus')).toBe(true);
    fireEvent.blur(toggle);
    expect(toggle.hasAttribute('data-pointer-focus')).toBe(false);
  });

  it('has no empty row of buttons when there’s nothing to press', () => {
    const { ticket } = open({ onPlay: vi.fn() });
    expect(ticket.querySelector('[data-ticket-buttons]')).toBeNull();
  });

  it('offers a viewer no editing, nor a slideshow without photos', () => {
    const { ticket } = open({ onPlay: vi.fn(), onAddPhotos: vi.fn(), onPlanTrip: vi.fn() });
    expect(screen.queryByText('Play slideshow')).toBeNull();
    expect(screen.queryByText('Add photos')).toBeNull();
    expect(screen.queryByText('Plan a trip')).toBeNull();
    expect(ticket.querySelector('[data-print-download]')).toBeNull();
    expect(ticket.querySelector('[data-share-show]')).toBeNull();
    expect(ticket.querySelector('[data-send-postcard]')).toBeNull();
  });

  it('opens the country on its own map, counting the states visited', async () => {
    getSubdivisions.mockResolvedValue({ subdivisions: [{ status: 'VISITED' }, { status: 'WANT_TO_GO' }, { status: 'LIVED' }] });
    const onOpenCountryMap = vi.fn();
    const { ticket } = open({ onOpenCountryMap });
    const count = ticket.querySelector('[data-states-marked]');
    expect(count.textContent).toBe('0 of 103 departments visited');
    await waitFor(() => expect(ticket.querySelector('[data-states-marked]').textContent).toBe('2 of 103 departments visited'));
    expect(ticket.querySelector('[data-states-marked]').hasAttribute('aria-busy')).toBe(false);
    expect(getSubdivisions).toHaveBeenCalledWith({ mapId: 'map-1' }, 'FR');
    fireEvent.click(screen.getByLabelText('Open France on its own map'));
    expect(onOpenCountryMap).toHaveBeenCalledWith('FR');
  });

  it('draws “Open country” in the look of the close stamp beside it', () => {
    open({ onOpenCountryMap: vi.fn() });
    const button = screen.getByLabelText('Open France on its own map');
    const stamp = screen.getByLabelText('Close France');
    expect(button.hasAttribute('data-open-country')).toBe(true);
    for (const look of ['rounded-full', 'border-double', 'border-poster-red', 'bg-poster-paper', 'text-poster-red', 'shadow-paper']) {
      expect(stamp.classList.contains(look)).toBe(true);
      expect(button.classList.contains(look)).toBe(true);
    }
    // No longer the plain gold-edged button
    expect(button.classList.contains('btn-paper')).toBe(false);
  });

  it('opens Antarctica’s and the North Pole’s maps as “Open map”, the South Pole opening Antarctica’s, with no count of states', () => {
    for (const [code, label, opens] of [
      ['AQ', 'Open Antarctica on its own map', 'AQ'],
      ['XS', 'Open the map of Antarctica', 'AQ'],
      ['XN', 'Open North Pole on its own map', 'XN'],
    ]) {
      const onOpenCountryMap = vi.fn();
      const { ticket, unmount } = open({ code, onOpenCountryMap });
      const button = screen.getByLabelText(label);
      expect(button.textContent, code).toBe('Open map');
      expect(ticket.querySelector('[data-states-marked]'), code).toBeNull();
      fireEvent.click(button);
      expect(onOpenCountryMap, code).toHaveBeenCalledWith(opens);
      unmount();
    }
    expect(getSubdivisions).not.toHaveBeenCalled();
    // The magnetic poles have none
    open({ code: 'QN', onOpenCountryMap: vi.fn() });
    expect(document.querySelector('[data-open-country]')).toBeNull();
  });

  it('gives a region its own visit, and its country’s photos and moments', async () => {
    const onOpenPlace = vi.fn();
    const onOpenCountryMap = vi.fn();
    const onPlanTrip = vi.fn();
    const { ticket } = open({ code: 'XB', canEdit: true, visit: { status: 'VISITED' }, onOpenPlace, onOpenCountryMap, onPlay: vi.fn(), onAddPhotos: vi.fn(), onPlanTrip });
    expect(ticket.textContent).toContain('A region of Indonesia');
    expect(screen.getByText('Part of Indonesia')).toBeTruthy();
    expect(ticket.querySelector('[data-photo-grid]')).toBeNull();
    expect(ticket.querySelector('[data-moment-list]')).toBeNull();
    expect(usePhotoPage.mock.calls[0][0].enabled).toBe(false);
    expect(screen.queryByLabelText('Add photos')).toBeNull();
    // "Plan a trip" and the note's pen in the row at the top, as on a country's ticket
    expect([...ticket.querySelector('[data-ticket-buttons]').querySelectorAll('button')].map((b) => b.getAttribute('aria-label') || b.textContent)).toEqual(['Plan a trip', 'Notes']);
    fireEvent.click(screen.getByText('Plan a trip'));
    expect(onPlanTrip).toHaveBeenCalledWith('XB');
    expect(ticket.querySelector('[data-travel-desk]').getAttribute('data-travel-desk')).toBe('ID');
    // A postcard from Bali itself, with no photos of its own to choose from (they're Indonesia's)
    expect(ticket.querySelector('[data-send-postcard]').getAttribute('data-send-postcard')).toBe('XB');
    expect(ticket.querySelector('[data-send-postcard]').getAttribute('data-photos')).toBe('');
    fireEvent.click(screen.getByText('Open Indonesia'));
    expect(onOpenPlace).toHaveBeenCalledWith('ID');
    fireEvent.click(screen.getByLabelText('Open the map of Indonesia'));
    expect(onOpenCountryMap).toHaveBeenCalledWith('ID');
    await waitFor(() => expect(getSubdivisions).toHaveBeenCalledWith({ mapId: 'map-1' }, 'ID'));
  });

  // On a phone the "Region" stamp is in the stub, straight under the poster (17 Dec 2026, the
  // user's wish); on a wider screen it heads the content. Since 19 Dec 2026 only a phone on its
  // side has a stub (the upright one's below)
  it('puts a region’s stamp under the poster on a phone on its side, at the head of the content elsewhere', () => {
    const wide = open({ code: 'XB', canEdit: true, visit: { status: 'LIVED' } });
    const stamps = () => [...wide.ticket.querySelectorAll('[data-region-stamp]')];
    expect(stamps()).toHaveLength(1);
    expect(wide.stub().contains(stamps()[0])).toBe(false);
    expect(stamps()[0].textContent).toBe('Region');
    wide.unmount();

    stubMatchMedia(() => false);
    const { ticket, stub } = open({ code: 'XB', canEdit: true, visit: { status: 'LIVED' } });
    const [stamp] = ticket.querySelectorAll('[data-region-stamp]');
    expect(ticket.querySelectorAll('[data-region-stamp]')).toHaveLength(1);
    expect(stub().contains(stamp)).toBe(true);
    // Straight under the poster
    expect(stamp.previousElementSibling.tagName).toBe('FIGURE');
  });

  // 19 Dec 2026, the user's design: "move most of the stuff from the left hand col into the top
  // part". A phone held upright has no stub: the poster, status and first visit are in the header,
  // the country guide among the round buttons
  describe('on a phone held upright', () => {
    beforeEach(() => stubMatchMedia((query) => query === UPRIGHT_PHONE_QUERY));

    it('has no stub: the poster, how the map stands with it and the first visit are in the header', () => {
      const { ticket, stub } = open({ visit: { status: 'VISITED', firstVisitedOn: '2018-07-14' } });
      expect(stub()).toBeNull();
      const header = ticket.querySelector('header[data-ticket-header-poster]');
      expect(header.querySelector('[data-ticket-poster]')).not.toBeNull();
      const line = header.querySelector('[data-ticket-status]');
      expect(line.textContent).toBe(`Visited, First went ${formatDay('2018-07-14')}`);
      // A viewer reads it there, so the content's own line goes
      expect(line.hasAttribute('aria-hidden')).toBe(false);
      expect(ticket.textContent).not.toContain('Visited, first on');
    });

    it('asks "Somewhere to go next?" before a visit', () => {
      const { ticket } = open();
      expect(ticket.querySelector('header [data-ticket-status]').textContent).toBe('Not been yet, Somewhere to go next?');
    });

    it('keeps an editor’s controls in the content, the header’s line hidden from screen readers', () => {
      const { ticket } = open({ canEdit: true, visit: { status: 'VISITED' } });
      expect(ticket.querySelector('[data-ticket-scroll] [data-status-controls] select')).not.toBeNull();
      expect(ticket.querySelector('header [data-ticket-status]').getAttribute('aria-hidden')).toBe('true');
    });

    it('puts the country guide last among the round buttons', () => {
      photos = list([{ id: 'p1' }]);
      const { ticket } = open({ canEdit: true, visit: { status: 'VISITED' }, onPlay: vi.fn(), onAddPhotos: vi.fn(), onPlanTrip: vi.fn() });
      const cells = [...ticket.querySelector('[data-ticket-buttons]').children];
      const names = cells.map((cell) => cell.querySelector('a, button')).map((b) => b.getAttribute('aria-label') || b.textContent);
      expect(names).toEqual(['Play slideshow', 'Plan a trip', 'Add photos', 'Notes', 'Country guide']);
      const guide = cells.at(-1).querySelector('a');
      expect(guide.getAttribute('href')).toBe('/travel/europe/france');
      expect(guide.hasAttribute('data-country-guide')).toBe(true);
    });

    it('gives a viewer the guide alone, and a UK nation the UK’s', () => {
      const { ticket } = open({ code: 'XC' }, { splitUk: true });
      const row = ticket.querySelector('[data-ticket-buttons]');
      const cells = [...row.children];
      expect(cells).toHaveLength(1);
      expect(cells[0].querySelector('a').getAttribute('href')).toBe('/travel/europe/united-kingdom');
      // Round ones alone keep to the row's start: an empty column takes the room left
      expect(row.style.gridTemplateColumns).toBe('auto minmax(0px, 1fr)');
    });

    // 21 Dec 2026, the user's wish: on a shared map, fewer buttons, so one row
    it('puts a viewer’s slideshow on one row with the landmarks and the guide', () => {
      photos = list([{ id: 'p1' }]);
      useLandmarks.mockReturnValue({ landmarks: [{ id: 'l1' }], loading: false, error: null });
      const { ticket } = open({ visit: { status: 'VISITED' }, onPlay: vi.fn() });
      const row = ticket.querySelector('[data-ticket-buttons]');
      const cells = [...row.children];
      expect(cells.map((cell) => cell.querySelector('a, button')).map((b) => b.getAttribute('aria-label') || b.textContent)).toEqual(['Play slideshow', 'Go to the landmarks', 'Country guide']);
      expect(cells[0].style.gridColumn).toBe('');
      expect(row.style.gridTemplateColumns).toBe('minmax(0px, 1fr) auto auto');
    });

    it('puts a region’s stamp at the head of the content', () => {
      const { ticket } = open({ code: 'XB', canEdit: true, visit: { status: 'LIVED' } });
      const stamps = ticket.querySelectorAll('[data-region-stamp]');
      expect(stamps).toHaveLength(1);
      expect(ticket.querySelector('[data-ticket-scroll]').contains(stamps[0])).toBe(true);
    });
  });

  it('gives a country no region stamp', () => {
    stubMatchMedia(() => false);
    const { ticket } = open({ code: 'ID', visit: { status: 'VISITED' } });
    expect(ticket.querySelector('[data-region-stamp]')).toBeNull();
  });

  it('marks a special place, and says a magnetic pole wanders', () => {
    const { ticket } = open({ code: 'QN' });
    expect(ticket.textContent).toContain('Special place');
    expect(ticket.textContent).toContain('The magnetic poles wander');
  });

  it('wears its badge once visited', () => {
    const { ticket } = open({ visit: { status: 'VISITED' } });
    expect(ticket.querySelector('header svg')).not.toBeNull();
  });

  it('says why it’s locked for an unverified address', () => {
    open({ locked: true });
    expect(screen.getByText(/to mark countries, write notes, plan trips, or add moments and photos/)).toBeTruthy();
  });

  it('shows changes made elsewhere on the page', () => {
    const { rerender } = render(
      withProviders(<CountryPanel code='FR' canEdit={false} onSetVisit={vi.fn()} photoSource={{ mapId: 'm' }} photosVersion={1} onClose={() => {}} />),
    );
    expect(photos.reload).not.toHaveBeenCalled();
    rerender(withProviders(<CountryPanel code='FR' canEdit={false} onSetVisit={vi.fn()} photoSource={{ mapId: 'm' }} photosVersion={2} onClose={() => {}} />));
    expect(photos.reload).toHaveBeenCalled();
    expect(moments.reload).toHaveBeenCalled();
  });

  it('asks which nations an old UK mark means, raising them and carrying the note and date to the first', async () => {
    const nations = { XC: { status: 'LIVED', notes: 'Edinburgh', firstVisitedOn: '2015-01-01' }, XE: null };
    const { onSetVisit, onClose, ticket } = open(
      { code: 'GB', canEdit: true, visit: { status: 'VISITED', notes: 'London calling', firstVisitedOn: '2010-05-05' }, visitOf: (c) => nations[c] ?? null },
      { splitUk: true },
    );
    // No status of its own to set: the nations are asked about instead
    expect(ticket.querySelector('aside select')).toBeNull();
    fireEvent.click(screen.getByLabelText('England'));
    fireEvent.click(screen.getByText('Save'));
    await waitFor(() => expect(onClose).toHaveBeenCalled());
    // (Splitting an old mark is no first visit: nothing to celebrate)
    expect(onSetVisit.mock.calls).toEqual([
      // Scotland, the first ticked: lived there already (never lowered), gets the note and the earlier date
      ['XC', 'LIVED', { notes: 'Edinburgh\n\nLondon calling', firstVisitedOn: '2010-05-05' }],
      ['XE', 'VISITED', undefined],
      ['GB', null],
    ]);
  });
});

describe('CountryPanel: its trips’ albums', () => {
  const trips = [
    { id: 't2012', title: 'Vietnam 2012', startDate: '2012-03-01', endDate: '2012-03-10' },
    { id: 't2020', title: 'Vietnam 2020', startDate: '2020-01-02', endDate: '2020-01-12' },
  ];
  const groups = {
    total: 9,
    countries: [{ countryCode: 'VN', count: 9 }],
    unplaced: null,
    trips: [],
    noTrip: null,
    groups: [
      { countryCode: 'VN', tripId: 't2020', count: 4 },
      { countryCode: 'VN', tripId: 't2012', count: 3 },
      { countryCode: 'VN', tripId: null, count: 2 },
    ],
  };

  it('offers each trip’s photos, oldest first, then those on no trip, and lists the one chosen', () => {
    usePhotoGroups.mockReturnValue({ groups, loading: false, error: null });
    const tripList = list([{ id: 'p-2012' }]);
    usePhotoPage.mockImplementation((filters) => (filters.tripId ? tripList : photos));
    const { container } = open({ code: 'VN', trips, visit: { status: 'VISITED' }, canEdit: true, onPlanTrip: vi.fn() });
    const choices = [...container.querySelectorAll('[data-country-trip]')].map((b) => b.textContent);
    expect(choices).toEqual(['Every photo (9)', 'Vietnam 2012 (3)', 'Vietnam 2020 (4)', 'Not on a trip (2)']);
    // Inside the album they choose for, first under its heading, folding away with it, on every
    // screen (19 Dec 2026, the user's wishes: they were under the row of buttons at the top, above
    // the moments)
    const albums = container.querySelector('[data-country-trip]').parentElement;
    const body = container.querySelector('[data-album-body]');
    expect(albums.parentElement).toBe(body);
    expect(body.firstElementChild).toBe(albums);
    expect(Boolean(albums.compareDocumentPosition(container.querySelector('[data-moment-list]')) & Node.DOCUMENT_POSITION_PRECEDING)).toBe(true);
    fireEvent.click(container.querySelector('[data-album-toggle]'));
    expect(body.hidden).toBe(true);
    fireEvent.click(container.querySelector('[data-album-toggle]'));
    expect(container.querySelector('[data-country-trip="all"]').getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(container.querySelector('[data-country-trip="t2012"]'));
    expect(container.querySelector('[data-country-trip="t2012"]').getAttribute('aria-pressed')).toBe('true');
    expect(usePhotoPage).toHaveBeenCalledWith(expect.objectContaining({ mapId: 'map-1', country: 'VN', tripId: 't2012', showFor: Infinity }));
    expect(screen.getByText('photo p-2012')).toBeTruthy();
    // A trip's album's photos have no frame either
    expect(container.querySelector('[data-photo-grid]').getAttribute('data-plain')).toBe('true');
  });

  it('offers none when the photos are all from one trip', () => {
    usePhotoGroups.mockReturnValue({ groups: { ...groups, groups: [{ countryCode: 'VN', tripId: 't2012', count: 3 }] }, loading: false, error: null });
    const { container } = open({ code: 'VN', trips, visit: { status: 'VISITED' } });
    expect(container.querySelector('[data-country-trip]')).toBeNull();
  });
});
