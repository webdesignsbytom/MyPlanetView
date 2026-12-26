// useGalleryOffers' own card while no travel offer is live (utils/plans/houseCards.js; a variety
// of them since 26 Dec 2026)
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import useGalleryOffers from '@/hooks/useGalleryOffers';
import { UpgradeMapContext } from '@/hooks/useUpgradeDialog';
import { getOffers, offerClickUrl } from '@/api/offersApi';
import { getFoundingOffer } from '@/api/plansApi';
import { HOUSE_CARDS, forgetFoundingOffer, houseCardDay, houseCardFor, houseCardHref } from '@/utils/plans/houseCards';
import { TRIED_PARTS_KEY } from '@/utils/plans/triedParts';

vi.mock('@/api/offersApi', () => ({ getOffers: vi.fn(), offerClickUrl: vi.fn() }));
vi.mock('@/api/plansApi', () => ({ getFoundingOffer: vi.fn() }));

const FOUNDING = { places: 250, left: 112, currency: 'USD', prices: { REGULAR: { MONTH: 599, YEAR: 4499 } } };
const AN_OFFER = { id: 'o1', kind: 'HOTELS', partner: 'Example', title: 'o1', countryCode: null, placements: ['GALLERY'], weight: 1 };

const asOwner = ({ children }) => <UpgradeMapContext.Provider value={{ isOwner: true }}>{children}</UpgradeMapContext.Provider>;

// A gallery whose card today is `key`, worked out as the hook does (no parts tried)
function galleryShowing(key, { founding = FOUNDING, tried = new Set() } = {}) {
  for (let i = 0; i < 5000; i++) {
    const slotKey = `map:m${i}:FR`;
    if (houseCardFor({ every: 12, placement: 'GALLERY', isOwner: true, offersLive: false, founding, tried, seed: `${slotKey}@${houseCardDay()}` }) === key) return slotKey;
  }
  throw new Error(`no gallery shows ${key}`);
}

afterEach(() => vi.useRealTimers());

beforeEach(() => {
  vi.resetAllMocks();
  forgetFoundingOffer();
  localStorage.clear();
  // One day for the whole test, so the hook's day is the one worked out here
  vi.useFakeTimers({ toFake: ['Date'] });
  vi.setSystemTime(new Date(2026, 11, 26, 12));
  getOffers.mockResolvedValue([]);
  getFoundingOffer.mockResolvedValue({ founding: FOUNDING });
  offerClickUrl.mockReturnValue('/go/o1');
});

describe('useGalleryOffers: our own card', () => {
  it('puts one of our own cards in the first slot of the owner’s gallery when no offer is live, the same all day', async () => {
    const slotKey = galleryShowing('founding');
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey, country: 'FR', plannedTrip: null, mapId: 'm1' }), { wrapper: asOwner });
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(result.current.every).toBe(12);
    expect(result.current.cardAt(0)).toEqual({ house: 'founding', founding: FOUNDING, href: '/pricing', placement: 'GALLERY' });
    // Once a gallery
    expect(result.current.cardAt(1)).toBeNull();
  });

  it('sends a card for a part of the map to that map’s own page', async () => {
    const slotKey = galleryShowing('passport');
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey, plannedTrip: null, mapId: 'm1' }), { wrapper: asOwner });
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(result.current.cardAt(0)).toEqual({ house: 'passport', founding: FOUNDING, href: '/maps/m1/passport', placement: 'GALLERY' });
  });

  it('never offers a part already opened in this browser', async () => {
    const slotKey = galleryShowing('passport');
    localStorage.setItem(TRIED_PARTS_KEY, JSON.stringify(['passport']));
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey, plannedTrip: null, mapId: 'm1' }), { wrapper: asOwner });
    await waitFor(() => expect(result.current).not.toBeNull());
    const { house, href } = result.current.cardAt(0);
    expect(house).not.toBe('passport');
    expect(href).toBe(houseCardHref(house, 'm1'));
  });

  it('takes the owner flag from the page when it says so (the trip page)', async () => {
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey: 'trip:t1', plannedTrip: null, isOwner: true }));
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(['founding', ...Object.keys(HOUSE_CARDS)]).toContain(result.current.cardAt(0).house);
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

  it('shows none to anyone but the owner, and never asks for the count for them', async () => {
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey: 'map:m1:FR', plannedTrip: null }));
    await waitFor(() => expect(getOffers).toHaveBeenCalled());
    expect(result.current).toBeNull();
    expect(getFoundingOffer).not.toHaveBeenCalled();
  });

  it('shows Business’s card in the founding one’s place once the places are gone', async () => {
    getFoundingOffer.mockResolvedValue({ founding: { ...FOUNDING, left: 0 } });
    const slotKey = galleryShowing('business', { founding: null });
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey, plannedTrip: null }), { wrapper: asOwner });
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(result.current.cardAt(0)).toEqual({ house: 'business', founding: null, href: '/pricing', placement: 'GALLERY' });
  });

  it('gives the slots to the travel offers once any is live', async () => {
    getOffers.mockResolvedValue([AN_OFFER]);
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey: 'map:m1:FR', plannedTrip: null }), { wrapper: asOwner });
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(result.current.cardAt(0).offer.id).toBe('o1');
    expect(getFoundingOffer).not.toHaveBeenCalled();
  });

  it('never in a slideshow', async () => {
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey: 's', placement: 'SLIDESHOW', plannedTrip: null }), { wrapper: asOwner });
    await waitFor(() => expect(getOffers).toHaveBeenCalled());
    expect(result.current).toBeNull();
  });
});
