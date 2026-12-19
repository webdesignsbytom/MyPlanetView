// The founding members' card in a gallery's ad slot: src/components/plans/FoundingCardTile.jsx
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import FoundingCardTile from '@/components/plans/FoundingCardTile';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));

const FOUNDING = { places: 250, left: 112, currency: 'USD', prices: { REGULAR: { MONTH: 599, YEAR: 4499 }, PREMIUM: { MONTH: 749, YEAR: 5999 } } };

beforeEach(() => vi.clearAllMocks());

describe('FoundingCardTile', () => {
  it('is a link to the Pricing page, named as ours, never an ad, in the currency shown', () => {
    const { container } = render(
      <MemoryRouter>
        <FoundingCardTile founding={FOUNDING} />
      </MemoryRouter>,
    );
    const link = container.querySelector('a[data-house-card="founding"]');
    expect(link.getAttribute('href')).toBe('/pricing');
    expect(link.getAttribute('target')).toBeNull();
    expect(link.getAttribute('rel')).toBeNull();
    // The unit tests pick pounds (setup.js)
    expect(link.getAttribute('aria-label')).toBe(
      'From My Planet View: the founding members’ price, Business for £4.49 a month, 112 of 250 places left. See the plans',
    );
    expect(link.textContent).toContain('Business £4.49 a month');
    expect(link.textContent).toContain('112 of 250 places left');
    expect(container.querySelector('[data-house-stamp]').textContent).toBe('Founding');
    expect(container.querySelector('[data-ad-stamp]')).toBeNull();
    expect(container.querySelector('img').dataset.temporaryPicture).toBe('true');
    fireEvent.click(link);
    expect(trackHouseCardChosen).toHaveBeenCalledWith('founding');
  });
});
