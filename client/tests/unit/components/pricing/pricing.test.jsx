import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import PricingCta from '@/components/pricing/PricingCta';
import PricingEveryPlan from '@/components/pricing/PricingEveryPlan';
import PricingExtraMaps from '@/components/pricing/PricingExtraMaps';
import PricingFeature from '@/components/pricing/PricingFeature';
import PricingGifts from '@/components/pricing/PricingGifts';
import PricingHero from '@/components/pricing/PricingHero';
import { HERO_POSTMARK_LEFT_INWARD } from '@/components/common/PageHero';
import { PLANS_POSTMARK } from '@/components/pricing/PricingHero';
import PricingCompare from '@/components/pricing/PricingCompare';
import PricingChoose from '@/components/pricing/PricingChoose';
import PricingQuestions from '@/components/pricing/PricingQuestions';
import PricingPlanCard from '@/components/pricing/PricingPlanCard';
import PricingPlans from '@/components/pricing/PricingPlans';
import { DEFAULT_CURRENCY, EDITORS_PER_MAP, FREE_MAPS, PLANS, extraMapPrice, formatPrice, planPrice } from '@/utils/constants/plans';
import {
  adFreeStamps,
  adsLine,
  choosePlan,
  compareRows,
  everyPlanFeatures,
  everyPlanHighlights,
  extraMaps,
  planTickets,
  pricingCta,
  pricingHero,
  pricingNotes,
  pricingQuestions,
} from '@/utils/data/pricingData';
import { onPlanChanged } from '@/utils/plans/planEvents';
import { trackTrialCheckout, trackTrialStarted } from '@/utils/analytics/siteActions';
import { goToUrl, perMonthPrice } from '@/utils/plans/billing';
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

// A price as the page shows it, in the currency it's pre-rendered in
const price = (planId, interval) => formatPrice(planPrice(planId, interval, DEFAULT_CURRENCY), DEFAULT_CURRENCY);
const extraPrice = (planId, interval) => formatPrice(extraMapPrice(planId, interval, DEFAULT_CURRENCY), DEFAULT_CURRENCY);
// A yearly price as its month, as the cards and the comparison show it first (19 Dec 2026)
const perMonth = (planId, currency = DEFAULT_CURRENCY) => perMonthPrice(planPrice(planId, 'YEAR', currency), currency);

const ticket = (id) => planTickets.find((t) => t.id === id);
const linkText = (container) => container.querySelector('a').textContent;

describe('PricingFeature', () => {
  // A gold tick (19 Dec 2026, the user's design)
  it('a built feature has a gold tick and no "Coming soon"', () => {
    const { container } = render(<ul><PricingFeature feature={{ text: 'Slideshows' }} className='text-sm' /></ul>);
    const li = container.querySelector('li');
    expect(li.textContent).toBe('Slideshows');
    expect(li.className).toContain('text-sm');
    expect(li.querySelector('svg').getAttribute('class')).toContain('text-atlas-gold');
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

  it('a paid plan shows its yearly price first, as a month, then the year’s total and the monthly price', () => {
    const { container } = renderPage(<PricingPlanCard ticket={ticket('REGULAR')} />);
    expect(container.querySelector('[data-ticket-per-month]').textContent).toBe(`${perMonth('REGULAR')}a month, paid yearly`);
    expect(container.querySelector('[data-ticket-yearly]').textContent).toBe(`Billed ${price('REGULAR', 'YEAR')} a year: about four months free`);
    expect(container.querySelector('[data-ticket-monthly]').textContent).toBe(`or ${price('REGULAR', 'MONTH')} paid monthly`);
    expect(linkText(container)).toBe(`Start with ${PLANS.REGULAR.name}`);
    // Carried through sign-up to the plan page after it (25 Dec 2026)
    expect(container.querySelector('a').getAttribute('href')).toBe('/sign-up?plan=business');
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

  it('signed in, every plan goes to the account page’s plan card, and "Choose" until the plan is known', () => {
    const premium = renderPage(<PricingPlanCard ticket={ticket('PREMIUM')} />, { auth: signedIn() });
    expect(linkText(premium.container)).toBe(`Choose ${PLANS.PREMIUM.name}`);
    // Its card, never the page's top (21 Dec 2026, the user's report)
    expect(premium.container.querySelector('a').getAttribute('href')).toBe('/account#account-plan-heading');
    expect(premium.container.textContent).toContain(price('PREMIUM', 'MONTH'));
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

  it('a plan below one given as a membership has no button; its stamp stays', () => {
    const lower = renderPage(<PricingPlanCard ticket={ticket('REGULAR')} currentPlan='PREMIUM' planSource='COMPLIMENTARY' />, { auth: signedIn() });
    expect(lower.container.querySelector('a')).toBe(null);
    expect(lower.container.querySelector('[data-ticket-stub] [data-barcode]')).not.toBe(null);
    lower.unmount();
    const paid = renderPage(<PricingPlanCard ticket={ticket('REGULAR')} currentPlan='PREMIUM' planSource='STRIPE' />, { auth: signedIn() });
    expect(linkText(paid.container)).toBe(`Move to ${PLANS.REGULAR.name}`);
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
    // A ticket: its icon beside its words, decorative (19 Dec 2026, the user's wish), then a stub
    // with a stamp for each class with no ad cards (20 Dec 2026, the user's wish)
    const ads = container.querySelector('[data-pricing-ads]');
    expect(ads.matches('.pricing-ticket')).toBe(true);
    const icon = ads.querySelector('[data-pricing-ads-icon]');
    expect(icon.getAttribute('aria-hidden')).toBe('true');
    expect(icon.querySelector('svg')).not.toBeNull();
    expect(ads.querySelector('[data-pricing-ads-words]').textContent).toBe(`${adsLine.lead} ${adsLine.text}`);
    const stub = ads.querySelector('[data-pricing-ads-stub]');
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect(stub.querySelectorAll('[data-ticket-notch]')).toHaveLength(2);
    const stamps = [...stub.querySelectorAll('[data-pricing-ads-stamp]')];
    expect(stamps.map((stamp) => stamp.getAttribute('data-pricing-ads-stamp'))).toEqual(['REGULAR', 'PREMIUM']);
    expect(stamps.map((stamp) => [...stamp.querySelectorAll('textPath')].map((path) => path.textContent))).toEqual([
      ['BUSINESS CLASS', 'FOR YOU, ON ANY MAP'],
      ['FIRST CLASS', 'FOR ANYONE WHO LOOKS'],
    ]);
    // "Ad free" knocked out of each band, each stamp at its own angle
    expect(stamps.every((stamp) => stamp.querySelector('mask text')?.textContent === 'AD FREE')).toBe(true);
    expect(stamps.map((stamp) => stamp.style.transform)).toEqual(adFreeStamps.map(({ tilt }) => `rotate(${tilt}deg)`));
    expect(new Set(adFreeStamps.map(({ tilt }) => tilt)).size).toBe(adFreeStamps.length);
    // The ad card isn't a fourth plan
    expect(ads.closest('article')).toBeNull();
    expect(container.textContent).toContain(price('PREMIUM', 'YEAR'));
    expect(getBilling).not.toHaveBeenCalled();
  });

  it('signed in, asks for the account’s plan and marks that card', async () => {
    const { container } = renderPage(<PricingPlans />, { auth: signedIn() });
    await waitFor(() => expect(container.querySelector('[data-current-plan] h3')?.textContent).toBe(PLANS.REGULAR.name));
    expect(getBilling).toHaveBeenCalledTimes(1);
    const labels = [...container.querySelectorAll('article a')].map((a) => a.textContent);
    expect(labels).toEqual([`Move to ${PLANS.FREE.name}`, 'Your plan', `Choose ${PLANS.PREMIUM.name}`]);
  });

  it('signed in with First Class given as a membership, only its own card has a button', async () => {
    getBilling.mockResolvedValue({ plan: 'PREMIUM', source: 'COMPLIMENTARY' });
    const { container } = renderPage(<PricingPlans />, { auth: signedIn() });
    await waitFor(() => expect(container.querySelector('[data-current-plan] h3')?.textContent).toBe(PLANS.PREMIUM.name));
    const links = [...container.querySelectorAll('article a')];
    expect(links.map((a) => a.textContent)).toEqual(['Your plan']);
    expect(links[0].getAttribute('href')).toBe('/account#account-plan-heading');
  });

  it('signed in on Economy, the paid plans offer a trial, which goes to Stripe’s Checkout', async () => {
    getBilling.mockResolvedValue({ plan: 'FREE', trials: ['REGULAR', 'PREMIUM'] });
    startTrial.mockResolvedValue({ url: 'https://checkout.example/trial' });
    const { container } = renderPage(<PricingPlans />, { auth: signedIn() });
    await waitFor(() => expect(screen.getAllByText('Try free for 30 days')).toHaveLength(2));
    fireEvent.click(container.querySelector('#plan-regular-heading').closest('article').querySelector('button'));
    await waitFor(() => expect(goToUrl).toHaveBeenCalledWith('https://checkout.example/trial'));
    expect(startTrial).toHaveBeenCalledWith('REGULAR', 'MONTH');
    expect(trackTrialCheckout).toHaveBeenCalledWith('REGULAR', 'pricing', 'MONTH');
    expect(trackTrialStarted).not.toHaveBeenCalled();
  });

  it('a Business member’s trial of First Class starts at once: says so and tells the page', async () => {
    getBilling.mockResolvedValue({ plan: 'REGULAR', trials: ['PREMIUM'] });
    startTrial.mockResolvedValue({
      billing: { plan: 'PREMIUM', trials: [], trial: { plan: 'PREMIUM', endsAt: '2027-01-06T08:00:00.000Z', daysLeft: 30, interval: 'MONTH', currency: 'GBP' } },
    });
    const heard = vi.fn();
    const stop = onPlanChanged(heard);
    const { container } = renderPage(<PricingPlans />, { auth: signedIn() });
    fireEvent.click(await screen.findByText('Try free for 30 days'));
    expect(await screen.findByText('First Class is yours free until 6 Jan 2027. Then £7.99 a month, unless you change plan or cancel before then.')).toBeTruthy();
    expect(goToUrl).not.toHaveBeenCalled();
    expect(trackTrialStarted).toHaveBeenCalledWith('PREMIUM', 'pricing', 'MONTH');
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
  it('a paid card shows its founding fares, the usual yearly one as a month struck through', () => {
    const { container } = renderPage(<PricingPlanCard ticket={ticket('REGULAR')} currency='GBP' founding={FOUNDING} />);
    expect(container.querySelector('[data-ticket-per-month]').textContent).toBe('£3.00a month, paid yearly£4.00');
    expect(container.querySelector('[data-ticket-yearly]').textContent).toBe('Billed £35.99 a year: about four months free');
    expect(container.querySelector('[data-ticket-monthly]').textContent).toBe('or £4.49 paid monthly');
    expect(container.querySelector('s').getAttribute('aria-hidden')).toBe('true');
    expect(container.querySelector('[data-founding-price="REGULAR"]').textContent).toBe('Founding members’ price, usually £5.99 a month or £47.99 a year');
  });

  it('Economy, or no offer, keeps the usual fares', () => {
    const economy = renderPage(<PricingPlanCard ticket={ticket('FREE')} founding={FOUNDING} />);
    expect(economy.container.querySelector('[data-founding-price]')).toBe(null);
    economy.unmount();
    const { container } = renderPage(<PricingPlanCard ticket={ticket('PREMIUM')} />);
    expect(container.textContent).toContain(perMonth('PREMIUM'));
    expect(container.textContent).toContain(price('PREMIUM', 'MONTH'));
    expect(container.querySelector('s')).toBe(null);
  });

  it('PricingPlans asks for it after the first render, for anyone, and shows the places left', async () => {
    getFoundingOffer.mockResolvedValue({ founding: FOUNDING });
    const { container } = renderPage(<PricingPlans />);
    // The first render is the usual prices, as the pre-rendered page has them
    expect(container.querySelector('[data-founding-offer]')).toBe(null);
    await waitFor(() =>
      // Its words (the stamp beside them has its own lettering)
      expect(container.querySelector('[data-founding-offer] p')?.textContent).toBe(
        'Founding members’ price 113 of 250 places left. For the first 250 members. Keep it for as long as you keep paying.',
      ),
    );
    expect([...container.querySelectorAll('[data-founding-price]')].map((el) => el.dataset.foundingPrice)).toEqual(['REGULAR', 'PREMIUM']);
    // 16 Dec 2026, the user's wish: it stands out, with a gold edge and a price tag drawn for the eye only
    const offer = container.querySelector('[data-founding-offer]');
    const classes = offer.getAttribute('class').split(' ');
    // Two lines, as the plans' tickets have (since 19 Dec 2026 their edge, its dashed line inside
    // and their drop shadow: styles/pricing.css .pricing-ticket)
    expect(classes).toContain('pricing-ticket');
    const icon = offer.querySelector('[data-founding-icon]');
    // …and no gold glow round it or its icon (the user: "i dont like it glowing")
    expect(classes.filter((name) => /shadow|ring/.test(name))).toEqual([]);
    expect(icon.getAttribute('class')).not.toMatch(/shadow|ring/);
    expect(icon.getAttribute('aria-hidden')).toBe('true');
    expect(icon.querySelector('svg')).not.toBe(null);
    // 24 Dec 2026, the user's wish: "a big smart stamp like this on the left": the passport
    // office's, in the card's gold, from tablets up, for the eye only
    const stamp = offer.querySelector('[data-founding-stamp]');
    expect(stamp.getAttribute('class').split(' ')).toEqual(expect.arrayContaining(['absolute', 'left-6', 'hidden', 'md:block', 'w-32', 'lg:w-36']));
    const office = stamp.querySelector('svg[data-passport-office-stamp]');
    expect(office.getAttribute('aria-hidden')).toBe('true');
    expect(office.getAttribute('class')).toContain('text-atlas-gold');
    expect(office.textContent).toContain('OFFICIAL');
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
      expect(container.textContent).toContain(price('REGULAR', 'MONTH'));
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
  it('lists its four highlights, what every plan has and the small print', () => {
    const { container } = render(<PricingEveryPlan />);
    expect(container.querySelector('#pricing-every-plan-heading').textContent).toBe('What every plan includes');
    // The design's four, each with its icon and words (19 Dec 2026)
    const highlights = [...container.querySelectorAll('[data-every-plan-highlight]')];
    expect(highlights.map((li) => li.querySelector('h3').textContent)).toEqual(everyPlanHighlights.map((item) => item.title));
    for (const li of highlights) expect(li.querySelector('svg').closest('[aria-hidden]')).not.toBeNull();
    const lists = [...container.querySelectorAll('ul:not([data-every-plan-highlights])')];
    expect(lists[0].querySelectorAll('li').length).toBe(everyPlanFeatures.length);
    expect(lists[0].textContent).toContain(`up to ${EDITORS_PER_MAP} editors on each map`);
    // A size smaller than the page's words (20 Dec 2026, the user's wish)
    expect(lists[0].hasAttribute('data-every-plan-features')).toBe(true);
    expect(lists[0].className.split(/\s+/)).toContain('text-sm');
    // Postcards (26 Nov 2026): a country's on every plan, a landmark's or your own photo's on Business up
    expect(lists[0].textContent).toContain('Postcards from the places on your map, sent by a link');
    expect([...lists[1].querySelectorAll('li')].map((li) => li.textContent)).toEqual(pricingNotes.map((note) => note.text));
    expect(container.querySelector('#pricing-notes-heading').textContent).toBe('The small print');
    expect(lists[1].textContent).toContain(price('REGULAR', 'YEAR'));
  });
});

describe('PricingExtraMaps', () => {
  it('prices an extra map on each plan from the constants', () => {
    const { container } = render(<PricingExtraMaps />);
    expect(container.textContent).toContain(`Every account has ${FREE_MAPS} maps free`);
    const rows = [...container.querySelectorAll('dl > div')];
    expect(rows.length).toBe(2);
    expect(rows[0].querySelector('dt').textContent).toBe(`On ${PLANS.FREE.name} and ${PLANS.REGULAR.name}`);
    expect(rows[0].querySelector('dd').textContent).toContain(`${extraPrice('REGULAR', 'MONTH')} a month`);
    expect(rows[0].querySelector('dd').textContent).toContain(`${extraPrice('REGULAR', 'YEAR')} a year`);
    expect(rows[1].querySelector('dt').textContent).toBe(`On ${PLANS.PREMIUM.name}`);
    expect(rows[1].querySelector('dd').textContent).toContain(extraPrice('PREMIUM', 'MONTH'));
    expect(rows[1].textContent).toContain('More, as it keeps videos.');
    // On the plans' tickets' lighter field paper (20 Dec 2026, the user's wish)
    for (const row of rows) expect(row.className).toContain('pricing-fields');
    // A ticket as Vs mode's card (19 Dec 2026, the user's wish: "these stamps need to be inside the
    // container and the design should have dashed lines like this example"): a dashed line under the
    // title, the round gold stamp whole in its own part behind a dashed line down the card
    const card = container.querySelector('section[data-pricing-extra-maps]');
    expect(card.className).toContain('atlas-card');
    expect(card.getAttribute('aria-labelledby')).toBe('pricing-extra-maps-heading');
    expect(card.querySelector('[data-pricing-line="across"]').className).toContain('border-dashed');
    const stampPart = card.querySelector('[data-pricing-line="down"]');
    expect(stampPart.className).toContain('sm:border-l-2');
    const stamp = stampPart.querySelector('[data-pricing-stamp="extra-maps"]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.getAttribute('class')).not.toContain('absolute');
  });

  it('draws the free maps as a gold label inside its sentence', () => {
    // 21 Dec 2026, the user's wish: "3 maps free needs to be highlighted or something so it stands out"
    const { container } = render(<PricingExtraMaps />);
    const label = container.querySelector('strong[data-free-maps]');
    expect(label.textContent).toBe(`${FREE_MAPS} maps free`);
    expect(label.className).toContain('bg-(--atlas-gold)');
    expect(label.className).toContain('whitespace-nowrap');
    // Still one sentence for screen readers and search engines
    expect(label.closest('p').textContent).toBe(extraMaps.intro);
  });
});

describe('PricingGifts', () => {
  it('prices the gifts from the constants and links to the gifts page', () => {
    const { container } = renderPage(<PricingGifts />);
    expect(container.textContent).toContain(price('REGULAR', 'YEAR'));
    expect(container.textContent).toContain(price('PREMIUM', 'YEAR'));
    const link = container.querySelector('a');
    expect(link.textContent).toBe('Give a year of travel');
    expect(link.getAttribute('href')).toBe('/gifts');
    // The same ticket as the extra maps', its stamp inside the card
    const card = container.querySelector('section[data-pricing-gifts]');
    expect(card.querySelector('[data-pricing-line="across"]')).toBeTruthy();
    const stamp = card.querySelector('[data-pricing-line="down"] [data-pricing-stamp="gift"]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
  });
});

describe('PricingCta', () => {
  it('starts a map for a visitor, shows the plan to someone signed in', () => {
    const visitor = renderPage(<PricingCta />);
    expect(visitor.container.querySelector('#pricing-cta-heading').textContent).toBe(pricingCta.title);
    // Ha Long Bay on its right (19 Dec 2026, the user's design), on the ticket every closing banner
    // is since 20 Dec 2026 (the user's wish), its own photo as its button goes to the plans
    expect(visitor.container.querySelector('[data-call-to-action]').classList.contains('stub-ticket')).toBe(true);
    const photo = visitor.container.querySelector('picture[data-call-to-action-photo="ha-long-bay"]');
    expect(photo.querySelector('img').getAttribute('src')).toContain('banner-ha-long-bay-1200.webp');
    expect(linkText(visitor.container)).toBe('Start your map');
    expect(visitor.container.querySelector('a').getAttribute('href')).toBe('/sign-up');
    visitor.unmount();
    const member = renderPage(<PricingCta />, { auth: signedIn() });
    expect(linkText(member.container)).toBe('See your plan');
    expect(member.container.querySelector('a').getAttribute('href')).toBe('/account');
  });
});

// 19 Dec 2026, the user's design and wish ("use a photo in a frame like we do on the about page"):
// About's top, the site's name between gold lines, "Choose your travel plan", two framed prints
describe('PricingHero', () => {
  it('is the page’s h1 over a gold swash, its line and intro, two framed prints, postmarks and three highlights', () => {
    const { container } = renderPage(<PricingHero />);
    expect(container.querySelector('h1#pricing-title').textContent).toBe('Choose your travel plan');
    expect(container.querySelector('h1 + [data-gold-swash]')).not.toBeNull();
    expect(container.textContent).toContain(pricingHero.tagline);
    expect(container.querySelector('#pricing-subtitle').textContent).toContain('Every map starts in Economy, free.');
    expect(container.textContent).toContain('My Planet View pricing');
    expect([...container.querySelectorAll('[data-pricing-highlights] li')].map((li) => li.textContent)).toEqual(pricingHero.highlights.map((item) => item.text));
    // Two prints, left then right, and two postmarks, all decorative
    const prints = container.querySelector('[data-pricing-prints]');
    expect(prints.getAttribute('aria-hidden')).toBe('true');
    expect([...prints.querySelectorAll('[data-pricing-print]')].map((print) => print.dataset.pricingPrint)).toEqual(['fanjingshan', 'trunk-bay']);
    // and two country stamps, each its print's country (22 Dec 2026, the user's wish: "a combination
    // of these country stamps and the little stamps"): China's for Fanjingshan, in the middle of the
    // left print's top edge, and the United States' for Trunk Bay, across their feet
    expect([...prints.querySelectorAll('[data-pricing-postmark]')].map((mark) => mark.dataset.pricingPostmark)).toEqual(['pass', 'plans']);
    expect([...prints.querySelectorAll('[data-pricing-hero-stamp]')].map((mark) => mark.dataset.pricingHeroStamp)).toEqual(['CN', 'US']);
    // On phones moved in diagonally towards the prints, as About's (20 Dec 2026, the user's wish)
    const place = (name) => prints.querySelector(`[data-pricing-postmark="${name}"]`).getAttribute('class').split(/\s+/);
    for (const part of HERO_POSTMARK_LEFT_INWARD.split(' ')) expect(place('pass')).toContain(part);
    for (const part of PLANS_POSTMARK.split(' ')) expect(place('plans')).toContain(part);
    // the right one where every hero's goes on a phone, and from sm higher, on the beach's sky and
    // frame, where its green reads (23 Dec 2026)
    expect(place('plans')).toEqual(expect.arrayContaining(['right-[7%]', 'top-[8%]', 'sm:top-[-11%]']));
    // "Boarding pass" in blue, "Travel plans" in green (23 Dec 2026, the user's wish)
    expect(place('pass')).toContain('postmark-blue');
    expect(place('plans')).toContain('postmark-green');
    const china = prints.querySelector('[data-pricing-hero-stamp="CN"]').getAttribute('class').split(/\s+/);
    expect(china).toEqual(expect.arrayContaining(['sm:left-[31%]', 'sm:top-[8%]', '-translate-x-1/2', '-translate-y-1/2', 'stamp-cream-in-dark']));
    expect(prints.querySelector('[data-pricing-hero-stamp="CN"]').textContent).toContain('CHINA');
    // Beijing a triangle, so the two city stamps differ (23 Dec 2026): three-cornered outlines
    expect(prints.querySelector('[data-pricing-hero-stamp="CN"] polygon').getAttribute('points')).toBe('0,-92 106,76 -106,76');
    expect(prints.querySelector('[data-pricing-hero-stamp="US"] polygon[points="0,-92 106,76 -106,76"]')).toBeNull();
    expect(prints.querySelector('[data-pricing-hero-stamp="US"]').getAttribute('class')).toContain('stamp-cream-in-dark');
    // 19 Dec 2026, the user's wish: Cradle Mountain is never to be used on the site again
    expect(container.innerHTML).not.toContain('tasmanian-wilderness');
  });
});

// 19 Dec 2026, the user's wish: "a travel ticket style", and "we dont recommend business class"
describe('the plans’ tickets', () => {
  it('each is a boarding pass: its fare class, its fields as rows, two tear lines and a stub with its stamp', () => {
    for (const id of ['FREE', 'REGULAR', 'PREMIUM']) {
      const { container, unmount } = renderPage(<PricingPlanCard ticket={ticket(id)} />);
      const article = container.querySelector(`article[data-plan-card="${id}"]`);
      expect(article.className).toContain('pricing-ticket');
      expect(article.querySelector('[data-fare-class]').textContent).toBe(`Fare class ${ticket(id).fareClass}`);
      // The fields on their own paper (19 Dec 2026, the user's wish: "a different colour to make
      // them pop"), the last thing in the ticket's top part, held to its foot
      const fieldBox = article.querySelector('header > [data-ticket-fields]');
      expect(fieldBox.className).toContain('pricing-fields');
      expect(fieldBox.className).toContain('self-end');
      expect(fieldBox.parentElement.lastElementChild).toBe(fieldBox);
      const rows = [...article.querySelectorAll('[data-ticket-fields] > div')];
      expect(rows.map((row) => [row.querySelector('dt').textContent, row.querySelector('dd').textContent])).toEqual(ticket(id).fields.map((field) => [field.label, field.value]));
      // A notch at each end of both tear lines, and the stub's stamp and barcode, all decorative
      expect(article.querySelectorAll('[data-ticket-notch][aria-hidden="true"]')).toHaveLength(4);
      expect(article.querySelector('[data-ticket-stub] [data-ticket-stamp]').dataset.ticketStamp).toBe(ticket(id).fareClass);
      expect(article.querySelector('[data-ticket-stub] [data-barcode]').closest('[aria-hidden="true"]')).not.toBeNull();
      // No photo on a ticket
      expect(article.querySelector('img, picture')).toBeNull();
      unmount();
    }
  });

  it('gives each plan its fare class, and its fields from the plans', () => {
    expect(planTickets.map((t) => t.fareClass)).toEqual(['Y', 'J', 'F']);
    expect(ticket('FREE').fields.map((field) => field.value)).toEqual(['30', 'Print copies', 'None']);
    expect(ticket('REGULAR').fields.map((field) => field.value)).toEqual(['200', 'Originals', 'None']);
    expect(ticket('PREMIUM').fields.map((field) => field.value)).toEqual(['1,000', 'Originals', '20']);
  });

  it('marks no plan over the others', () => {
    const { container } = renderPage(<PricingPlans />);
    expect(container.querySelectorAll('[data-plan-card]')).toHaveLength(3);
    expect(container.querySelector('[data-recommended], [data-recommended-tag]')).toBeNull();
    expect(container.textContent).not.toMatch(/recommended|most popular/i);
  });
});

// "Compare the plans at a glance" (19 Dec 2026, the user's design)
describe('PricingCompare', () => {
  it('is a table: the plans across its head with their prices, a row per difference', () => {
    const { container } = render(<PricingCompare yearly={{ FREE: null, REGULAR: 4799, PREMIUM: 6399 }} currency='GBP' />);
    expect(container.querySelector('#pricing-compare-heading').textContent).toBe('Compare the plans at a glance');
    const heads = [...container.querySelectorAll('thead th[data-compare-plan]')];
    expect(heads.map((th) => th.getAttribute('scope'))).toEqual(['col', 'col', 'col']);
    expect(heads.map((th) => th.textContent)).toEqual(['EconomyFree', 'Business£4.00 a monthpaid yearly', 'First Class£5.34 a monthpaid yearly']);
    // "What you get" as big as the plans' names (21 Dec 2026, the user's wish)
    const whatYouGet = container.querySelector('thead th[data-compare-heading] span span');
    expect(whatYouGet.textContent).toBe('What you get');
    expect(`block ${whatYouGet.className}`).toBe(heads[0].querySelector('span').className);
    // On a phone narrower than about 385px only as small as "Economy" needs to fit its column
    // (24 Dec 2026, the user's wish: at 320 it ran out)
    expect(whatYouGet.className.split(' ')).toContain('text-[length:min(0.7rem,2.9vw)]');
    const rows = [...container.querySelectorAll('tbody tr')];
    expect(rows.map((tr) => tr.dataset.compareRow)).toEqual(compareRows.map((row) => row.id));
    for (const tr of rows) {
      expect(tr.querySelector('th').getAttribute('scope')).toBe('row');
      expect(tr.querySelectorAll('td')).toHaveLength(3);
    }
    expect(container.querySelector('caption').textContent).toBe('What each plan gives, side by side');
  });

  it('takes its numbers from the plans, and says a tick and a dash in words', () => {
    const { container } = render(<PricingCompare />);
    const row = (id) => [...container.querySelectorAll(`[data-compare-row="${id}"] td`)].map((td) => td.textContent);
    expect(row('photos')).toEqual(['30', '200', '1,000']);
    expect(row('slideshows')).toEqual(['2', '25', '100']);
    expect(row('videos')).toEqual(['Not included', 'Not included', '20 of each country']);
    expect(row('ads-you')).toEqual(['Not included', 'Included', 'Included']);
    expect(row('extra-map')).toEqual([`${extraPrice('FREE', 'MONTH')} a month`, `${extraPrice('REGULAR', 'MONTH')} a month`, `${extraPrice('PREMIUM', 'MONTH')} a month`]);
    // The site's words have no dashes: a missing thing is an icon, its words for screen readers only
    expect(container.textContent).not.toMatch(/[—–]/);
    // With no prices given, each plan's usual one
    expect(container.querySelector('[data-compare-plan="REGULAR"]').textContent).toBe(`Business${perMonth('REGULAR')} a monthpaid yearly`);
    expect(container.querySelector('[data-compare-plan="FREE"]').textContent).toBe('EconomyFree');
  });

  it('PricingPlans puts the cards’ prices in its head, the founding ones while places are left', async () => {
    getFoundingOffer.mockResolvedValue({ founding: FOUNDING });
    const { container } = renderPage(<PricingPlans currency='GBP' />);
    expect(container.querySelector('[data-compare-plan="REGULAR"]').textContent).toBe('Business£4.00 a monthpaid yearly');
    await waitFor(() => expect(container.querySelector('[data-compare-plan="REGULAR"]').textContent).toBe('Business£3.00 a monthpaid yearly'));
    expect(container.querySelector('[data-compare-plan="PREMIUM"]').textContent).toBe('First Class£4.00 a monthpaid yearly');
    expect(container.querySelector('[data-compare-plan="FREE"]').textContent).toBe('EconomyFree');
  });
});

describe('PricingChoose', () => {
  it('says who each plan suits, in a card each with its h3', () => {
    const { container } = render(<PricingChoose />);
    expect(container.querySelector('#pricing-choose-heading').textContent).toBe('Which plan is right for you?');
    expect(container.textContent).toContain(choosePlan.intro);
    const cards = [...container.querySelectorAll('[data-choose-plan]')];
    expect(cards.map((li) => li.dataset.choosePlan)).toEqual(['FREE', 'REGULAR', 'PREMIUM']);
    expect(cards.map((li) => li.querySelector('h3').textContent)).toEqual([
      'Economy, if you’re starting out',
      'Business, for the photos you keep',
      'First Class, for the whole journey',
    ]);
    expect(cards[1].textContent).toContain('200 of each country');
  });

  // 20 Dec 2026, the user's wish: "these need restyling as well", in the page's ticket style
  it('makes each plan a ticket: its stamp, fare class and barcode over its title, then a tear line and its words', () => {
    const { container } = render(<PricingChoose />);
    const cards = [...container.querySelectorAll('[data-choose-plan]')];
    expect(cards.map((li) => li.querySelector('[data-choose-fare]').textContent)).toEqual(['Fare class Y', 'Fare class J', 'Fare class F']);
    for (const card of cards) {
      expect(card.classList.contains('pricing-ticket')).toBe(true);
      // The three share their parent's rows from lg, so the tear lines line up
      expect(card.className).toContain('lg:grid-rows-subgrid');
      const head = card.querySelector('[data-choose-head]');
      expect(head.querySelector('[data-ticket-icon] svg')).toBeTruthy();
      expect(head.querySelector('[data-ticket-icon]').getAttribute('aria-hidden')).toBe('true');
      expect(head.querySelector('[data-barcode]').getAttribute('aria-hidden')).toBe('true');
      const words = card.querySelector('[data-choose-words]');
      expect(words.className).toContain('border-dashed');
      expect(words.querySelectorAll('[data-ticket-notch]')).toHaveLength(2);
      expect(words.previousElementSibling.querySelector('h3')).toBeTruthy();
    }
  });
});

// 19 Dec 2026, the user's wish: "we have a faq design on the faq page"
describe('PricingQuestions', () => {
  it('is the FAQ page’s card and rows, every answer in the first render, and links to the FAQ’s plans', () => {
    const { container } = renderPage(<PricingQuestions />);
    const card = container.querySelector('section[data-pricing-questions]');
    expect(card.className).toContain('atlas-card');
    expect(card.hasAttribute('data-faq-card')).toBe(true);
    expect(container.querySelector('#pricing-questions-heading').textContent).toBe('Questions about the plans');
    expect(card.textContent).toContain(`${pricingQuestions.items.length} questions`);
    const items = [...container.querySelectorAll('[data-pricing-question] article.faq-question')];
    expect(items.map((item) => item.querySelector('h3').textContent)).toEqual(pricingQuestions.items.map((item) => item.question));
    // Closed, but every answer is in the HTML for search engines
    expect(items.map((item) => item.querySelector('[data-faq-answer]').textContent)).toEqual(pricingQuestions.items.map((item) => item.answer));
    expect(items.every((item) => item.dataset.open === 'false')).toBe(true);
    expect(items.map((item) => item.id)).toEqual(pricingQuestions.items.map((item) => `faq-pricing-${item.id}`));
    const link = [...container.querySelectorAll('a')].at(-1);
    expect(link.textContent).toBe('Read the FAQ on plans and prices');
    expect(link.getAttribute('href')).toBe('/faq#faq-plans');
  });

  it('opens one answer at a time, and closes it again', () => {
    const { container } = renderPage(<PricingQuestions />);
    const buttons = [...container.querySelectorAll('[data-pricing-question] h3 button')];
    fireEvent.click(buttons[0]);
    expect(buttons[0].getAttribute('aria-expanded')).toBe('true');
    fireEvent.click(buttons[2]);
    expect(buttons[0].getAttribute('aria-expanded')).toBe('false');
    expect(buttons[2].getAttribute('aria-expanded')).toBe('true');
    fireEvent.click(buttons[2]);
    expect(buttons[2].getAttribute('aria-expanded')).toBe('false');
  });
});

// A special offer the signed-in account was sent (HISTORY.md job 22)
describe('a special offer on the Pricing page', () => {
  const DEAL = { id: 'deal-1', percentOff: 25, endsAt: '2027-03-17T00:00:00.000Z', prices: FOUNDING.prices };

  it('a paid card shows the offer’s fares, the usual yearly one as a month struck through', () => {
    const { container } = renderPage(<PricingPlanCard ticket={ticket('PREMIUM')} currency='GBP' deal={DEAL} />);
    expect(container.querySelector('[data-ticket-per-month]').textContent).toBe('£4.00a month, paid yearly£5.34');
    expect(container.textContent).toContain('Billed £47.99 a year');
    expect(container.textContent).toContain('or £5.99 paid monthly');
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

// Prices in the visitor's currency (docs/API.md "Prices in your currency"): every price on the
// page follows the `currency` it's given; with none, DEFAULT_CURRENCY's, as pre-rendered
describe('the Pricing page in another currency', () => {
  it('a card, the comparison, extra maps, gifts, the small print and the questions all use it', () => {
    const card = renderPage(<PricingPlanCard ticket={ticket('REGULAR')} currency='EUR' />);
    expect(card.container.textContent).toContain(`${perMonth('REGULAR', 'EUR')}a month, paid yearly`);
    expect(card.container.textContent).toContain(`Billed ${formatPrice(planPrice('REGULAR', 'YEAR', 'EUR'), 'EUR')} a year`);
    expect(card.container.textContent).toContain(`or ${formatPrice(planPrice('REGULAR', 'MONTH', 'EUR'), 'EUR')} paid monthly`);
    expect(card.container.textContent).not.toContain('$');
    card.unmount();

    const compare = render(<PricingCompare currency='CAD' />);
    expect(compare.container.querySelector('[data-compare-plan="PREMIUM"]').textContent).toBe(`First Class${perMonth('PREMIUM', 'CAD')} a monthpaid yearly`);
    expect(compare.container.querySelector('[data-compare-row="extra-map"] td').textContent).toBe(`${formatPrice(extraMapPrice('FREE', 'MONTH', 'CAD'), 'CAD')} a month`);
    compare.unmount();

    const maps = render(<PricingExtraMaps currency='AUD' />);
    expect(maps.container.querySelector('dl > div dd').textContent).toContain(formatPrice(extraMapPrice('REGULAR', 'MONTH', 'AUD'), 'AUD'));
    maps.unmount();

    const gifts = renderPage(<PricingGifts currency='GBP' />);
    expect(gifts.container.textContent).toContain(formatPrice(planPrice('PREMIUM', 'YEAR', 'GBP'), 'GBP'));
    gifts.unmount();

    const every = render(<PricingEveryPlan currency='EUR' />);
    expect(every.container.textContent).toContain('Prices are in euros.');
    every.unmount();

    const questions = renderPage(<PricingQuestions currency='GBP' />);
    expect(questions.container.textContent).toContain(`Each extra map is ${formatPrice(extraMapPrice('REGULAR', 'MONTH', 'GBP'), 'GBP')} a month`);
  });

  it('with none given, the default currency’s, named in the small print', () => {
    const { container } = render(<PricingEveryPlan />);
    expect(container.textContent).toContain('Prices are in US dollars.');
    expect(pricingNotes.at(-1).text).toContain('Prices are in US dollars.');
  });
});
