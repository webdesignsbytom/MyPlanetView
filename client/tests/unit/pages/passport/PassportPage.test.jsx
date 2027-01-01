import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import PassportPage from '@/pages/passport/PassportPage';
import { getPassport, updateMap } from '@/api/travelApi';
import { myMaps } from '@/utils/map/mapListCache';
import { MAP_PASSPORT_PAGE_URL, PASSPORT_PAGE_URL, SHARED_PASSPORT_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';
import { NAVY_PILL } from '@/utils/layout/navyPill';

vi.mock('@/api/travelApi', () => ({ getPassport: vi.fn(), updateMap: vi.fn() }));
// The map list, for /passport (your own map's) and "Switch passport"
vi.mock('@/utils/map/mapListCache', () => ({ myMaps: { load: vi.fn() } }));
// The book is PassportBook's own test's: a stand-in with its callback, saying what else it got
vi.mock('@/components/passport/PassportBook', () => ({
  default: ({ passport, onOpenPhoto, openAt, travellerEdit, petEdit, ...rest }) => (
    <div
      data-book={passport.map.name}
      data-open-at={openAt ?? ''}
      data-props={Object.keys(rest).sort().join(',')}
      data-edit={travellerEdit ? (travellerEdit.locked ? 'locked' : 'on') : 'off'}
      data-pet-edit={petEdit ? (petEdit.locked ? 'locked' : 'on') : 'off'}
      data-pets={(passport.pets ?? []).map((p) => `${p.id}:${p.photo?.source ?? ''}`).join(',')}
      data-travellers={passport.travellers.map((t) => `${t.id}:${t.signature ?? ''}`).join(',')}
      data-traveller-names={passport.travellers.map((t) => `${t.id}:${[t.name, t.lastName].filter(Boolean).join(' ')}`).join(',')}
      data-cover={passport.map.passportColour ?? ''}
      data-lettering={passport.map.passportLettering ?? ''}
    >
      <button type='button' onClick={() => onOpenPhoto('photo-1')}>
        Open a stamp’s photo
      </button>
      {travellerEdit ? (
        <>
          <button type='button' onClick={() => travellerEdit.onEditPhoto(passport.travellers[0])}>
            Edit a photo
          </button>
          <button type='button' onClick={() => travellerEdit.onEditSignature(passport.travellers[0])}>
            Edit a signature
          </button>
        </>
      ) : null}
      {petEdit && passport.pets?.length ? (
        <button type='button' onClick={() => petEdit.onEditPhoto(passport.pets[0])}>
          Edit a pet’s photo
        </button>
      ) : null}
    </div>
  ),
}));
// A traveller's photo and signature dialogs (their own tests): stand-ins that save
vi.mock('@/components/passport/TravellerPhotoDialog', () => ({
  default: ({ mapId, traveller, onSaved, onClose, forPet = false }) => (
    <div role='dialog' data-photo-dialog={`${mapId}:${traveller.id}`} data-for-pet={String(forPet)}>
      <button type='button' onClick={() => onSaved({ ...traveller, photo: { source: 'MAP' } })}>
        Save it
      </button>
      <button type='button' onClick={onClose}>
        Close it
      </button>
    </div>
  ),
}));
vi.mock('@/components/passport/TravellerSignatureDialog', () => ({
  default: ({ traveller, onSaved, onClose }) => (
    <div role='dialog' data-signature-dialog={traveller.id}>
      <button
        type='button'
        onClick={() => {
          onSaved({ ...traveller, signature: 'M1 1L2 2' });
          onClose();
        }}
      >
        Sign it
      </button>
    </div>
  ),
}));
// The details card under the book (tested on its own): where it shows, and what its saves do
vi.mock('@/components/passport/PassportDetailsCard', () => ({
  default: ({ mapId, travellers, locked, onSaved, onEditPhoto, onEditSignature }) => (
    <div data-details-card={`${mapId}:${travellers.map((t) => t.id).join(',')}`} data-locked={String(locked)}>
      <button type='button' onClick={() => onEditPhoto(travellers[0])}>
        Details photo
      </button>
      <button type='button' onClick={() => onEditSignature(travellers[0])}>
        Details signature
      </button>
      <button type='button' onClick={() => onSaved([{ id: 'trav-1', name: 'Charles', lastName: 'Reid' }], { birthplaceChanged: false })}>
        Save a name
      </button>
      <button type='button' onClick={() => onSaved([{ id: 'trav-1', birthCountryCode: 'IE' }], { birthplaceChanged: true })}>
        Save a birthplace
      </button>
    </div>
  ),
}));
// The pets card under the book (tested on its own): where it shows, and what its saves do
vi.mock('@/components/passport/PassportPetsCard', () => ({
  default: ({ mapId, pets, locked, onChanged, onEditPhoto }) => (
    <div data-pets-card={`${mapId}:${pets.map((p) => p.id).join(',')}`} data-locked={String(locked)}>
      <button type='button' onClick={() => onChanged([...pets, { id: 'pet-new', name: 'Biscuit', animal: 'DOG', photo: null }])}>
        Add Biscuit
      </button>
      {pets.length ? (
        <button type='button' onClick={() => onEditPhoto(pets[0])}>
          Card pet photo
        </button>
      ) : null}
    </div>
  ),
}));
vi.mock('@/components/photos/PhotoViewer', () => ({ default: ({ photoId, shareCode }) => <div data-photo-viewer={photoId} data-share={shareCode ?? ''} /> }));

const passport = (over = {}) => ({
  map: { name: 'Charlie & Alex’s travels', groupType: 'COUPLE' },
  travellers: [],
  pages: [{ stamps: [{ id: 's1', photoChosen: false }] }],
  ...over,
});
const status = (code) => Object.assign(new Error(String(code)), { response: { status: code } });

const openOwn = (at = '/maps/map-1/passport') => renderPage(<PassportPage />, { path: MAP_PASSPORT_PAGE_URL, at, auth: signedIn() });
const openShared = () => renderPage(<PassportPage />, { path: SHARED_PASSPORT_PAGE_URL, at: '/shared/ABCD-EFGH-JKMN/passport' });
const book = () => document.querySelector('[data-book]');

beforeEach(() => {
  vi.clearAllMocks();
  localStorage.clear();
  // A map's own address reads the list too, for "Switch passport"
  myMaps.load.mockReturnValue(new Promise(() => {}));
});

const SOLO = { id: 'map-1', name: 'Tom’s travels', role: 'OWNER', isDefault: true };
const COUPLE = { id: 'map-2', name: 'Tom & Gigie’s travels', role: 'OWNER' };
const MORGANS = { id: 'map-3', name: 'The Morgans', role: 'VIEWER', ownerName: 'Alex' };
const named = (mapId) => ({ passport: passport({ map: { id: mapId, name: { 'map-1': SOLO.name, 'map-2': COUPLE.name, 'map-3': MORGANS.name }[mapId] } }) });
const picker = () => document.querySelector('[data-passport-map-picker] select');

describe('PassportPage', () => {
  it('has one main labelled by its h1, busy with a loading state while the passport opens', () => {
    getPassport.mockReturnValue(new Promise(() => {}));
    openOwn();
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(headings()).toEqual(['Passport']);
    expect(document.getElementById(main.getAttribute('aria-labelledby')).tagName).toBe('H1');
    expect(main.getAttribute('aria-busy')).toBe('true');
    expect(main.querySelector('[role="status"]').textContent).toContain('Opening the passport…');
    // A passport's shape with the ring turning round its stamp, not a card with a spinner (16 Dec 2026)
    expect(main.querySelector('[data-passport-loading]')).not.toBeNull();
    const loading = main.querySelector('[data-panel-busy]');
    expect(loading.getAttribute('data-shape')).toBe('passport');
    expect(loading.querySelector('[data-busy-ring]')).not.toBeNull();
    expect(main.querySelector('.animate-spin')).toBeNull();
  });

  it('opens the map’s passport, named after the map, with a way back to it', async () => {
    getPassport.mockResolvedValue({ passport: passport() });
    openOwn();
    await waitFor(() => expect(book()).toBeTruthy());
    expect(getPassport).toHaveBeenCalledWith({ mapId: 'map-1' });
    expect(headings()).toEqual(['Charlie & Alex’s travels']);
    expect(onlyMain().main.getAttribute('aria-busy')).toBeNull();
    expect(screen.getByText('Back to the map').getAttribute('href')).toBe('/maps/map-1');
    // The map's scrapbook: a page of its own, linked from here, nothing of them in the book (15 Dec 2026)
    expect(document.querySelector('[data-scrapbook-link]').getAttribute('href')).toBe('/maps/map-1/scrapbook');
    // Both the bucket list's navy pills, each with its icon (19 Dec 2026, the user's wish)
    for (const link of document.querySelectorAll('[data-back-to-map], [data-scrapbook-link]')) {
      expect(link.className).toBe(NAVY_PILL);
      expect(link.querySelectorAll('svg')).toHaveLength(1);
    }
    // Side by side where they fit across the words, one over the other beside the prints from lg,
    // side by side again from 2xl (25 Dec 2026: side by side they pushed the title over the prints)
    expect(document.querySelector('[data-passport-links]').className.split(' ')).toEqual(
      expect.arrayContaining(['min-[44rem]:grid-flow-col', 'lg:grid-flow-row', '2xl:grid-flow-col']),
    );
    // Nobody picks a stamp's photo here (24 Nov 2026, the user's wish)
    expect(book().getAttribute('data-props')).toBe('');
    expect(screen.queryByText(/choose/i)).toBeNull();
  });

  // 24 Nov 2026, the user's wish: the celebration's "Open passport" names the new place in the
  // link's state, and the book opens from its cover straight to its page
  it('hands the book the place a celebration’s link named, and none otherwise', async () => {
    getPassport.mockResolvedValue({ passport: passport() });
    const { unmount } = openOwn({ pathname: '/maps/map-1/passport', state: { openAt: 'KE' } });
    await waitFor(() => expect(book()).toBeTruthy());
    expect(book().getAttribute('data-open-at')).toBe('KE');
    unmount();
    openOwn();
    await waitFor(() => expect(book()).toBeTruthy());
    expect(book().getAttribute('data-open-at')).toBe('');
  });

  // 3 Dec 2026, the user's wish: the site bar's "Passport" (in Pricing's place, signed in)
  describe('/passport: your own map’s', () => {
    const openMine = () => renderPage(<PassportPage />, { path: PASSPORT_PAGE_URL, auth: signedIn() });

    beforeEach(() => {
      localStorage.clear();
    });

    it('opens your default map’s passport, found as /map finds it, with a way back to your map', async () => {
      myMaps.load.mockResolvedValue([{ id: 'shared', role: 'VIEWER' }, { id: 'map-1', role: 'OWNER', isDefault: true }]);
      getPassport.mockResolvedValue({ passport: passport() });
      openMine();
      await waitFor(() => expect(book()).toBeTruthy());
      expect(myMaps.load).toHaveBeenCalledWith('user-1');
      expect(getPassport.mock.calls).toEqual([[{ mapId: 'map-1' }]]);
      expect(headings()).toEqual(['Charlie & Alex’s travels']);
      expect(screen.getByText('Back to the map').getAttribute('href')).toBe('/map');
      expect(JSON.parse(localStorage.getItem('mpv:defaultMap'))).toEqual({ userId: 'user-1', mapId: 'map-1' });
    });

    it('waits, busy, for the map list before asking for a passport', () => {
      myMaps.load.mockReturnValue(new Promise(() => {}));
      openMine();
      expect(onlyMain().main.getAttribute('aria-busy')).toBe('true');
      expect(getPassport).not.toHaveBeenCalled();
    });

    // 14 Dec 2026, the user's wish: "if i have a map selected from the map page, that should be
    // the passport that shows up first"
    it('opens the passport of the map last open on the map page first, with a way back to that map', async () => {
      localStorage.setItem('mpv:lastMap', JSON.stringify({ userId: 'user-1', mapId: 'map-2' }));
      myMaps.load.mockResolvedValue([SOLO, COUPLE]);
      getPassport.mockImplementation(({ mapId }) => Promise.resolve(named(mapId)));
      openMine();
      await waitFor(() => expect(book()?.getAttribute('data-book')).toBe(COUPLE.name));
      // Asked for at once, before the list answered, and never your default map's
      expect(getPassport.mock.calls).toEqual([[{ mapId: 'map-2' }]]);
      await waitFor(() => expect(screen.getByText('Back to the map').getAttribute('href')).toBe('/maps/map-2'));
    });

    it('opens your default map’s passport when the map last open is no longer one you can open', async () => {
      localStorage.setItem('mpv:lastMap', JSON.stringify({ userId: 'user-1', mapId: 'gone' }));
      myMaps.load.mockResolvedValue([SOLO, COUPLE]);
      getPassport.mockImplementation(({ mapId }) => (mapId === 'gone' ? Promise.reject(status(404)) : Promise.resolve(named(mapId))));
      openMine();
      await waitFor(() => expect(book()?.getAttribute('data-book')).toBe(SOLO.name));
      expect(screen.queryByText('This map doesn’t exist, or it hasn’t been shared with you.')).toBeNull();
      expect(screen.getByText('Back to the map').getAttribute('href')).toBe('/map');
    });

    it('never takes another user’s last map', async () => {
      localStorage.setItem('mpv:lastMap', JSON.stringify({ userId: 'someone-else', mapId: 'map-2' }));
      myMaps.load.mockResolvedValue([SOLO, COUPLE]);
      getPassport.mockImplementation(({ mapId }) => Promise.resolve(named(mapId)));
      openMine();
      await waitFor(() => expect(book()?.getAttribute('data-book')).toBe(SOLO.name));
      expect(getPassport).not.toHaveBeenCalledWith({ mapId: 'map-2' });
    });

    it('switches to another map’s passport in place, and remembers it as the last map', async () => {
      myMaps.load.mockResolvedValue([SOLO, COUPLE, MORGANS]);
      getPassport.mockImplementation(({ mapId }) => Promise.resolve(named(mapId)));
      openMine();
      await waitFor(() => expect(book()?.getAttribute('data-book')).toBe(SOLO.name));
      expect(picker().value).toBe('map-1');
      const groups = [...picker().querySelectorAll('optgroup')].map((group) => [group.label, [...group.querySelectorAll('option')].map((o) => o.textContent)]);
      expect(groups).toEqual([
        ['Your maps', [SOLO.name, COUPLE.name]],
        ['Shared with you', ['The Morgans (Alex’s)']],
      ]);
      fireEvent.change(picker(), { target: { value: 'map-2' } });
      await waitFor(() => expect(book()?.getAttribute('data-book')).toBe(COUPLE.name));
      expect(headings()).toEqual([COUPLE.name]);
      expect(document.querySelector('[data-here]').getAttribute('data-here')).toBe('/passport');
      expect(JSON.parse(localStorage.getItem('mpv:lastMap'))).toEqual({ userId: 'user-1', mapId: 'map-2' });
      expect(screen.getByText('Back to the map').getAttribute('href')).toBe('/maps/map-2');
      // A map shared with you has its passport too
      fireEvent.change(picker(), { target: { value: 'map-3' } });
      await waitFor(() => expect(book()?.getAttribute('data-book')).toBe(MORGANS.name));
    });

    // 19 Dec 2026, the user's wish: "a hero like the bucket list page but with the drop down menu in the hero"
    it('opens with the bucket list’s top: the map’s name, its lines, “Switch passport” and the links in it, two prints beside them', async () => {
      myMaps.load.mockResolvedValue([SOLO, COUPLE]);
      getPassport.mockImplementation(({ mapId }) => Promise.resolve(named(mapId)));
      openMine();
      await waitFor(() => expect(book()).toBeTruthy());
      const { main } = onlyMain();
      const hero = main.querySelector('header[data-passport-hero]');
      expect(hero.querySelector('h1').textContent).toBe(SOLO.name);
      expect(document.getElementById(main.getAttribute('aria-describedby')).textContent).toBe(
        'A page for every country, in the order it was first visited, with a stamp for every landmark in the photos.',
      );
      expect(hero.contains(picker())).toBe(true);
      expect(hero.querySelector('[data-back-to-map]')).not.toBeNull();
      expect(hero.querySelector('[data-scrapbook-link]')).not.toBeNull();
      expect([...hero.querySelectorAll('[data-passport-print]')].map((print) => print.getAttribute('data-passport-print'))).toEqual([
        'seville-cathedral-and-alcazar',
        'nubian-monuments-abu-simbel',
        'eiffel-tower',
      ]);
      // Four of the map's loading screen's country stamps (19 Dec 2026, the user's wishes): Morocco's
      // at the top, Spain's, France's and Egypt's for the prints' landmarks, in the poster look; and
      // since 22 Dec 2026 three postmarks in the others' places (the user's wish: "a combination of
      // these country stamps and the little stamps")
      const stamps = [...hero.querySelectorAll('[data-passport-stamp]')];
      expect(stamps.map((stamp) => stamp.getAttribute('data-passport-stamp'))).toEqual(['MA', 'ES', 'FR', 'EG']);
      for (const stamp of stamps) expect(stamp.getAttribute('class')).toContain('poster-look');
      expect(hero.querySelector('[data-passport-stamp="FR"]').textContent).toContain('PARIS');
      expect(hero.querySelector('[data-passport-stamp="EG"]').textContent).toContain('CAIRO');
      // No two side by side in one ink, and Paris an oval beside Seville's hexagon (23 Dec 2026,
      // the user's wish: the daily landmark's mix of stamps)
      expect(hero.querySelector('[data-passport-stamp="FR"] ellipse')).not.toBeNull();
      expect(hero.querySelector('[data-passport-stamp="ES"] ellipse')).toBeNull();
      const inkOf = (code) => hero.querySelector(`[data-passport-stamp="${code}"] g [class*="stroke-"]`).getAttribute('class');
      expect(inkOf('ES')).not.toBe(inkOf('MA'));
      expect(inkOf('FR')).not.toBe(inkOf('ES'));
      const postmarks = [...hero.querySelectorAll('[data-passport-postmark]')];
      expect(postmarks.map((mark) => [mark.getAttribute('data-passport-postmark'), mark.textContent])).toEqual([
        ['control', 'PASSPORTCONTROL'],
        ['voyage', 'BONVOYAGE'],
        ['air', 'AIRMAIL'],
      ]);
      // The book under it, as wide as before
      expect(main.querySelector('[data-passport-content]').className).toContain('max-w-4xl');
      expect(main.querySelector('[data-passport-content]').contains(book())).toBe(true);
    });

    it('offers no switch with only one map', async () => {
      myMaps.load.mockResolvedValue([SOLO]);
      getPassport.mockImplementation(({ mapId }) => Promise.resolve(named(mapId)));
      openMine();
      await waitFor(() => expect(book()).toBeTruthy());
      expect(document.querySelector('[data-passport-map-picker]')).toBeNull();
    });

    it('starts with the map remembered from last time while the list confirms it', async () => {
      localStorage.setItem('mpv:defaultMap', JSON.stringify({ userId: 'user-1', mapId: 'map-1' }));
      myMaps.load.mockReturnValue(new Promise(() => {}));
      getPassport.mockResolvedValue({ passport: passport() });
      openMine();
      await waitFor(() => expect(book()).toBeTruthy());
      expect(getPassport).toHaveBeenCalledWith({ mapId: 'map-1' });
    });

    it('with no map at all, offers to set one up', async () => {
      myMaps.load.mockResolvedValue([]);
      openMine();
      expect(await screen.findByText('You don’t have a map yet.')).toBeTruthy();
      expect(screen.getByText('Set up my map').getAttribute('href')).toBe('/welcome');
      expect(getPassport).not.toHaveBeenCalled();
      expect(onlyMain().main.getAttribute('aria-busy')).toBeNull();
    });

    it('says why when your maps can’t be read', async () => {
      myMaps.load.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Maps are resting.' }));
      openMine();
      expect(await screen.findByText('Maps are resting.')).toBeTruthy();
      expect(screen.queryByText('Set up my map')).toBeNull();
    });
  });

  it('a map’s own address opens its own map’s passport, the list only for switching to another’s', async () => {
    localStorage.setItem('mpv:lastMap', JSON.stringify({ userId: 'user-1', mapId: 'map-2' }));
    myMaps.load.mockResolvedValue([SOLO, COUPLE]);
    getPassport.mockImplementation(({ mapId }) => Promise.resolve(named(mapId)));
    openOwn();
    await waitFor(() => expect(book()?.getAttribute('data-book')).toBe(SOLO.name));
    expect(getPassport.mock.calls).toEqual([[{ mapId: 'map-1' }]]);
    await waitFor(() => expect(picker()?.value).toBe('map-1'));
    // Another map's passport is its own address
    fireEvent.change(picker(), { target: { value: 'map-2' } });
    await waitFor(() => expect(document.querySelector('[data-here]').getAttribute('data-here')).toBe('/maps/map-2/passport'));
    expect(JSON.parse(localStorage.getItem('mpv:lastMap'))).toEqual({ userId: 'user-1', mapId: 'map-2' });
  });

  // 16 Dec 2026, the user's wish: one map site wide
  it('remembers the map whose passport opens as the last map, never through a share link', async () => {
    localStorage.clear();
    getPassport.mockImplementation(({ mapId }) => Promise.resolve(named(mapId ?? 'map-2')));
    const { unmount } = openOwn('/maps/map-2/passport');
    await waitFor(() => expect(JSON.parse(localStorage.getItem('mpv:lastMap'))).toEqual({ userId: 'user-1', mapId: 'map-2' }));
    unmount();
    localStorage.clear();
    renderPage(<PassportPage />, { path: SHARED_PASSPORT_PAGE_URL, at: '/shared/ABCD-EFGH-JKMN/passport', auth: signedIn() });
    await waitFor(() => expect(book()).toBeTruthy());
    expect(localStorage.getItem('mpv:lastMap')).toBeNull();
  });

  it('opens a stamp’s photo in the viewer', async () => {
    getPassport.mockResolvedValue({ passport: passport() });
    openOwn();
    fireEvent.click(await screen.findByText('Open a stamp’s photo'));
    await waitFor(() => expect(document.querySelector('[data-photo-viewer="photo-1"]')).toBeTruthy());
  });

  it('through a share link: no switch, and no map list read', async () => {
    getPassport.mockResolvedValue({ passport: passport() });
    openShared();
    await waitFor(() => expect(book()).toBeTruthy());
    expect(document.querySelector('[data-passport-map-picker]')).toBeNull();
    expect(myMaps.load).not.toHaveBeenCalled();
  });

  it('through a share link: read only, back to the link', async () => {
    getPassport.mockResolvedValue({ passport: passport() });
    openShared();
    await waitFor(() => expect(book()).toBeTruthy());
    expect(getPassport).toHaveBeenCalledWith({ shareCode: 'ABCD-EFGH-JKMN' });
    expect(screen.getByText('Back to the map').getAttribute('href')).toBe('/shared/ABCD-EFGH-JKMN');
    // The scrapbook page is for signed-in people on the map, never through a share link
    expect(document.querySelector('[data-scrapbook-link]')).toBeNull();
  });

  // One passport per map, everyone in it (29 Nov 2026, the user's decision): no "Whose passport"
  it('a family’s map has the one passport, named after the map, with no way to pick one traveller’s', async () => {
    const travellers = [
      { id: 't1', name: 'Alex' },
      { id: 't2', name: 'Charlie' },
    ];
    getPassport.mockResolvedValue({ passport: passport({ map: { name: 'The Morgans', groupType: 'FAMILY' }, travellers }) });
    openOwn('/maps/map-1/passport?traveller=t2');
    await waitFor(() => expect(headings()).toEqual(['The Morgans']));
    expect(getPassport).toHaveBeenCalledWith({ mapId: 'map-1' });
    expect(document.querySelector('[role="group"]')).toBeNull();
    expect(screen.queryByText('Whose passport')).toBeNull();
    expect(document.querySelector('[data-travellers]').getAttribute('data-travellers')).toBe('t1:,t2:');
  });

  // 25 Nov 2026, the user's wish: a traveller's passport photo and signature
  describe('a traveller’s photo and signature', () => {
    const editable = () => passport({ map: { id: 'map-1', name: 'Our map', groupType: 'COUPLE', canEdit: true }, travellers: [{ id: 'trav-1', name: 'Charlie' }] });

    it('lets the map’s editors change them, saved into the book at once', async () => {
      getPassport.mockResolvedValue({ passport: editable() });
      openOwn();
      await waitFor(() => expect(book().getAttribute('data-edit')).toBe('on'));
      fireEvent.click(screen.getByText('Edit a photo'));
      await screen.findByText('Save it');
      expect(document.querySelector('[data-photo-dialog]').getAttribute('data-photo-dialog')).toBe('map-1:trav-1');
      fireEvent.click(screen.getByText('Close it'));
      expect(document.querySelector('[data-photo-dialog]')).toBeNull();
      fireEvent.click(screen.getByText('Edit a signature'));
      fireEvent.click(await screen.findByText('Sign it'));
      await waitFor(() => expect(book().getAttribute('data-travellers')).toBe('trav-1:M1 1L2 2'));
      expect(document.querySelector('[data-signature-dialog]')).toBeNull();
    });

    it('locks them for an unverified address', async () => {
      getPassport.mockResolvedValue({ passport: editable() });
      renderPage(<PassportPage />, { path: MAP_PASSPORT_PAGE_URL, at: '/maps/map-1/passport', auth: signedIn({ emailVerified: false }) });
      await waitFor(() => expect(book().getAttribute('data-edit')).toBe('locked'));
    });

    it('never through a share link, nor for a viewer', async () => {
      getPassport.mockResolvedValue({ passport: editable() });
      openShared();
      await waitFor(() => expect(book()).toBeTruthy());
      expect(book().getAttribute('data-edit')).toBe('off');
    });

    it('not for someone who only views the map', async () => {
      getPassport.mockResolvedValue({ passport: { ...editable(), map: { ...editable().map, canEdit: false } } });
      openOwn();
      await waitFor(() => expect(book()).toBeTruthy());
      expect(book().getAttribute('data-edit')).toBe('off');
    });
  });

  // 27 Nov 2026, the user's wish: "below the passport we should have a edit data container for
  // the peoples info"
  describe('the travellers’ details', () => {
    const editable = () => passport({ map: { id: 'map-1', name: 'Our map', groupType: 'COUPLE', canEdit: true }, travellers: [{ id: 'trav-1', name: 'Charlie' }] });
    const card = () => document.querySelector('[data-details-card]');

    it('are under the book for the map’s editors, every traveller, locked for an unverified address', async () => {
      getPassport.mockResolvedValue({ passport: editable() });
      const { unmount } = openOwn();
      await waitFor(() => expect(card()).toBeTruthy());
      expect(card().getAttribute('data-details-card')).toBe('map-1:trav-1');
      expect(card().getAttribute('data-locked')).toBe('false');
      // Below the book
      expect(book().compareDocumentPosition(card()) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
      unmount();
      renderPage(<PassportPage />, { path: MAP_PASSPORT_PAGE_URL, at: '/maps/map-1/passport', auth: signedIn({ emailVerified: false }) });
      await waitFor(() => expect(card()?.getAttribute('data-locked')).toBe('true'));
    });

    // 11 Dec 2026, the user's wish: the passport offers each only until it's there; then they're changed here
    it('open the photo and signature dialogs for each traveller', async () => {
      getPassport.mockResolvedValue({ passport: editable() });
      openOwn();
      await waitFor(() => expect(card()).toBeTruthy());
      fireEvent.click(screen.getByText('Details photo'));
      expect(document.querySelector('[data-photo-dialog="map-1:trav-1"]')).toBeTruthy();
      fireEvent.click(screen.getByText('Close it'));
      fireEvent.click(screen.getByText('Details signature'));
      expect(document.querySelector('[data-signature-dialog="trav-1"]')).toBeTruthy();
    });

    it('aren’t offered through a share link or to a viewer', async () => {
      getPassport.mockResolvedValue({ passport: editable() });
      const { unmount } = openShared();
      await waitFor(() => expect(book()).toBeTruthy());
      expect(card()).toBeNull();
      unmount();
      getPassport.mockResolvedValue({ passport: { ...editable(), map: { ...editable().map, canEdit: false } } });
      openOwn();
      await waitFor(() => expect(book()).toBeTruthy());
      expect(card()).toBeNull();
    });

    it('go into the book at once when saved, and a new birthplace reads the passport again', async () => {
      getPassport.mockResolvedValue({ passport: editable() });
      openOwn();
      await waitFor(() => expect(card()).toBeTruthy());
      fireEvent.click(screen.getByText('Save a name'));
      await waitFor(() => expect(book().getAttribute('data-traveller-names')).toBe('trav-1:Charles Reid'));
      expect(getPassport).toHaveBeenCalledTimes(1);
      fireEvent.click(screen.getByText('Save a birthplace'));
      await waitFor(() => expect(getPassport).toHaveBeenCalledTimes(2));
      expect(getPassport).toHaveBeenLastCalledWith({ mapId: 'map-1' });
    });
  });

  // 1 Jan 2027, the user's wish: "Add a pet to the passport"
  describe('pets', () => {
    const REX = { id: 'pet-rex', name: 'Rex', animal: 'DOG', photo: null };
    const editable = (over = {}) =>
      passport({ map: { id: 'map-1', name: 'Our map', groupType: 'COUPLE', canEdit: true }, travellers: [{ id: 'trav-1', name: 'Charlie' }], pets: [REX], ...over });
    const card = () => document.querySelector('[data-pets-card]');

    it('are under the travellers’ details for the map’s editors, locked for an unverified address', async () => {
      getPassport.mockResolvedValue({ passport: editable() });
      const { unmount } = openOwn();
      await waitFor(() => expect(card()).toBeTruthy());
      expect(card().getAttribute('data-pets-card')).toBe('map-1:pet-rex');
      expect(card().getAttribute('data-locked')).toBe('false');
      expect(book().getAttribute('data-pet-edit')).toBe('on');
      expect(document.querySelector('[data-details-card]').compareDocumentPosition(card()) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
      unmount();
      renderPage(<PassportPage />, { path: MAP_PASSPORT_PAGE_URL, at: '/maps/map-1/passport', auth: signedIn({ emailVerified: false }) });
      await waitFor(() => expect(card()?.getAttribute('data-locked')).toBe('true'));
      expect(book().getAttribute('data-pet-edit')).toBe('locked');
    });

    it('go into the book at once when the card saves them', async () => {
      getPassport.mockResolvedValue({ passport: editable() });
      openOwn();
      await waitFor(() => expect(card()).toBeTruthy());
      fireEvent.click(screen.getByText('Add Biscuit'));
      await waitFor(() => expect(book().getAttribute('data-pets')).toBe('pet-rex:,pet-new:'));
      expect(card().getAttribute('data-pets-card')).toBe('map-1:pet-rex,pet-new');
      expect(getPassport).toHaveBeenCalledTimes(1);
    });

    it('have their photo in the travellers’ photo dialog, from the book or the card, saved into the book', async () => {
      getPassport.mockResolvedValue({ passport: editable() });
      openOwn();
      await waitFor(() => expect(card()).toBeTruthy());
      fireEvent.click(screen.getByText('Edit a pet’s photo'));
      const dialog = await waitFor(() => {
        const found = document.querySelector('[data-photo-dialog="map-1:pet-rex"]');
        expect(found).toBeTruthy();
        return found;
      });
      expect(dialog.getAttribute('data-for-pet')).toBe('true');
      fireEvent.click(screen.getByText('Save it'));
      await waitFor(() => expect(book().getAttribute('data-pets')).toBe('pet-rex:MAP'));
      fireEvent.click(screen.getByText('Close it'));
      fireEvent.click(screen.getByText('Card pet photo'));
      expect(document.querySelector('[data-photo-dialog="map-1:pet-rex"]').getAttribute('data-for-pet')).toBe('true');
      // A traveller's is still a traveller's
      fireEvent.click(screen.getByText('Close it'));
      fireEvent.click(screen.getByText('Edit a photo'));
      expect(document.querySelector('[data-photo-dialog="map-1:trav-1"]').getAttribute('data-for-pet')).toBe('false');
    });

    it('show in the book for anyone, but are changed by nobody through a share link or who only views', async () => {
      getPassport.mockResolvedValue({ passport: editable() });
      const { unmount } = openShared();
      await waitFor(() => expect(book()).toBeTruthy());
      expect(book().getAttribute('data-pets')).toBe('pet-rex:');
      expect(book().getAttribute('data-pet-edit')).toBe('off');
      expect(card()).toBeNull();
      unmount();
      getPassport.mockResolvedValue({ passport: { ...editable(), map: { ...editable().map, canEdit: false } } });
      openOwn();
      await waitFor(() => expect(book()).toBeTruthy());
      expect(book().getAttribute('data-pet-edit')).toBe('off');
      expect(card()).toBeNull();
    });
  });

  // 26 Nov 2026, the user's wish: "add choosing passport colour, just the cover colour"
  describe('the cover’s colour', () => {
    const ownable = (over = {}) =>
      passport({ map: { id: 'map-1', name: 'Our map', groupType: 'COUPLE', plan: { id: 'FREE' }, passportColour: null, canChooseCover: true, ...over } });
    const swatch = (id) => document.querySelector(`[data-cover-colour="${id}"] input`);

    it('lets the owner choose it under the book, shown at once and saved on the map', async () => {
      getPassport.mockResolvedValue({ passport: ownable() });
      updateMap.mockResolvedValue({ map: {} });
      openOwn();
      await waitFor(() => expect(swatch('BURGUNDY').checked).toBe(true));
      // Its own card, never inside another (19 Dec 2026)
      const card = document.querySelector('[data-passport-cover-card]');
      expect(card.parentElement.hasAttribute('data-passport-content')).toBe(true);
      fireEvent.click(swatch('GREEN'));
      expect(book().getAttribute('data-cover')).toBe('GREEN');
      expect(updateMap).toHaveBeenCalledWith('map-1', { passportColour: 'GREEN' });
      await waitFor(() => expect(swatch('GREEN').disabled).toBe(false));
    });

    // 27 Nov 2026, the user's wish: "we need an option for silver or gold lettering"
    it('lets the owner choose the lettering too, apart from the colour', async () => {
      getPassport.mockResolvedValue({ passport: ownable({ passportColour: 'TAN' }) });
      updateMap.mockResolvedValue({ map: {} });
      openOwn();
      const letters = (id) => document.querySelector(`[data-cover-lettering="${id}"] input`);
      await waitFor(() => expect(letters('GOLD').checked).toBe(true));
      fireEvent.click(letters('SILVER'));
      expect(book().getAttribute('data-lettering')).toBe('SILVER');
      expect(book().getAttribute('data-cover')).toBe('TAN');
      expect(updateMap).toHaveBeenCalledWith('map-1', { passportLettering: 'SILVER' });
      await waitFor(() => expect(letters('SILVER').disabled).toBe(false));
    });

    it('puts it back, saying why, when it can’t be saved', async () => {
      getPassport.mockResolvedValue({ passport: ownable({ passportColour: 'TAN' }) });
      updateMap.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Offline.' }));
      openOwn();
      await waitFor(() => expect(book().getAttribute('data-cover')).toBe('TAN'));
      fireEvent.click(swatch('BLUE'));
      expect(await screen.findByRole('alert')).toBeTruthy();
      expect(screen.getByRole('alert').textContent).toBe('Offline.');
      expect(book().getAttribute('data-cover')).toBe('TAN');
    });

    it('isn’t offered to anyone else, nor through a share link', async () => {
      getPassport.mockResolvedValue({ passport: ownable({ canChooseCover: false }) });
      const { unmount } = openOwn();
      await waitFor(() => expect(book()).toBeTruthy());
      expect(document.querySelector('[data-cover-colour]')).toBeNull();
      unmount();
      getPassport.mockResolvedValue({ passport: ownable() });
      openShared();
      await waitFor(() => expect(book()).toBeTruthy());
      expect(document.querySelector('[data-cover-colour]')).toBeNull();
    });
  });

  it('says why a passport couldn’t be opened', async () => {
    getPassport.mockRejectedValue(status(404));
    const own = openOwn();
    expect(await screen.findByText('This map doesn’t exist, or it hasn’t been shared with you.')).toBeTruthy();
    expect(headings()).toEqual(['Passport']);
    own.unmount();
    const shared = openShared();
    expect(await screen.findByText('This link doesn’t work. It may have been reset, or sharing may have been turned off.')).toBeTruthy();
    shared.unmount();
    getPassport.mockRejectedValue(Object.assign(status(500), { friendlyMessage: 'Server trouble.' }));
    openOwn();
    expect(await screen.findByText('Server trouble.')).toBeTruthy();
  });
});
