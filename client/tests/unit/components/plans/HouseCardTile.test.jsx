// Our own cards in a gallery's ad slot (26 Dec 2026, the user's wish: "showing a variety of
// things"; each drawn its own way since 29 Dec 2026): src/components/plans/HouseCardTile.jsx
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { AuthContext } from '@/auth/AuthContext';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS, HOUSE_FILL_CARDS } from '@/utils/plans/houseCards';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));
// The shop's cards: no catalogue and no sample picture asked for
vi.mock('@/hooks/useShopCatalogue', () => ({ default: () => ({ catalogue: null }), catalogueProduct: () => null }));
vi.mock('@/hooks/useShopSample', () => ({ default: () => null }));

beforeEach(() => vi.clearAllMocks());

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
    expect(linkOf('business').getAttribute('data-house-look')).toBe('cream');
    expect(linkOf('firstClass').getAttribute('data-house-look')).toBe('admit');
    expect(linkOf('yearly').getAttribute('data-house-look')).toBe('cream');
    expect(linkOf('trial').getAttribute('data-house-look')).toBe('admit');
    expect(linkOf('gift').getAttribute('data-house-look')).toBe('navy');
    for (const key of ['shopMug', 'dailyGame', 'import', 'ownMap']) {
      const banner = linkOf(key);
      expect(banner.hasAttribute('data-house-look')).toBe(false);
      expect(banner.querySelector('[data-house-picture]')).not.toBeNull();
    }
    // `look`: the first version, the navy banner, where a card has others
    expect(linkOf('business', { look: 'navy' }).hasAttribute('data-house-look')).toBe(false);
  });

  // 29 Dec 2026, the user's wish: every advert fits "every container size"
  it('fills its box with the ticket for each card drawn to fit one', () => {
    for (const key of HOUSE_FILL_CARDS.filter((card) => card !== 'founding')) {
      const link = linkOf(key, { fill: true });
      expect(link.className).toContain('house-fill');
      expect(link.className).toContain('size-full');
    }
    // A card with no ticket keeps its own look
    expect(linkOf('shopMug', { fill: true }).className).not.toContain('house-fill');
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
