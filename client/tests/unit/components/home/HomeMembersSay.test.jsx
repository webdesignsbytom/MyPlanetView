// Under the home page's button (docs/JOBS.md job 15): one member's quote and the countries coloured
// in, each only once it's real.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, waitFor } from '@testing-library/react';
import HomeMembersSay from '@/components/home/HomeMembersSay';

const { getCommunityCounts } = vi.hoisted(() => ({ getCommunityCounts: vi.fn() }));
vi.mock('@/api/communityApi', () => ({ getCommunityCounts }));

beforeEach(() => {
  getCommunityCounts.mockReset();
  getCommunityCounts.mockResolvedValue({ countriesColouredIn: null });
});

const QUOTE = { words: 'I finally have every trip in one place.', name: 'Sam', from: 'Manchester', plan: 'PREMIUM', agreed: '2027-01-12, by email' };
const count = () => document.querySelector('.home-count');

describe('HomeMembersSay', () => {
  it('shows nothing until there’s a quote or a count', async () => {
    const { container } = render(<HomeMembersSay />);
    await waitFor(() => expect(getCommunityCounts).toHaveBeenCalledTimes(1));
    expect(container.innerHTML).toBe('');
  });

  it('shows the quote marked for the home page, with who said it, in the first render', () => {
    const home = { ...QUOTE, words: 'My kids love the passport.', name: 'Ana', from: 'Lisbon', plan: 'REGULAR', home: true };
    render(<HomeMembersSay quotes={[QUOTE, home]} />);
    const quotes = document.querySelectorAll('.home-quote');
    expect(quotes).toHaveLength(1);
    expect(quotes[0].querySelector('blockquote').textContent).toBe('“My kids love the passport.”');
    expect(quotes[0].querySelector('figcaption').textContent).toBe('Ana from Lisbon, Business member');
  });

  it('adds the countries coloured in once they come, out of the flow', async () => {
    getCommunityCounts.mockResolvedValue({ countriesColouredIn: 1000 });
    render(<HomeMembersSay quotes={[QUOTE]} />);
    expect(count()).toBeNull();
    await waitFor(() => expect(count().textContent).toBe('1,000 countries coloured in on My Planet View'));
    expect(count().hasAttribute('data-community-count')).toBe(true);
  });
});
