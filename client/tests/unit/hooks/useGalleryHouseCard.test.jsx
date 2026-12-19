// useGalleryOffers' own card while no travel offer is live (utils/plans/houseCards.js)
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import useGalleryOffers from '@/hooks/useGalleryOffers';
import { UpgradeMapContext } from '@/hooks/useUpgradeDialog';
import { getOffers, offerClickUrl } from '@/api/offersApi';
import { getFoundingOffer } from '@/api/plansApi';
import { forgetFoundingOffer } from '@/utils/plans/houseCards';

vi.mock('@/api/offersApi', () => ({ getOffers: vi.fn(), offerClickUrl: vi.fn() }));
vi.mock('@/api/plansApi', () => ({ getFoundingOffer: vi.fn() }));

const FOUNDING = { places: 250, left: 112, currency: 'USD', prices: { REGULAR: { MONTH: 599, YEAR: 4499 } } };
const AN_OFFER = { id: 'o1', kind: 'HOTELS', partner: 'Example', title: 'o1', countryCode: null, placements: ['GALLERY'], weight: 1 };

const asOwner = ({ children }) => <UpgradeMapContext.Provider value={{ isOwner: true }}>{children}</UpgradeMapContext.Provider>;

beforeEach(() => {
  vi.resetAllMocks();
  forgetFoundingOffer();
  getOffers.mockResolvedValue([]);
  getFoundingOffer.mockResolvedValue({ founding: FOUNDING });
  offerClickUrl.mockReturnValue('/go/o1');
});

describe('useGalleryOffers: our own card', () => {
  it('puts the founding card in the first slot of the owner’s gallery when no offer is live', async () => {
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey: 'map:m1:FR', country: 'FR', plannedTrip: null }), { wrapper: asOwner });
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(result.current.every).toBe(12);
    expect(result.current.cardAt(0)).toEqual({ house: 'founding', founding: FOUNDING, placement: 'GALLERY' });
    // Once a gallery
    expect(result.current.cardAt(1)).toBeNull();
  });

  it('takes the owner flag from the page when it says so (the trip page)', async () => {
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey: 'trip:t1', plannedTrip: null, isOwner: true }));
    await waitFor(() => expect(result.current).not.toBeNull());
    expect(result.current.cardAt(0).house).toBe('founding');
  });

  it('shows none to anyone but the owner, and never asks for the count for them', async () => {
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey: 'map:m1:FR', plannedTrip: null }));
    await waitFor(() => expect(getOffers).toHaveBeenCalled());
    expect(result.current).toBeNull();
    expect(getFoundingOffer).not.toHaveBeenCalled();
  });

  it('shows none once the places are gone', async () => {
    getFoundingOffer.mockResolvedValue({ founding: { ...FOUNDING, left: 0 } });
    const { result } = renderHook(() => useGalleryOffers({ every: 12, slotKey: 'map:m1:FR', plannedTrip: null }), { wrapper: asOwner });
    await waitFor(() => expect(getFoundingOffer).toHaveBeenCalled());
    expect(result.current).toBeNull();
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
