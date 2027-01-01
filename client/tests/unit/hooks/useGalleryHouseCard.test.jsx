// useGalleryOffers' own cards (utils/plans/houseCards.js): a variety since 26 Dec 2026; in every
// slot no offer fills, for the owner and for the people a map is shared with, since 29 Dec 2026
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import useGalleryOffers from '@/hooks/useGalleryOffers';
import { UpgradeMapContext } from '@/hooks/useUpgradeDialog';
import { AuthContext } from '@/auth/AuthContext';
import { getOffers, offerClickUrl } from '@/api/offersApi';
import { getFoundingOffer } from '@/api/plansApi';
import { HOUSE_FILL_CARDS, forgetFoundingOffer, houseCardDay, houseCardFor, houseCardHref, houseCardsByKind } from '@/utils/plans/houseCards';
import { TRIED_PARTS_KEY } from '@/utils/plans/triedParts';

vi.mock('@/api/offersApi', () => ({ getOffers: vi.fn(), offerClickUrl: vi.fn() }));
vi.mock('@/api/plansApi', () => ({ getFoundingOffer: vi.fn() }));

const FOUNDING = { places: 250, left: 112, currency: 'USD', prices: { REGULAR: { MONTH: 599, YEAR: 4499 } } };
const AN_OFFER = { id: 'o1', kind: 'HOTELS', partner: 'Example', title: 'o1', countryCode: null, placements: ['GALLERY'], weight: 1 };

const asOwner = ({ children }) => (
  <AuthContext.Provider value={{ isAuthenticated: true }}>
    <UpgradeMapContext.Provider value={{ isOwner: true }}>{children}</UpgradeMapContext.Provider>
  </AuthContext.Provider>
);
const asMember = ({ children }) => (
  <AuthContext.Provider value={{ isAuthenticated: true }}>
    <UpgradeMapContext.Provider value={{ isOwner: false }}>{children}</UpgradeMapContext.Provider>
  </AuthContext.Provider>
);

// A gallery whose first card today is `key` for `audience`, worked out as the hook does (no parts tried)
function galleryShowing(key, { audience = 'owner', founding = FOUNDING, tried = new Set() } = {}) {
  for (let i = 0; i < 5000; i++) {
    const slotKey = `map:m${i}:FR`;
    if (houseCardFor({ audience, founding, tried, seed: `${slotKey}@${houseCardDay()}`, slot: 0 }) === key) return slotKey;
  }
  throw new Error(`no gallery shows ${key}`);
}

const allOf = (audience, founding = FOUNDING) => Object.values(houseCardsByKind({ audience, founding })).flat();

afterEach(() => vi.useRealTimers());

beforeEach(() => {
  vi.resetAllMocks();
  forgetFoundingOffer();
  localStorage.clear();
  // One day for the whole test, so the hook's day is the one worked out here
  vi.useFakeTimers({ toFake: ['Date'] });
  vi.setSystemTime(new Date(2026, 11, 29, 12));
  getOffers.mockResolvedValue([]);
  getFoundingOffer.mockResolvedValue({ founding: FOUNDING });
  offerClickUrl.mockReturnValue('/go/o1');
});

describe('useGalleryOffers: our own cards', () => {
  it('fills every slot of the owner’s gallery when no offer is live, the same all day', async () => {
    const slotKey = galleryShowing('founding');
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey, country: 'FR', plannedTrip: null, mapId: 'm1' }), { wrapper: asOwner });
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(result.current.every).toBe(12);
    expect(result.current.cardAt(0)).toEqual({ house: 'founding', founding: FOUNDING, audience: 'owner', href: '/pricing', placement: 'GALLERY' });
    for (let slot = 1; slot < 6; slot++) {
      const card = result.current.cardAt(slot);
      expect(allOf('owner')).toContain(card.house);
      expect(card).toEqual(result.current.cardAt(slot));
    }
  });

  it('sends a card for a part of the map to that map’s own page', async () => {
    const slotKey = galleryShowing('passport');
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey, plannedTrip: null, mapId: 'm1' }), { wrapper: asOwner });
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(result.current.cardAt(0)).toEqual({ house: 'passport', founding: FOUNDING, audience: 'owner', href: '/maps/m1/passport', placement: 'GALLERY' });
  });

  it('never offers a part already opened in this browser', async () => {
    const slotKey = galleryShowing('passport');
    localStorage.setItem(TRIED_PARTS_KEY, JSON.stringify(['passport']));
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey, plannedTrip: null, mapId: 'm1' }), { wrapper: asOwner });
    await waitFor(() => expect(result.current).not.toBeNull());
    for (let slot = 0; slot < 6; slot++) {
      const { house, href } = result.current.cardAt(slot);
      expect(house).not.toBe('passport');
      expect(href).toBe(houseCardHref(house, { mapId: 'm1', audience: 'owner' }));
    }
  });

  it('takes the owner flag from the page when it says so (the trip page)', async () => {
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey: 'trip:t1', plannedTrip: null, isOwner: true }));
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(result.current.cardAt(0).audience).toBe('owner');
  });

  it('waits for the founding places’ answer, so the card never changes once drawn', async () => {
    let answer;
    getFoundingOffer.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    const slotKey = galleryShowing('founding');
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey, plannedTrip: null }), { wrapper: asOwner });
    await waitFor(() => expect(getFoundingOffer).toHaveBeenCalled());
    expect(result.current).toBeNull();
    answer({ founding: FOUNDING });
    await waitFor(() => expect(result.current?.cardAt(0).house).toBe('founding'));
  });

  it('gives someone signed in on another person’s map the plans, deals and features, opening their own pages', async () => {
    const slotKey = galleryShowing('passport', { audience: 'member' });
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey, plannedTrip: null, mapId: 'm1' }), { wrapper: asMember });
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(result.current.cardAt(0)).toEqual({ house: 'passport', founding: FOUNDING, audience: 'member', href: '/passport', placement: 'GALLERY' });
    for (let slot = 1; slot < 6; slot++) expect(allOf('member')).toContain(result.current.cardAt(slot).house);
  });

  it('gives someone signed out (a share link) cards that open the sign-up page when they need an account', async () => {
    const slotKey = galleryShowing('trips', { audience: 'visitor' });
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey, plannedTrip: null, isOwner: false, mapId: 'm1' }));
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(result.current.cardAt(0)).toEqual({ house: 'trips', founding: FOUNDING, audience: 'visitor', href: '/sign-up', placement: 'GALLERY' });
    for (let slot = 1; slot < 6; slot++) expect(allOf('visitor')).toContain(result.current.cardAt(slot).house);
  });

  it('shows Business’s card in the founding one’s place once the places are gone', async () => {
    getFoundingOffer.mockResolvedValue({ founding: { ...FOUNDING, left: 0 } });
    const slotKey = galleryShowing('business', { audience: 'member', founding: null });
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey, plannedTrip: null }), { wrapper: asMember });
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(result.current.cardAt(0)).toEqual({ house: 'business', founding: null, audience: 'member', href: '/pricing', placement: 'GALLERY' });
  });

  it('gives a slot to a travel offer when one fits, else to our own card', async () => {
    getOffers.mockResolvedValue([AN_OFFER]);
    const gallery = renderHook(() => useGalleryOffers({ every: 12, slotKey: 'map:m1:FR', plannedTrip: null }), { wrapper: asOwner });
    await waitFor(() => expect(gallery.result.current).not.toBeNull());
    expect(gallery.result.current.cardAt(0).offer.id).toBe('o1');
    // The offer is for galleries only: the slideshow's end card is ours
    const show = renderHook(() => useGalleryOffers({ every: 12, slotKey: 's', placement: 'SLIDESHOW', plannedTrip: null }), { wrapper: asOwner });
    await waitFor(() => expect(show.result.current).not.toBeNull());
    expect(show.result.current.cardAt(0)).toMatchObject({ audience: 'owner', placement: 'SLIDESHOW' });
    expect(allOf('owner')).toContain(show.result.current.cardAt(0).house);
  });

  // 29 Dec 2026: a gallery whose slots are boxes (PhotoGrid's slotKind) shows only the cards drawn to fit any box
  it('deals only the cards drawn to fit a box when the gallery fills boxes (`fill`)', async () => {
    const seen = new Set();
    for (const [wrapper, audience] of [
      [asOwner, 'owner'],
      [asMember, 'member'],
      [undefined, 'visitor'],
    ]) {
      const { result, unmount } = renderHook(() => useGalleryOffers({ every: 12, slotKey: 'map:m1:FR', plannedTrip: null, mapId: 'm1', isOwner: audience === 'owner' ? undefined : false, fill: true }), { wrapper });
      await waitFor(() => expect(result.current).not.toBeNull());
      for (let slot = 0; slot < 12; slot++) {
        const card = result.current.cardAt(slot);
        expect(HOUSE_FILL_CARDS).toContain(card.house);
        expect(card.audience).toBe(audience);
        seen.add(card.house);
      }
      unmount();
    }
    // More than one card in turn, never only one
    expect(seen.size).toBeGreaterThan(2);
  });

  it('shows nothing, and asks for nothing, where there are no slots (someone paying)', async () => {
    const { result } = renderHook(() => useGalleryOffers({ every: null, slotKey: 'map:m1:FR', plannedTrip: null }), { wrapper: asOwner });
    await Promise.resolve();
    expect(result.current).toBeNull();
    expect(getOffers).not.toHaveBeenCalled();
    expect(getFoundingOffer).not.toHaveBeenCalled();
  });
});
