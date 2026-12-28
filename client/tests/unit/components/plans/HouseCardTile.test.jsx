// Our own cards in a gallery's ad slot (26 Dec 2026, the user's wish: "showing a variety of
// things"): src/components/plans/HouseCardTile.jsx
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS } from '@/utils/plans/houseCards';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));

beforeEach(() => vi.clearAllMocks());

const draw = (cardKey, href, props = {}) =>
  render(
    <MemoryRouter>
      <HouseCardTile cardKey={cardKey} href={href} {...props} />
    </MemoryRouter>,
  );

describe('HouseCardTile', () => {
  it('is a link to its page in the same tab, named as ours, never an ad', () => {
    const { container } = draw('passport', '/maps/m1/passport');
    const link = container.querySelector('a[data-house-card="passport"]');
    expect(link.getAttribute('href')).toBe('/maps/m1/passport');
    expect(link.getAttribute('target')).toBeNull();
    expect(link.getAttribute('aria-label')).toBe('From My Planet View: Your passport. A stamp for every country. Open your passport');
    expect(link.textContent).toContain('Your passport');
    expect(link.textContent).toContain('A stamp for every country');
    expect(container.querySelector('[data-house-stamp]').textContent).toBe('Try it');
    expect(container.querySelector('[data-ad-stamp]')).toBeNull();
    expect(container.querySelector('img').dataset.temporaryPicture).toBe('true');
    fireEvent.click(link);
    expect(trackHouseCardChosen).toHaveBeenCalledWith('passport');
  });

  it('stamps each kind in its own shade, never the founding card’s red', () => {
    const stampOf = (key) => draw(key, '/x').container.querySelector('[data-house-stamp]');
    expect(stampOf('business').textContent).toBe('Business');
    expect(stampOf('business').className).toContain('border-poster-ink');
    expect(stampOf('firstClass').textContent).toBe('First Class');
    expect(stampOf('shopMug').className).toContain('border-poster-green');
    expect(stampOf('gift').textContent).toBe('Gift');
    expect(stampOf('dailyGame').className).toContain('border-poster-gold-dark');
    expect(stampOf('import').className).toContain('border-poster-brown');
    expect(stampOf('yearly').className).toContain('border-poster-orange');
    expect(stampOf('ownMap').className).toContain('border-poster-ink');
    for (const key of Object.keys(HOUSE_CARDS)) expect(stampOf(key).className).not.toContain('red');
  });

  it('asks someone signed out to make a free map, and says a deal in the currency shown', () => {
    const visitor = draw('passport', '/sign-up', { audience: 'visitor' }).container.querySelector('a');
    expect(visitor.getAttribute('href')).toBe('/sign-up');
    expect(visitor.getAttribute('aria-label')).toBe('From My Planet View: Your passport. A stamp for every country. Make your free map');
    const yearly = draw('yearly', '/pricing', { audience: 'member' }).container.querySelector('a');
    expect(yearly.textContent).toContain('About four months free');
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
  });
});
