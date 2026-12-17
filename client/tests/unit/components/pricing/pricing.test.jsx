import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import PricingCta from '@/components/pricing/PricingCta';
import PricingEveryPlan from '@/components/pricing/PricingEveryPlan';
import PricingExtraMaps from '@/components/pricing/PricingExtraMaps';
import PricingFeature from '@/components/pricing/PricingFeature';
import PricingGifts from '@/components/pricing/PricingGifts';
import PricingPageHeader from '@/components/pricing/PricingPageHeader';
import PricingPlanCard from '@/components/pricing/PricingPlanCard';
import PricingPlans from '@/components/pricing/PricingPlans';
import { EDITORS_PER_MAP, FREE_MAPS, PLANS, formatPence } from '@/utils/constants/plans';
import { adsLine, everyPlanFeatures, planTickets, pricingCta, pricingNotes } from '@/utils/data/pricingData';
import { onPlanChanged } from '@/utils/plans/planEvents';
import { trackTrialCheckout, trackTrialStarted } from '@/utils/analytics/siteActions';
import { goToUrl } from '@/utils/plans/billing';
import { renderPage, signedIn } from '../../pages/renderPage';

const { getBilling, getFoundingOffer, startTrial } = vi.hoisted(() => ({ getBilling: vi.fn(), getFoundingOffer: vi.fn(), startTrial: vi.fn() }));
vi.mock('@/api/plansApi', () => ({ getBilling, getFoundingOffer, startTrial }));
vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({ ...(await importOriginal()), trackTrialStarted: vi.fn(), trackTrialCheckout: vi.fn() }));
vi.mock('@/utils/plans/billing', async (importOriginal) => ({ ...(await importOriginal()), goToUrl: vi.fn() }));

beforeEach(() => {
  getBilling.mockReset();
  startTrial.mockReset();
  goToUrl.mockReset();
  getBilling.mockResolvedValue({ plan: 'REGULAR' });
  getFoundingOffer.mockReset();
  getFoundingOffer.mockResolvedValue({ founding: null });
});

// The founding members' price (docs/API.md "Founding members' price")
const FOUNDING = { places: 250, left: 113, prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } };

const ticket = (id) => planTickets.find((t) => t.id === id);
const linkText = (container) => container.querySelector('a').textContent;

describe('PricingFeature', () => {
  it('a built feature has a tick and no "Coming soon"', () => {
    const { container } = render(<ul><PricingFeature feature={{ text: 'Slideshows' }} className='text-sm' /></ul>);
    const li = container.querySelector('li');
    expect(li.textContent).toBe('Slideshows');
    expect(li.className).toContain('text-sm');
    expect(li.querySelector('svg').getAttribute('class')).toContain('text-status-good');
  });

  it('a feature marked soon has a clock and says "Coming soon", never shown as there', () => {
    const { container } = render(<ul><PricingFeature feature={{ text: 'Map styles', soon: true }} /></ul>);
    const li = container.querySelector('li');
    expect(li.textContent).toBe('Map styles Coming soon');
    expect(li.querySelector('svg').getAttribute('class')).toContain('text-poster-brown');
    expect(li.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
  });
});

describe('PricingPlanCard', () => {
  it('Economy is free, with no card needed, and starts a map', () => {
    const { container } = renderPage(<PricingPlanCard ticket={ticket('FREE')} />);
    const article = container.querySelector('article');
    expect(article.getAttribute('aria-labelledby')).toBe('plan-free-heading');
    expect(container.querySelector('h3#plan-free-heading').textContent).toBe(PLANS.FREE.name);
    expect(article.textContent).toContain('Free');
    expect(article.textContent).toContain('No card needed');
    expect(linkText(container)).toBe('Start your map');
    expect(container.querySelector('a').getAttribute('href')).toBe('/sign-up');
    expect(container.querySelectorAll('li').length).toBe(ticket('FREE').features.length);
  });

  it('a paid plan shows its monthly and yearly prices from the plan constants', () => {
    const { container } = renderPage(<PricingPlanCard ticket={ticket('REGULAR')} />);
    const text = container.textContent;
    expect(text).toContain(`${formatPence(PLANS.REGULAR.price.MONTH)}a month`);
    expect(text).toContain(`or ${formatPence(PLANS.REGULAR.price.YEAR)} a year: about four months free`);
    expect(linkText(container)).toBe(`Start with ${PLANS.REGULAR.name}`);
  });

  // 29 Nov 2026, the user's wish
  it('a paid plan’s list starts with “Ad free”, Economy’s doesn’t', () => {
    for (const id of ['REGULAR', 'PREMIUM']) {
      const { container, unmount } = renderPage(<PricingPlanCard ticket={ticket(id)} />);
      expect(container.querySelector('li').textContent).toBe('Ad free');
      unmount();
    }
    const { container } = renderPage(<PricingPlanCard ticket={ticket('FREE')} />);
    expect([...container.querySelectorAll('li')].some((li) => li.textContent === 'Ad free')).toBe(false);
  });

  it('signed in, every plan goes to the account page, and "Choose" until the plan is known', () => {
    const premium = renderPage(<PricingPlanCard ticket={ticket('PREMIUM')} />, { auth: signedIn() });
    expect(linkText(premium.container)).toBe(`Choose ${PLANS.PREMIUM.name}`);
    expect(premium.container.querySelector('a').getAttribute('href')).toBe('/account');
    expect(premium.container.textContent).toContain(formatPence(PLANS.PREMIUM.price.MONTH));
    premium.unmount();
    const free = renderPage(<PricingPlanCard ticket={ticket('FREE')} />, { auth: signedIn() });
    expect(linkText(free.container)).toBe(`Choose ${PLANS.FREE.name}`);
    expect(free.container.querySelector('article').hasAttribute('data-current-plan')).toBe(false);
  });

  it('the account’s own plan says "Your plan", a lower one "Move to"', () => {
    const own = renderPage(<PricingPlanCard ticket={ticket('REGULAR')} currentPlan='REGULAR' />, { auth: signedIn() });
    expect(linkText(own.container)).toBe('Your plan');
    expect(own.container.querySelector('article').getAttribute('data-current-plan')).toBe('true');
    expect(own.container.querySelector('a').className).toContain('btn-paper');
    own.unmount();
    const lower = renderPage(<PricingPlanCard ticket={ticket('FREE')} currentPlan='REGULAR' />, { auth: signedIn() });
    expect(linkText(lower.container)).toBe(`Move to ${PLANS.FREE.name}`);
    lower.unmount();
    const higher = renderPage(<PricingPlanCard ticket={ticket('PREMIUM')} currentPlan='REGULAR' />, { auth: signedIn() });
    expect(linkText(higher.container)).toBe(`Choose ${PLANS.PREMIUM.name}`);
    expect(higher.container.querySelector('a').className).toContain('btn-poster');
  });

  it('signed out, a plan passed in changes nothing', () => {
    const { container } = renderPage(<PricingPlanCard ticket={ticket('FREE')} currentPlan='FREE' />);
    expect(linkText(container)).toBe('Start your map');
    expect(container.querySelector('article').hasAttribute('data-current-plan')).toBe(false);
  });

  // Free trials (docs/API.md "Free trials"; 7 Dec 2026, the user's wishes, and a trial takes a card)
  it('signed out, a paid plan says it can be tried free once signed up; Economy doesn’t', () => {
    const paid = renderPage(<PricingPlanCard ticket={ticket('REGULAR')} />);
    expect(paid.container.querySelector('[data-trial-note]').textContent).toBe('Try it free for 30 days once you’ve signed up. Cancel any time before then.');
    paid.unmount();
    const free = renderPage(<PricingPlanCard ticket={ticket('FREE')} />);
    expect(free.container.querySelector('[data-trial-note]')).toBe(null);
  });

  it('signed in, a plan the account may try has its button; one it may not, none', () => {
    const onTry = vi.fn();
    const can = renderPage(<PricingPlanCard ticket={ticket('PREMIUM')} canTry onTry={onTry} />, { auth: signedIn() });
    fireEvent.click(screen.getByText('Try free for 30 days'));
    expect(onTry).toHaveBeenCalledWith('PREMIUM');
    expect(can.container.querySelector('[data-trial-note]')).toBe(null);
    can.unmount();
    renderPage(<PricingPlanCard ticket={ticket('PREMIUM')} onTry={onTry} />, { auth: signedIn() });
    expect(screen.queryByText('Try free for 30 days')).toBe(null);
  });

  it('says how starting one went', () => {
    const done = renderPage(<PricingPlanCard ticket={ticket('REGULAR')} canTry onTry={vi.fn()} trying={{ plan: 'REGULAR', text: 'Business is yours.' }} />, {
      auth: signedIn(),
    });
    expect(screen.getByText('Business is yours.')).toBeTruthy();
    expect(screen.queryByText('Try free for 30 days')).toBe(null);
    done.unmount();
    renderPage(<PricingPlanCard ticket={ticket('REGULAR')} canTry onTry={vi.fn()} trying={{ plan: 'REGULAR', error: 'Please verify your email first.' }} />, {
      auth: signedIn(),
    });
    expect(screen.getByText('Please verify your email first.')).toBeTruthy();
  });

  it('an unknown plan id is shown as Economy', () => {
    const { container } = renderPage(<PricingPlanCard ticket={{ id: 'NOPE', tagline: 'x', features: [] }} />);
    expect(container.querySelector('h3').textContent).toBe(PLANS.FREE.name);
  });
});

describe('PricingPlans', () => {
  it('shows the three tickets in order and the ads line', () => {
    const { container } = renderPage(<PricingPlans />);
    expect([...container.querySelectorAll('article h3')].map((h) => h.textContent)).toEqual([PLANS.FREE.name, PLANS.REGULAR.name, PLANS.PREMIUM.name]);
    expect(container.querySelector('#pricing-plans-heading').textContent).toBe('The plans');
    expect(container.textContent).toContain(adsLine.lead);
    expect(container.textContent).toContain(formatPence(PLANS.PREMIUM.price.YEAR));
    expect(getBilling).not.toHaveBeenCalled();
  });

  it('signed in, asks for the account’s plan and marks that card', async () => {
    const { container } = renderPage(<PricingPlans />, { auth: signedIn() });
    await waitFor(() => expect(container.querySelector('[data-current-plan] h3')?.textContent).toBe(PLANS.REGULAR.name));
    expect(getBilling).toHaveBeenCalledTimes(1);
    const labels = [...container.querySelectorAll('article a')].map((a) => a.textContent);
    expect(labels).toEqual([`Move to ${PLANS.FREE.name}`, 'Your plan', `Choose ${PLANS.PREMIUM.name}`]);
  });

  it('signed in on Economy, the paid plans offer a trial, which goes to Stripe’s Checkout', async () => {
    getBilling.mockResolvedValue({ plan: 'FREE', trials: ['REGULAR', 'PREMIUM'] });
    startTrial.mockResolvedValue({ url: 'https://checkout.example/trial' });
    const { container } = renderPage(<PricingPlans />, { auth: signedIn() });
    await waitFor(() => expect(screen.getAllByText('Try free for 30 days')).toHaveLength(2));
    fireEvent.click(container.querySelector('#plan-regular-heading').closest('article').querySelector('button'));
    await waitFor(() => expect(goToUrl).toHaveBeenCalledWith('https://checkout.example/trial'));
    expect(startTrial).toHaveBeenCalledWith('REGULAR', 'MONTH');
    expect(trackTrialCheckout).toHaveBeenCalledWith('REGULAR', 'pricing');
    expect(trackTrialStarted).not.toHaveBeenCalled();
  });

  it('a Business member’s trial of First Class starts at once: says so and tells the page', async () => {
    getBilling.mockResolvedValue({ plan: 'REGULAR', trials: ['PREMIUM'] });
    startTrial.mockResolvedValue({
      billing: { plan: 'PREMIUM', trials: [], trial: { plan: 'PREMIUM', endsAt: '2027-01-06T08:00:00.000Z', daysLeft: 30, interval: 'MONTH' } },
    });
    const heard = vi.fn();
    const stop = onPlanChanged(heard);
    const { container } = renderPage(<PricingPlans />, { auth: signedIn() });
    fireEvent.click(await screen.findByText('Try free for 30 days'));
    expect(await screen.findByText('First Class is yours free until 6 Jan 2027. Then £7.99 a month, unless you change plan or cancel before then.')).toBeTruthy();
    expect(goToUrl).not.toHaveBeenCalled();
    expect(trackTrialStarted).toHaveBeenCalledWith('PREMIUM', 'pricing');
    expect(heard).toHaveBeenCalledTimes(1);
    expect(container.querySelector('[data-current-plan] h3').textContent).toBe(PLANS.PREMIUM.name);
    expect(screen.queryByText('Try free for 30 days')).toBe(null);
    stop();
  });

  it('a trial refused says why on its card', async () => {
    getBilling.mockResolvedValue({ plan: 'FREE', trials: ['PREMIUM'] });
    startTrial.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'You’ve tried First Class already.' }));
    renderPage(<PricingPlans />, { auth: signedIn() });
    fireEvent.click(await screen.findByText('Try free for 30 days'));
    expect(await screen.findByText('You’ve tried First Class already.')).toBeTruthy();
  });

  it('signed in, a failed read leaves every card on "Choose"', async () => {
    getBilling.mockRejectedValue(new Error('offline'));
    const { container } = renderPage(<PricingPlans />, { auth: signedIn() });
    await waitFor(() => expect(getBilling).toHaveBeenCalled());
    await new Promise((resolve) => setTimeout(resolve, 0));
    expect(container.querySelector('[data-current-plan]')).toBe(null);
    expect([...container.querySelectorAll('article a')].map((a) => a.textContent)).toEqual(Object.values(PLANS).map((p) => `Choose ${p.name}`));
  });
});

describe("the founding members' price", () => {
  it('a paid card shows its founding fares, the usual monthly one struck through', () => {
    const { container } = renderPage(<PricingPlanCard ticket={ticket('REGULAR')} founding={FOUNDING} />);
    expect(container.textContent).toContain('£4.49a month£5.99');
    expect(container.textContent).toContain('or £35.99 a year: about four months free');
    expect(container.querySelector('s').getAttribute('aria-hidden')).toBe('true');
    expect(container.querySelector('[data-founding-price="REGULAR"]').textContent).toBe('Founding members’ price, usually £5.99 a month or £47.99 a year');
  });

  it('Economy, or no offer, keeps the usual fares', () => {
    const economy = renderPage(<PricingPlanCard ticket={ticket('FREE')} founding={FOUNDING} />);
    expect(economy.container.querySelector('[data-founding-price]')).toBe(null);
    economy.unmount();
    const { container } = renderPage(<PricingPlanCard ticket={ticket('PREMIUM')} />);
    expect(container.textContent).toContain(formatPence(PLANS.PREMIUM.price.MONTH));
    expect(container.querySelector('s')).toBe(null);
  });

  it('PricingPlans asks for it after the first render, for anyone, and shows the places left', async () => {
    getFoundingOffer.mockResolvedValue({ founding: FOUNDING });
    const { container } = renderPage(<PricingPlans />);
    // The first render is the usual prices, as the pre-rendered page has them
    expect(container.querySelector('[data-founding-offer]')).toBe(null);
    await waitFor(() =>
      expect(container.querySelector('[data-founding-offer]')?.textContent).toBe(
        'Founding members’ price 113 of 250 places left. For the first 250 members. Keep it for as long as you keep paying.',
      ),
    );
    expect([...container.querySelectorAll('[data-founding-price]')].map((el) => el.dataset.foundingPrice)).toEqual(['REGULAR', 'PREMIUM']);
    // 16 Dec 2026, the user's wish: it stands out, with a gold edge and a price tag drawn for the eye only
    const offer = container.querySelector('[data-founding-offer]');
    const classes = offer.getAttribute('class').split(' ');
    // Two lines, as the plan cards have, in full gold, with their drop shadow
    expect(classes).toEqual(expect.arrayContaining(['border', 'border-atlas-gold', 'outline', 'outline-atlas-gold/70', 'shadow-paper']));
    const icon = offer.querySelector('[data-founding-icon]');
    // …and no gold glow round it or its icon (the user: "i dont like it glowing")
    expect(classes.filter((name) => /shadow|ring/.test(name))).toEqual(['shadow-paper']);
    expect(icon.getAttribute('class')).not.toMatch(/shadow|ring/);
    expect(icon.getAttribute('aria-hidden')).toBe('true');
    expect(icon.querySelector('svg')).not.toBe(null);
    // Its name, then the places left on a line of their own, with no colon (the user's wish)
    expect(offer.querySelector('strong').textContent).toBe('Founding members’ price');
    expect(offer.querySelector('[data-founding-places]').textContent).toBe('113 of 250 places left.');
    expect(getFoundingOffer).toHaveBeenCalledTimes(1);
    expect(getBilling).not.toHaveBeenCalled();
  });

  it('with none left, or the offer off or unreachable, the usual prices', async () => {
    for (const answer of [{ founding: { ...FOUNDING, left: 0 } }, { founding: null }, null]) {
      if (answer) getFoundingOffer.mockResolvedValue(answer);
      else getFoundingOffer.mockRejectedValue(new Error('offline'));
      const { container, unmount } = renderPage(<PricingPlans />);
      await waitFor(() => expect(getFoundingOffer).toHaveBeenCalled());
      await new Promise((resolve) => setTimeout(resolve, 0));
      expect(container.querySelector('[data-founding-offer]')).toBe(null);
      expect(container.querySelector('[data-founding-price]')).toBe(null);
      expect(container.textContent).toContain(formatPence(PLANS.REGULAR.price.MONTH));
      unmount();
      getFoundingOffer.mockReset();
    }
  });
});

describe('the plans’ postcards', () => {
  it('sells landmark and own-photo postcards from Business up, never on Economy', () => {
    const texts = (id) => planTickets.find((t) => t.id === id).features.map((f) => f.text);
    expect(texts('REGULAR')).toContain('Postcards of landmarks, and of your own photos');
    expect(texts('FREE').some((text) => /postcard/i.test(text))).toBe(false);
  });
});

describe('PricingEveryPlan', () => {
  it('lists what every plan has and the small print', () => {
    const { container } = render(<PricingEveryPlan />);
    const lists = container.querySelectorAll('ul');
    expect(lists[0].querySelectorAll('li').length).toBe(everyPlanFeatures.length);
    expect(lists[0].textContent).toContain(`up to ${EDITORS_PER_MAP} editors on each map`);
    // Postcards (26 Nov 2026): a country's on every plan, a landmark's or your own photo's on Business up
    expect(lists[0].textContent).toContain('Postcards from the places on your map, sent by a link');
    expect([...lists[1].querySelectorAll('li')].map((li) => li.textContent)).toEqual(pricingNotes.map((note) => note.text));
    expect(container.querySelector('#pricing-notes-heading').textContent).toBe('The small print');
    expect(lists[1].textContent).toContain(formatPence(PLANS.REGULAR.price.YEAR));
  });
});

describe('PricingExtraMaps', () => {
  it('prices an extra map on each plan from the constants', () => {
    const { container } = render(<PricingExtraMaps />);
    expect(container.textContent).toContain(`Every account has ${FREE_MAPS} maps free`);
    const rows = [...container.querySelectorAll('dl > div')];
    expect(rows.length).toBe(2);
    expect(rows[0].querySelector('dt').textContent).toBe(`On ${PLANS.FREE.name} and ${PLANS.REGULAR.name}`);
    expect(rows[0].querySelector('dd').textContent).toContain(`${formatPence(PLANS.REGULAR.extraMap.MONTH)} a month`);
    expect(rows[0].querySelector('dd').textContent).toContain(`${formatPence(PLANS.REGULAR.extraMap.YEAR)} a year`);
    expect(rows[1].querySelector('dt').textContent).toBe(`On ${PLANS.PREMIUM.name}`);
    expect(rows[1].querySelector('dd').textContent).toContain(formatPence(PLANS.PREMIUM.extraMap.MONTH));
    expect(rows[1].textContent).toContain('More, as it keeps videos.');
  });
});

describe('PricingGifts', () => {
  it('prices the gifts from the constants and links to the gifts page', () => {
    const { container } = renderPage(<PricingGifts />);
    expect(container.textContent).toContain(formatPence(PLANS.REGULAR.price.YEAR));
    expect(container.textContent).toContain(formatPence(PLANS.PREMIUM.price.YEAR));
    const link = container.querySelector('a');
    expect(link.textContent).toBe('Give a year of travel');
    expect(link.getAttribute('href')).toBe('/gifts');
  });
});

describe('PricingCta', () => {
  it('starts a map for a visitor, shows the plan to someone signed in', () => {
    const visitor = renderPage(<PricingCta />);
    expect(visitor.container.querySelector('#pricing-cta-heading').textContent).toBe(pricingCta.title);
    expect(linkText(visitor.container)).toBe('Start your map');
    expect(visitor.container.querySelector('a').getAttribute('href')).toBe('/sign-up');
    visitor.unmount();
    const member = renderPage(<PricingCta />, { auth: signedIn() });
    expect(linkText(member.container)).toBe('See your plan');
    expect(member.container.querySelector('a').getAttribute('href')).toBe('/account');
  });
});

describe('PricingPageHeader', () => {
  it('is the page’s h1, with the intro', () => {
    const { container } = renderPage(<PricingPageHeader />);
    expect(container.querySelector('h1#pricing-title').textContent).toContain('Pricing');
    expect(container.querySelector('#pricing-subtitle').textContent).toContain('Every map starts in Economy, free.');
  });
});

// A special offer the signed-in account was sent (JOBS.md job 22)
describe('a special offer on the Pricing page', () => {
  const DEAL = { id: 'deal-1', percentOff: 25, endsAt: '2027-03-17T00:00:00.000Z', prices: FOUNDING.prices };

  it('a paid card shows the offer’s fares, the usual monthly one struck through', () => {
    const { container } = renderPage(<PricingPlanCard ticket={ticket('PREMIUM')} deal={DEAL} />);
    expect(container.textContent).toContain('£5.99a month£7.99');
    expect(container.textContent).toContain('or £47.99 a year');
    expect(container.querySelector('[data-deal-price="PREMIUM"]').textContent).toBe('Your special offer, usually £7.99 a month or £63.99 a year');
    expect(container.querySelector('[data-founding-price]')).toBe(null);
  });

  it('signed in with one running, the plans show it; never beside the founding price', async () => {
    getBilling.mockResolvedValue({ plan: 'FREE', trials: [], deal: DEAL });
    const { container, unmount } = renderPage(<PricingPlans />, { auth: signedIn() });
    await waitFor(() =>
      expect(container.querySelector('[data-deal-offer="25"]')?.textContent).toBe(
        'Your special offer 25% off Business or First Class, for as long as you keep it. Until Tuesday 16 March.',
      ),
    );
    expect([...container.querySelectorAll('[data-deal-price]')].map((el) => el.dataset.dealPrice)).toEqual(['REGULAR', 'PREMIUM']);
    unmount();

    getFoundingOffer.mockResolvedValue({ founding: FOUNDING });
    const both = renderPage(<PricingPlans />, { auth: signedIn() });
    await waitFor(() => expect(both.container.querySelector('[data-founding-offer]')).not.toBe(null));
    await waitFor(() => expect(getBilling).toHaveBeenCalledTimes(2));
    expect(both.container.querySelector('[data-deal-offer]')).toBe(null);
    expect(both.container.querySelector('[data-deal-price]')).toBe(null);
  });
});
