import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import YearRecapDialog from '@/components/recap/YearRecapDialog';
import { loadYearRecap } from '@/utils/recap/recap';
import { drawShareCard } from '@/utils/shareCard/drawShareCard';
import { drawTicketCard } from '@/utils/shareCard/ticketCards';
import useGalleryOffers from '@/hooks/useGalleryOffers';
import { AuthContext } from '@/auth/AuthContext';
import { UpgradeDialogContext } from '@/hooks/useUpgradeDialog';

// The year in travel's advert slide with the slideshow's own advert in it (SlideshowOffer, not a
// stand-in), so its layout in the slide is what's checked (2 Jan 2027, the browser test run's
// finding 28: a travel offer sat in the top left, "No ads with Business" floating far below it;
// then the user's "do 2": the advert in the gold-edged box the other slides draw in)
vi.mock('@/utils/recap/recap', async (importOriginal) => ({ ...(await importOriginal()), loadYearRecap: vi.fn(), loadRangeRecap: vi.fn() }));
vi.mock('@/utils/shareCard/drawShareCard', () => ({ drawShareCard: vi.fn() }));
vi.mock('@/utils/shareCard/ticketCards', async (importOriginal) => ({ ...(await importOriginal()), drawTicketCard: vi.fn() }));
vi.mock('@/utils/recap/recapStories', () => ({ drawRecapStories: vi.fn() }));
vi.mock('@/hooks/useGalleryOffers', () => ({ default: vi.fn(() => null) }));
vi.mock('@/components/map/lazyMapPanels', () => ({ Slideshow: () => null }));
vi.mock('@/components/offers/OfferBrochure', () => ({ default: ({ offer, href }) => <a data-brochure href={href}>{offer.title}</a> }));
vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({ ...(await importOriginal()), trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));
// The shop's cards: no catalogue and no sample picture asked for
vi.mock('@/hooks/useShopCatalogue', () => ({ default: () => ({ catalogue: null }), catalogueProduct: () => null }));
vi.mock('@/hooks/useShopSample', () => ({ default: () => null }));

const MAP = { id: 'map-1', name: 'Charlie & Alex’s travels', splitUk: false };
const RECAP = {
  year: 2025,
  years: [2025],
  places: ['FR', 'IT'],
  countries: 2,
  continents: 1,
  specialPlaces: 0,
  newCountries: ['IT'],
  photos: 4,
  videos: 0,
  topCountries: [{ countryCode: 'FR', photos: 3 }],
  highlights: [{ id: 'p1', countryCode: 'FR', thumbUrl: 'https://img.example/p1.webp' }],
  stamps: { count: 3, landmarks: [{ id: 'l1', name: 'Eiffel Tower', countryCode: 'FR' }] },
  trips: [{ id: 't1', title: 'Italian summer', startDate: '2025-07-01', endDate: '2025-07-14' }],
  moments: 1,
};
const OFFER = { offer: { title: 'Hotels in Rome' }, href: '/go/1', placement: 'SLIDESHOW' };
const HOUSE = { house: 'gift', founding: null, audience: 'owner', href: '/gifts', placement: 'SLIDESHOW' };

const stage = () => document.querySelector('[aria-roledescription="slide"]');

// Opens the year with our advert, signed in (so "No ads with Business" shows), on the advert's slide
async function openOnAdvert(card) {
  useGalleryOffers.mockReturnValue({ every: 12, cardAt: () => card });
  loadYearRecap.mockResolvedValue(RECAP);
  render(
    <MemoryRouter>
      <AuthContext.Provider value={{ user: { id: 'u1' }, isAuthenticated: true }}>
        <UpgradeDialogContext.Provider value={vi.fn()}>
          <YearRecapDialog map={MAP} year={2025} adEvery={12} onClose={vi.fn()} />
        </UpgradeDialogContext.Provider>
      </AuthContext.Provider>
    </MemoryRouter>,
  );
  await waitFor(() => expect(stage()).toBeTruthy());
  for (let i = 0; i < 10 && stage().getAttribute('data-recap-slide-kind') !== 'advert'; i++) fireEvent.click(screen.getByText('Next'));
  expect(stage().getAttribute('data-recap-slide-kind')).toBe('advert');
}

beforeEach(() => {
  vi.clearAllMocks();
  drawTicketCard.mockReturnValue(new Promise(() => {}));
  drawShareCard.mockReturnValue(new Promise(() => {}));
});

describe('YearRecapDialog’s advert slide', () => {
  it('has a travel offer in the middle of the slide, “No ads with Business” just under it, as in the slideshow', async () => {
    await openOnAdvert(OFFER);
    // The slide takes the stage's room in the box every slide draws in, the gold-edged paper on a
    // desktop (2 Jan 2027, the user's "do 2"), the advert's own box filling it
    expect(stage().className.split(' ')).toEqual(
      expect.arrayContaining(['grid', 'min-h-0', 'grid-rows-[minmax(0,1fr)]', 'lg:paper-aged', 'lg:rounded-2xl', 'lg:border-2', 'lg:border-poster-brown', 'lg:p-6']),
    );
    const box = stage().querySelector('[data-recap-advert]');
    expect(box.parentElement).toBe(stage());
    expect(box.className.split(' ')).toEqual(expect.arrayContaining(['grid', 'min-h-0', 'place-items-center-safe', '[contain:size]']));
    // The brochure and its link together in one small grid, the link next, centred under it
    const offer = box.querySelector('[data-slideshow-offer]');
    expect(offer.parentElement).toBe(box);
    expect(offer.firstElementChild.hasAttribute('data-brochure')).toBe(true);
    const noAds = offer.querySelector('[data-no-ads]');
    expect(noAds.textContent).toBe('No ads with Business');
    expect(noAds.previousElementSibling).toBe(offer.firstElementChild);
    expect(noAds.className).toContain('justify-self-center');
    // The link inside the slide's box, with the brochure, never outside it
    expect(stage().contains(noAds)).toBe(true);
    // Nothing stretches the pair to the slide's height, which left the link floating at its foot
    expect(offer.className).not.toMatch(/\bself-stretch\b|\bh-full\b|\bsize-full\b/);
    // Not counted as one of the year's slides
    expect(stage().getAttribute('aria-label')).toBe('Advert');
  });

  it('has our own card filling the slide’s box', async () => {
    await openOnAdvert(HOUSE);
    expect(stage().className.split(' ')).toEqual(expect.arrayContaining(['lg:paper-aged', 'lg:border-2', 'lg:border-poster-brown', 'lg:p-6']));
    const box = stage().querySelector('[data-recap-advert]');
    expect(box.parentElement).toBe(stage());
    const house = box.querySelector('[data-slideshow-house-card]');
    expect(house.parentElement).toBe(box);
    // Filling its box both ways, whatever the box centres
    expect(house.className.split(' ')).toEqual(expect.arrayContaining(['grid', 'size-full', 'min-h-0', 'self-stretch', 'justify-self-stretch']));
    expect(house.querySelector('a[data-house-card="gift"]')).toBeTruthy();
    // Our own card has no "No ads with Business" under it
    expect(box.querySelector('[data-no-ads]')).toBeNull();
  });
});
