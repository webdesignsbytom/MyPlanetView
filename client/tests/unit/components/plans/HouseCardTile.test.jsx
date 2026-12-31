// Our own cards in a gallery's ad slot (26 Dec 2026, the user's wish: "showing a variety of
// things"; each drawn its own way since 29 Dec 2026): src/components/plans/HouseCardTile.jsx
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { AuthContext } from '@/auth/AuthContext';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS, HOUSE_FILL_CARDS } from '@/utils/plans/houseCards';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));
// The shop's cards: no catalogue (unless a test gives one) and no sample picture asked for
const shop = vi.hoisted(() => ({ catalogue: null }));
vi.mock('@/hooks/useShopCatalogue', () => ({
  default: () => ({ catalogue: shop.catalogue }),
  catalogueProduct: (catalogue, key) => catalogue?.products?.find((product) => product.key === key) ?? null,
}));
vi.mock('@/hooks/useShopSample', () => ({ default: () => null }));

beforeEach(() => {
  vi.clearAllMocks();
  shop.catalogue = null;
});

const draw = (cardKey, href, props = {}) =>
  render(
    <AuthContext.Provider value={{ user: null }}>
      <MemoryRouter>
        <HouseCardTile cardKey={cardKey} href={href} {...props} />
      </MemoryRouter>
    </AuthContext.Provider>,
  );
const linkOf = (key, props) => draw(key, '/x', props).container.querySelector(`a[data-house-card="${key}"]`);

describe('HouseCardTile', () => {
  it('is a link to its page in the same tab, named as ours, never an ad', () => {
    const { container } = draw('passport', '/maps/m1/passport');
    const link = container.querySelector('a[data-house-card="passport"]');
    expect(link.getAttribute('href')).toBe('/maps/m1/passport');
    expect(link.getAttribute('target')).toBeNull();
    expect(link.getAttribute('aria-label')).toBe(
      'From My Planet View: A passport stamp for every country. Your map fills a passport with a stamp for each place you’ve been. Open your passport',
    );
    expect(link.querySelector('[data-house-hook]').textContent).toBe('A passport stamp for every country');
    expect(link.querySelector('[data-house-cta]').textContent).toContain('Open your passport');
    expect(container.querySelector('[data-ad-stamp]')).toBeNull();
    fireEvent.click(link);
    expect(trackHouseCardChosen).toHaveBeenCalledWith('passport');
  });

  it('draws each card its own way: the passport as a passport page, the plans and deals as tickets, the rest as the navy banner', () => {
    expect(linkOf('passport').getAttribute('data-house-look')).toBe('passport');
    // Business and First Class the same "Admit one" ticket (the user, 31 Dec 2026: "unify the styles to be like these")
    expect(linkOf('business').getAttribute('data-house-look')).toBe('admit');
    expect(linkOf('firstClass').getAttribute('data-house-look')).toBe('admit');
    expect(linkOf('yearly').getAttribute('data-house-look')).toBe('cream');
    expect(linkOf('trial').getAttribute('data-house-look')).toBe('admit');
    expect(linkOf('gift').getAttribute('data-house-look')).toBe('navy');
    for (const key of ['shopMug', 'dailyGame', 'trips', 'ownMap']) {
      const banner = linkOf(key);
      expect(banner.hasAttribute('data-house-look')).toBe(false);
      expect(banner.querySelector('[data-house-picture]')).not.toBeNull();
    }
    // `look`: the first version, the navy banner, where a card has others
    expect(linkOf('business', { look: 'navy' }).hasAttribute('data-house-look')).toBe(false);
  });

  // 29 Dec 2026, the user's wish: every advert fits "every container size"
  it('fills its box with the ticket for each card drawn to fit one', () => {
    for (const key of HOUSE_FILL_CARDS.filter((card) => card !== 'founding' && HOUSE_CARDS[card].ticket && !HOUSE_CARDS[card].passportPage)) {
      const link = linkOf(key, { fill: true });
      expect(link.className).toContain('house-fill');
      expect(link.className).toContain('size-full');
    }
    // A feature's card is drawn in the feature's own look, not a ticket
    expect(linkOf('dailyGame', { fill: true }).className).not.toContain('house-fill');
  });

  // 31 Dec 2026, the user: "i cant have every set the same"
  it('fills its box with each feature\'s own look', () => {
    const looks = { dailyGame: 'game-fill', challenges: 'challenge-fill', passport: 'passport-fill', bucketList: 'house-bucket', trips: 'house-spread', ownMap: 'house-spread' };
    for (const [key, look] of Object.entries(looks)) expect(linkOf(key, { fill: true }).className).toContain(look);
    // The trips' and the map's first versions, kept for /dev/house-cards (`look` 'first')
    expect(linkOf('trips', { fill: true, look: 'first' }).className).toContain('trip-fill');
    expect(linkOf('ownMap', { fill: true, look: 'first' }).className).toContain('own-map-fill');
    // Not filling a box, each keeps its own look
    expect(linkOf('challenges').className).not.toContain('challenge-fill');
  });

  // 31 Dec 2026, the user's wish: the shop's adverts fit every box, as the gift's
  it('fills its box with a shop card\'s ticket: its product drawn, its points, its price the catalogue\'s lowest', async () => {
    shop.catalogue = { currency: 'gbp', products: [{ key: 'poster', variants: [{ pricePence: 1499 }, { pricePence: 1199 }, { pricePence: 999, available: false }] }] };
    const link = linkOf('shopPoster', { fill: true });
    expect(link.className).toContain('house-fill');
    expect(link.getAttribute('data-house-look')).toBe('cream');
    expect(link.getAttribute('href')).toBe('/x');
    expect(link.querySelector('[data-house-hook]').textContent).toBe(HOUSE_CARDS.shopPoster.hook);
    expect(link.querySelector('[data-fill-cta]').textContent).toContain('Shop posters');
    expect(link.querySelector('[data-fill-points]').textContent).toContain(HOUSE_CARDS.shopPoster.points[0]);
    await waitFor(() => expect(link.querySelector('[data-house-price]')?.textContent).toBe('From£11.99'));
  });

  it('shows a shop card\'s ticket with no price until the catalogue is in', () => {
    const link = linkOf('shopCanvas', { fill: true });
    expect(link.className).toContain('house-fill');
    expect(link.querySelector('[data-house-price]')).toBeNull();
  });

  // 31 Dec 2026, the user: "can you remove the white squares behind the products in the shop adverts?"
  it('draws a shop card\'s product with nothing round it: no white frame, its photo with the white taken out', () => {
    for (const [key, product, cutout] of [['shopFramed', 'framed-poster', 'cutout-framed-black'], ['shopCanvas', 'canvas', 'cutout-canvas'], ['shopMug', 'mug', 'cutout-mug']]) {
      const photo = linkOf(key).querySelector(`[data-house-product="${product}"]`);
      expect(photo.className).not.toContain('border');
      expect(photo.className).not.toContain('shadow-lift');
      expect(photo.querySelector('img').getAttribute('src')).toContain(cutout);
      expect(photo.querySelector('img').className).not.toContain('mix-blend-multiply');
    }
  });

  it('keeps a shop card\'s navy banner where it isn\'t filling a box', () => {
    for (const key of ['shopPoster', 'shopFramed', 'shopCanvas', 'shopMug', 'shopPostcard']) {
      const banner = linkOf(key);
      expect(banner.className).not.toContain('house-fill');
      expect(banner.hasAttribute('data-house-look')).toBe(false);
    }
  });

  it('asks someone signed out to make a free map, and says a deal in the currency shown', () => {
    const visitor = draw('passport', '/sign-up', { audience: 'visitor' }).container.querySelector('a');
    expect(visitor.getAttribute('href')).toBe('/sign-up');
    expect(visitor.getAttribute('aria-label')).toMatch(/Make your free map$/);
    const yearly = draw('yearly', '/pricing', { audience: 'member' }).container.querySelector('a');
    expect(yearly.textContent).toContain('About four months free');
    // The unit tests pick pounds (setup.js)
    expect(yearly.textContent).toContain('£');
  });

  it('calls `onOpen` as it’s pressed (a slideshow closes first)', () => {
    const onOpen = vi.fn();
    const { container } = draw('shopPoster', '/shop/poster', { onOpen });
    fireEvent.click(container.querySelector('a'));
    expect(onOpen).toHaveBeenCalledTimes(1);
    expect(trackHouseCardChosen).toHaveBeenCalledWith('shopPoster');
  });

  it('draws nothing for a card it doesn’t know', () => {
    const { container } = draw('nonsense', '/x');
    expect(container.querySelector('a')).toBeNull();
    expect(Object.keys(HOUSE_CARDS)).not.toContain('nonsense');
  });
});
