// "What members say" and the countries coloured in, under the Pricing page's plans (docs/history/HISTORY.md
// job 15; docs/API.md "Community counts"): nothing until each is real, then each quote's words.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, waitFor } from '@testing-library/react';
import PricingMembersSay from '@/components/pricing/PricingMembersSay';
import { SiteLookContext } from '@/components/site/siteLook';

const { getCommunityCounts } = vi.hoisted(() => ({ getCommunityCounts: vi.fn() }));
vi.mock('@/api/communityApi', () => ({ getCommunityCounts }));

beforeEach(() => {
  getCommunityCounts.mockReset();
  getCommunityCounts.mockResolvedValue({ countriesColouredIn: null });
});

const QUOTES = [
  { words: 'I finally have every trip in one place.', name: 'Sam', from: 'Manchester', plan: 'PREMIUM', agreed: '2027-01-12, by email' },
  { words: 'My kids love the passport.', name: 'Ana', from: 'Lisbon', plan: 'REGULAR', agreed: '2027-01-20, in the beta group' },
];
const REVIEWS = [{ rating: 4, words: 'Lovely map.', name: 'Jo', date: '2027-02-03', site: 'Trustpilot', url: 'https://www.trustpilot.com/reviews/1' }];
const SITE = { name: 'Trustpilot', url: 'https://www.trustpilot.com/review/example', rating: 4.8, count: 120, checked: '2027-03-01' };

const show = (props) =>
  render(
    <SiteLookContext.Provider value='atlas'>
      <PricingMembersSay {...props} />
    </SiteLookContext.Provider>,
  );
const card = () => document.querySelector('[data-members-say]');
const count = () => document.querySelector('[data-community-count]');

describe('PricingMembersSay', () => {
  it('shows nothing with no quotes, reviews or count: the data file starts empty', async () => {
    const { container } = show();
    await waitFor(() => expect(getCommunityCounts).toHaveBeenCalledTimes(1));
    expect(container.innerHTML).toBe('');
  });

  it('shows each quote’s words and who said them, under "What members say"', () => {
    show({ quotes: QUOTES });
    expect(card().getAttribute('aria-labelledby')).toBe('pricing-members-heading');
    expect(document.getElementById('pricing-members-heading').textContent).toBe('What members say');
    const quotes = [...document.querySelectorAll('[data-member-quote]')];
    expect(quotes.map((q) => q.querySelector('blockquote').textContent)).toEqual(['“I finally have every trip in one place.”', '“My kids love the passport.”']);
    expect(quotes.map((q) => q.querySelector('figcaption [data-member-byline]').textContent)).toEqual(['Sam from Manchester, First Class member', 'Ana from Lisbon, Business member']);
    expect(document.querySelector('[data-member-review]')).toBeNull();
  });

  // 20 Dec 2026, the user's wish: "into our cool style and ticket theme"
  it('makes each quote a ticket: its words, a tear line punched at both ends, then a stub with the plan’s class stamp', () => {
    show({ quotes: QUOTES });
    const quotes = [...document.querySelectorAll('[data-member-quote]')];
    for (const quote of quotes) expect(quote.classList.contains('pricing-ticket')).toBe(true);
    const stub = quotes[0].querySelector('figcaption');
    expect(stub.className).toContain('border-dashed');
    expect(stub.querySelectorAll('[data-ticket-notch]')).toHaveLength(2);
    // First Class flies F, Business J
    expect(quotes.map((quote) => quote.querySelector('[data-ticket-stamp]').getAttribute('data-ticket-stamp'))).toEqual(['F', 'J']);
    expect(quotes[0].querySelector('[data-ticket-stamp]').getAttribute('aria-hidden')).toBe('true');
    expect(document.querySelector('[data-review-site]')).toBeNull();
  });

  it('shows a review’s stars in words, linked to the review, and the review site’s rating', () => {
    show({ reviews: REVIEWS, site: SITE });
    const review = document.querySelector('[data-member-review]');
    expect(review.getAttribute('data-member-review')).toBe('4');
    expect(review.querySelector('[aria-hidden="true"]').textContent).toBe('★★★★☆');
    expect(review.textContent).toContain('4 out of 5 stars');
    // A ticket, the link on its stub behind a tear line (20 Dec 2026)
    expect(review.classList.contains('pricing-ticket')).toBe(true);
    expect(review.querySelectorAll('figcaption [data-ticket-notch]')).toHaveLength(2);
    const link = review.querySelector('a');
    expect(link.getAttribute('href')).toBe(REVIEWS[0].url);
    expect(link.getAttribute('target')).toBe('_blank');
    expect(link.getAttribute('rel')).toBe('noopener noreferrer');
    expect(link.textContent).toBe('Jo on Trustpilot, 3 February 2027 (opens in a new tab)');
    const site = document.querySelector('[data-review-site] a');
    expect(site.getAttribute('href')).toBe(SITE.url);
    expect(site.textContent).toBe('Rated 4.8 out of 5 from 120 reviews on Trustpilot (March 2027) (opens in a new tab)');
    expect(document.querySelector('[data-member-quote]')).toBeNull();
  });

  it('says how many countries are coloured in once the server shows a count, after the first render', async () => {
    getCommunityCounts.mockResolvedValue({ countriesColouredIn: 48210 });
    show();
    // Pre-rendered pages: the count is never in the first render
    expect(count()).toBeNull();
    await waitFor(() => expect(count().textContent).toBe('48,210 countries coloured in on My Planet View'));
    expect(card()).toBeNull();
  });

  it('shows the words whatever the count does: below the minimum, or the request failed', async () => {
    getCommunityCounts.mockRejectedValue(new Error('offline'));
    show({ quotes: QUOTES });
    await waitFor(() => expect(getCommunityCounts).toHaveBeenCalledTimes(1));
    expect(count()).toBeNull();
    expect(document.querySelectorAll('[data-member-quote]')).toHaveLength(2);
  });
});
