// The founding members' card in a gallery's ad slot: src/components/plans/FoundingCardTile.jsx
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import FoundingCardTile from '@/components/plans/FoundingCardTile';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));

const FOUNDING = { places: 250, left: 112, currency: 'USD', prices: { REGULAR: { MONTH: 599, YEAR: 4499 }, PREMIUM: { MONTH: 749, YEAR: 5999 } } };

beforeEach(() => vi.clearAllMocks());

const draw = (props = {}) =>
  render(
    <MemoryRouter>
      <FoundingCardTile founding={FOUNDING} {...props} />
    </MemoryRouter>,
  );

describe('FoundingCardTile', () => {
  it('is a link to the Pricing page, named as ours, never an ad, in the currency shown', () => {
    const { container } = draw();
    const link = container.querySelector('a[data-house-card="founding"]');
    expect(link.getAttribute('href')).toBe('/pricing');
    expect(link.getAttribute('target')).toBeNull();
    expect(link.getAttribute('rel')).toBeNull();
    // The unit tests pick pounds (setup.js)
    expect(link.getAttribute('aria-label')).toBe(
      'From My Planet View: Founding members’ price. Business for £4.49 a month, yours for as long as you keep paying. 112 of 250 places left. Upgrade now',
    );
    expect(link.querySelector('[data-house-hook]').textContent).toBe('Founding members’ price');
    expect(link.textContent).toContain('112 of 250 places left');
    expect(container.querySelector('[data-ad-stamp]')).toBeNull();
    fireEvent.click(link);
    expect(trackHouseCardChosen).toHaveBeenCalledWith('founding');
  });

  it('is the navy ticket, the navy banner as its first version, and fills its box when asked', () => {
    expect(draw().container.querySelector('a').getAttribute('data-house-look')).toBe('navy');
    expect(draw({ look: 'navy' }).container.querySelector('a [data-house-picture]')).not.toBeNull();
    const filled = draw({ fill: true }).container.querySelector('a');
    expect(filled.className).toContain('house-fill');
  });

  it('asks someone signed out to sign up with Business chosen', () => {
    expect(draw({ audience: 'visitor' }).container.querySelector('a').getAttribute('href')).toBe('/sign-up?plan=business');
  });
});
