// Our own cards in the galleries' ad slots while no travel offer is live (19 Dec 2026, the
// user's choice): src/utils/plans/houseCards.js
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { FOUNDING_CARD_PICTURE, HOUSE_CARD_SLOT, forgetFoundingOffer, foundingCardWords, houseCardFor, loadFoundingOffer } from '@/utils/plans/houseCards';
import { getFoundingOffer } from '@/api/plansApi';

vi.mock('@/api/plansApi', () => ({ getFoundingOffer: vi.fn() }));

const FOUNDING = { places: 250, left: 112, currency: 'USD', prices: { REGULAR: { MONTH: 599, YEAR: 4499 }, PREMIUM: { MONTH: 749, YEAR: 5999 } } };
const OWNER = { every: 12, placement: 'GALLERY', isOwner: true, offersLive: false, founding: FOUNDING };

beforeEach(() => {
  vi.resetAllMocks();
  forgetFoundingOffer();
});

describe('houseCardFor', () => {
  it('gives the map’s owner the founding card in a photo gallery while places are left', () => {
    expect(houseCardFor(OWNER)).toBe('founding');
    expect(HOUSE_CARD_SLOT).toBe(0);
  });

  it('gives none to anyone else, a paying viewer, a slideshow, or once a travel offer is live', () => {
    expect(houseCardFor({ ...OWNER, isOwner: false })).toBeNull();
    expect(houseCardFor({ ...OWNER, every: null })).toBeNull();
    expect(houseCardFor({ ...OWNER, placement: 'SLIDESHOW' })).toBeNull();
    expect(houseCardFor({ ...OWNER, offersLive: true })).toBeNull();
  });

  it('gives none once the places are gone, or while the offer is off or unknown', () => {
    expect(houseCardFor({ ...OWNER, founding: { ...FOUNDING, left: 0 } })).toBeNull();
    expect(houseCardFor({ ...OWNER, founding: null })).toBeNull();
  });
});

describe('foundingCardWords', () => {
  it('names Business’s founding price in the currency shown, and the places left', () => {
    expect(foundingCardWords(FOUNDING, 'USD')).toEqual({
      title: 'Founding members’ price',
      price: 'Business $5.99 a month',
      left: '112 of 250 places left',
      label: 'From My Planet View: the founding members’ price, Business for $5.99 a month, 112 of 250 places left. See the plans',
    });
    // Another currency than the offer's: from the price table
    expect(foundingCardWords(FOUNDING, 'GBP').price).toBe('Business £4.49 a month');
  });
});

describe('loadFoundingOffer', () => {
  it('asks once a visit, and again after a failure', async () => {
    getFoundingOffer.mockRejectedValueOnce(new Error('offline'));
    expect(await loadFoundingOffer()).toBeNull();
    getFoundingOffer.mockResolvedValue({ founding: FOUNDING });
    expect(await loadFoundingOffer()).toEqual(FOUNDING);
    expect(await loadFoundingOffer()).toEqual(FOUNDING);
    expect(getFoundingOffer).toHaveBeenCalledTimes(2);
  });
});

describe('the founding card’s picture', () => {
  it('is a stand-in until the site’s own pictures are taken (docs/design/SITE-PICTURES.md)', () => {
    expect(FOUNDING_CARD_PICTURE.temporary).toBe(true);
    expect(FOUNDING_CARD_PICTURE.webp).toMatch(/founding-temp-480\.webp/);
    expect(FOUNDING_CARD_PICTURE.avif).toMatch(/founding-temp-480\.avif/);
  });
});
