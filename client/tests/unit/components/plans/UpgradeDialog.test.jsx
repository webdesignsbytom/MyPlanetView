// The upgrade dialog (components/plans/UpgradeDialog.jsx; 7 Dec 2026, the user's wish: one
// dialog wherever a plan's limit is hit), through its host and hook as the site uses them:
// what was hit, what each higher plan gives, "Try … free" and "Choose …", the owner against
// anyone else, the free Economy maps and First Class.
import React from 'react';
import { beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import UpgradeDialogHost from '@/components/plans/UpgradeDialogHost';
import useUpgradeDialog, { UpgradeMapContext, upgradeMapOf } from '@/hooks/useUpgradeDialog';
import { getBilling, startCheckout, startTrial } from '@/api/plansApi';
import { goToUrl } from '@/utils/plans/billing';
import { onPlanChanged } from '@/utils/plans/planEvents';
import { trackCheckoutStarted, trackTrialCheckout, trackTrialStarted, trackUpgradeChosen, trackUpgradeShown } from '@/utils/analytics/siteActions';
import { PLANS, formatPrice, planPrice } from '@/utils/constants/plans';
import { renderPage, signedIn } from '../../pages/renderPage';

vi.mock('@/api/plansApi', () => ({ getBilling: vi.fn(), startCheckout: vi.fn(), startTrial: vi.fn() }));
vi.mock('@/utils/plans/billing', async (importOriginal) => ({ ...(await importOriginal()), goToUrl: vi.fn() }));
vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({
  ...(await importOriginal()),
  trackUpgradeShown: vi.fn(),
  trackUpgradeChosen: vi.fn(),
  trackTrialStarted: vi.fn(),
  trackTrialCheckout: vi.fn(),
  trackCheckoutStarted: vi.fn(),
}));

const billing = (over = {}) => ({
  plan: 'FREE',
  source: 'FREE',
  status: null,
  trials: ['REGULAR', 'PREMIUM'],
  trial: null,
  paymentsEnabled: true,
  prices: { plans: { REGULAR: PLANS.REGULAR.price, PREMIUM: PLANS.PREMIUM.price } },
  ...over,
});
const OWNER_MAP = { mapPlan: 'FREE', tier: 'PLAN', isOwner: true, ownerName: 'Charlie Reid' };

// A page under the host: its button opens the dialog for `limit` with `numbers`
function Opener({ limit, numbers }) {
  const upgrade = useUpgradeDialog();
  return (
    <button type='button' onClick={() => upgrade.open(limit, numbers)}>
      Open it
    </button>
  );
}

function open(limit, numbers = {}, { map = OWNER_MAP } = {}) {
  const view = renderPage(
    <UpgradeDialogHost>
      <UpgradeMapContext.Provider value={map}>
        <Opener limit={limit} numbers={numbers} />
      </UpgradeMapContext.Provider>
    </UpgradeDialogHost>,
    { auth: signedIn() },
  );
  fireEvent.click(screen.getByText('Open it'));
  return view;
}
const dialog = () => document.querySelector('[role="dialog"]');
const plansShown = () => [...document.querySelectorAll('[data-upgrade-plan]')].map((el) => el.dataset.upgradePlan);

// The host loads the dialog lazily: load it once first, so no test's wait pays for it (on a
// busy machine its first load took past the waits: 26 Dec 2026, a full run)
beforeAll(async () => {
  await import('@/components/plans/UpgradeDialog');
}, 60_000);

beforeEach(() => {
  vi.clearAllMocks();
  getBilling.mockResolvedValue(billing());
});

describe('an owner at a limit', () => {
  it('Economy at France’s 30 photos: what was hit, then Business and First Class, each to try or choose', async () => {
    open('photosPerCountry', { used: 30, max: 30, place: 'FR' });
    await waitFor(() => expect(plansShown()).toEqual(['REGULAR', 'PREMIUM']));
    expect(dialog().querySelector('h2, [id]').textContent).toBeTruthy();
    expect(dialog().textContent).toContain('France is full');
    expect(dialog().textContent).toContain('30 of 30 photos of France on this map.');
    expect(dialog().textContent).toContain('200 photos of each country.');
    expect(dialog().textContent).toContain('1,000 photos of each country.');
    // Yearly to start with, each price as its month (19 Dec 2026, the user’s wish: the yearly price first)
    expect(dialog().querySelector('input[name="upgrade-interval"][value="YEAR"]').checked).toBe(true);
    expect(dialog().querySelector('[data-upgrade-price="REGULAR"]').textContent).toBe(
      `£4.00 a month, paid yearly (${formatPrice(planPrice('REGULAR', 'YEAR', 'GBP'), 'GBP')} a year)`,
    );
    expect(screen.getByText('Try Business free')).toBeTruthy();
    expect(screen.getByText('Try First Class free')).toBeTruthy();
    expect(screen.getByText('Choose Business')).toBeTruthy();
    expect(dialog().textContent).toContain('charged to your card when they end unless you cancel first');
    expect(dialog().textContent).not.toMatch(/no card/i);
    expect(trackUpgradeShown).toHaveBeenCalledWith('photosPerCountry');
  });

  // A creator's promo code (9 Dec 2026): the trial it starts is the code's 60 days
  it('says a creator’s code makes the trial 60 days', async () => {
    getBilling.mockResolvedValue(billing({ promoTrial: { code: 'SAMTRAVELS', days: 60 } }));
    open('photosPerCountry', { used: 30, max: 30, place: 'FR' });
    await waitFor(() => expect(dialog().textContent).toContain('60 days free, then the plan’s price'));
    expect(dialog().textContent).not.toContain('30 days free');
  });

  // A trial takes a card (7 Dec 2026): Stripe's Checkout
  it('a trial goes to Stripe’s Checkout for the card', async () => {
    startTrial.mockResolvedValue({ url: 'https://checkout.example/trial' });
    open('photosPerCountry', { used: 30, max: 30, place: 'FR' });
    fireEvent.click(await screen.findByText('Try Business free'));
    await waitFor(() => expect(goToUrl).toHaveBeenCalledWith('https://checkout.example/trial'));
    expect(startTrial).toHaveBeenCalledWith('REGULAR', 'YEAR');
    expect(trackUpgradeChosen).toHaveBeenCalledWith('photosPerCountry', 'try', 'REGULAR');
    // Counted as started once back from Checkout with the card given
    expect(trackTrialCheckout).toHaveBeenCalledWith('REGULAR', 'dialog', 'YEAR');
    expect(trackTrialStarted).not.toHaveBeenCalled();
    expect(screen.getByText('Try Business free').closest('button').disabled).toBe(true);
  });

  it('a Business member’s trial starts at once: says so, and tells the page its plan changed', async () => {
    const heard = vi.fn();
    const stop = onPlanChanged(heard);
    // Paying monthly: the dialog starts on the account’s own interval
    getBilling.mockResolvedValue(billing({ plan: 'REGULAR', source: 'STRIPE', status: 'active', interval: 'MONTH', trials: ['PREMIUM'] }));
    startTrial.mockResolvedValue({
      billing: billing({ plan: 'PREMIUM', source: 'STRIPE', status: 'trialing', trials: [], trial: { plan: 'PREMIUM', endsAt: '2027-01-06T08:00:00.000Z', daysLeft: 30, interval: 'MONTH' } }),
    });
    open('videos', {}, { map: { ...OWNER_MAP, mapPlan: 'REGULAR' } });
    fireEvent.click(await screen.findByText('Try First Class free'));
    expect(await screen.findByText('First Class is yours free until 6 Jan 2027. Then £7.99 a month, unless you change plan or cancel before then.')).toBeTruthy();
    expect(goToUrl).not.toHaveBeenCalled();
    expect(startTrial).toHaveBeenCalledWith('PREMIUM', 'MONTH');
    expect(trackTrialStarted).toHaveBeenCalledWith('PREMIUM', 'dialog', 'MONTH');
    expect(heard).toHaveBeenCalledTimes(1);
    expect(plansShown()).toEqual([]);
    fireEvent.click(screen.getByText('Carry on'));
    await waitFor(() => expect(dialog()).toBeNull());
    stop();
  });

  it('says why a trial couldn’t start', async () => {
    startTrial.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Please verify your email first.' }));
    open('photosPerCountry', { used: 30, max: 30 });
    fireEvent.click(await screen.findByText('Try First Class free'));
    expect(await screen.findByText('Please verify your email first.')).toBeTruthy();
  });

  it('a Business member sees only First Class', async () => {
    getBilling.mockResolvedValue(billing({ plan: 'REGULAR', source: 'STRIPE', status: 'active', trials: ['PREMIUM'] }));
    open('photosPerCountry', { used: 200, max: 200, place: 'IT' }, { map: { ...OWNER_MAP, mapPlan: 'REGULAR' } });
    await waitFor(() => expect(plansShown()).toEqual(['PREMIUM']));
    expect(screen.getByText('Try First Class free')).toBeTruthy();
    expect(screen.queryByText('Try Business free')).toBeNull();
    // A subscription changes on the account page, where Stripe's proration is explained
    expect(screen.getByText('Choose First Class').closest('a').getAttribute('href')).toBe('/account#account-plan-heading');
  });

  it('Choose, with no subscription, goes to Stripe’s Checkout', async () => {
    startCheckout.mockResolvedValue({ url: 'https://checkout.example/x' });
    getBilling.mockResolvedValue(billing({ trials: [] }));
    open('videos');
    await waitFor(() => expect(plansShown()).toEqual(['PREMIUM']));
    expect(screen.queryByText('Try First Class free')).toBeNull();
    fireEvent.click(screen.getByText('Choose First Class'));
    await waitFor(() => expect(goToUrl).toHaveBeenCalledWith('https://checkout.example/x'));
    expect(startCheckout).toHaveBeenCalledWith({ plan: 'PREMIUM', interval: 'YEAR' });
    expect(dialog().textContent).toContain('Videos are part of First Class');
  });

  it('monthly chosen: its prices, and Checkout monthly', async () => {
    startCheckout.mockResolvedValue({ url: 'https://checkout.example/m' });
    getBilling.mockResolvedValue(billing({ trials: [] }));
    open('videos');
    await waitFor(() => expect(plansShown()).toEqual(['PREMIUM']));
    fireEvent.click(dialog().querySelector('input[name="upgrade-interval"][value="MONTH"]'));
    expect(dialog().querySelector('[data-upgrade-price="PREMIUM"]').textContent).toBe(`${formatPrice(planPrice('PREMIUM', 'MONTH', 'GBP'), 'GBP')} a month`);
    fireEvent.click(screen.getByText('Choose First Class'));
    await waitFor(() => expect(goToUrl).toHaveBeenCalledWith('https://checkout.example/m'));
    expect(startCheckout).toHaveBeenCalledWith({ plan: 'PREMIUM', interval: 'MONTH' });
  });

  it('with payments off, nothing to buy or try', async () => {
    getBilling.mockResolvedValue(billing({ paymentsEnabled: false }));
    open('photoShows', { used: 2, max: 2 });
    await waitFor(() => expect(plansShown()).toEqual(['REGULAR', 'PREMIUM']));
    expect(screen.queryByText('Try Business free')).toBeNull();
    expect(screen.queryByText('Choose Business')).toBeNull();
    expect(dialog().textContent).not.toContain('charged to your card');
    expect(dialog().textContent).toContain('2 of 2 slideshows saved on this map.');
  });

  it('First Class: the words alone', async () => {
    getBilling.mockResolvedValue(billing({ plan: 'PREMIUM', trials: [] }));
    open('photosPerCountry', { used: 1000, max: 1000 }, { map: { ...OWNER_MAP, mapPlan: 'PREMIUM' } });
    expect(await screen.findByText(/First Class is our top plan/)).toBeTruthy();
    expect(plansShown()).toEqual([]);
    expect(screen.queryByText(/^Try /)).toBeNull();
  });

  it('the account’s own limit (a postcard’s front) goes by the account’s plan', async () => {
    getBilling.mockResolvedValue(billing({ plan: 'FREE' }));
    open('postcardFront', { account: true }, { map: null });
    await waitFor(() => expect(plansShown()).toEqual(['REGULAR', 'PREMIUM']));
    expect(dialog().textContent).toContain('Famous landmarks and your own photos on postcards.');
  });

  // "No ads with Business" under an ad (9 Dec 2026): the viewer's own plan, even on someone
  // else's map (a viewer who pays sees no ads anywhere), so never "ask the owner"
  it('no ads: the account’s plan, on anyone’s map', async () => {
    getBilling.mockResolvedValue(billing({ plan: 'FREE' }));
    open('ads', { account: true }, { map: { mapPlan: 'FREE', tier: 'PLAN', isOwner: false, ownerName: 'Charlie Reid' } });
    await waitFor(() => expect(plansShown()).toEqual(['REGULAR', 'PREMIUM']));
    expect(dialog().textContent).toContain('No ads with Business or First Class');
    expect(dialog().textContent).toContain('after every 12 photos');
    expect(dialog().textContent).toContain('No ads, on any map you open.');
    expect(dialog().querySelector('[data-upgrade-ask-owner]')).toBeNull();
    expect(screen.getByText('Try Business free')).toBeTruthy();
    expect(trackUpgradeShown).toHaveBeenCalledWith('ads');
  });
});

// The founding members' price (docs/API.md "Founding members' price")
describe("an owner at a limit, with the founding members' price", () => {
  const OFFER = { places: 250, prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } };

  it('shows each plan at it, the usual price struck through, and the places left', async () => {
    getBilling.mockResolvedValue(billing({ founding: { ...OFFER, left: 7, standing: null, since: null, applies: true } }));
    open('photosPerCountry', { used: 30, max: 30, place: 'FR' });
    await waitFor(() => expect(plansShown()).toEqual(['REGULAR', 'PREMIUM']));
    expect(dialog().querySelector('[data-founding-offer]').textContent).toBe(
      'Founding members’ price: 7 of 250 places left. For the first 250 members. Keep it for as long as you keep paying.',
    );
    expect(dialog().querySelector('[data-founding-price="REGULAR"]').textContent).toBe('£4.00 £3.00 a month, paid yearly (£35.99 a year), usually £47.99 a year');
    expect(dialog().querySelector('[data-founding-price="PREMIUM"] strong').textContent).toBe('£4.00 a month, paid yearly (£47.99 a year)');
  });

  it('a Checkout is counted at the founding price, in the prices’ currency', async () => {
    const prices = { currency: 'GBP', plans: { REGULAR: PLANS.REGULAR.price, PREMIUM: PLANS.PREMIUM.price } };
    getBilling.mockResolvedValue(billing({ trials: [], prices, founding: { ...OFFER, left: 7, standing: null, since: null, applies: true } }));
    startCheckout.mockResolvedValue({ url: 'https://checkout.example/plan' });
    open('photosPerCountry', { used: 30, max: 30, place: 'FR' });
    fireEvent.click(await screen.findByText('Choose Business'));
    await waitFor(() => expect(goToUrl).toHaveBeenCalledWith('https://checkout.example/plan'));
    expect(trackCheckoutStarted).toHaveBeenCalledTimes(1);
    expect(trackCheckoutStarted).toHaveBeenCalledWith({ item: 'plan', plan: 'REGULAR', interval: 'YEAR', pence: 3599, currency: 'GBP' });
  });

  it('a founding member is told it’s theirs on any plan', async () => {
    getBilling.mockResolvedValue(
      billing({ plan: 'REGULAR', source: 'STRIPE', status: 'active', trials: [], founding: { ...OFFER, left: 0, standing: 'MEMBER', since: '2026-12-09T10:00:00.000Z', applies: true } }),
    );
    open('photosPerCountry', { used: 200, max: 200, place: 'FR' }, { map: { ...OWNER_MAP, mapPlan: 'REGULAR' } });
    await waitFor(() => expect(plansShown()).toEqual(['PREMIUM']));
    expect(dialog().querySelector('[data-founding-offer="member"]').textContent).toContain('Founding members’ price: yours on any plan.');
    expect(dialog().querySelector('[data-founding-price="PREMIUM"] strong').textContent).toBe('£4.00 a month, paid yearly (£47.99 a year)');
  });

  it('none left: the usual prices, and nothing said', async () => {
    getBilling.mockResolvedValue(billing({ founding: { ...OFFER, left: 0, standing: null, since: null, applies: false } }));
    open('photosPerCountry', { used: 30, max: 30, place: 'FR' });
    await waitFor(() => expect(plansShown()).toEqual(['REGULAR', 'PREMIUM']));
    expect(dialog().querySelector('[data-founding-offer]')).toBe(null);
    expect(dialog().querySelector('[data-founding-price]')).toBe(null);
    expect(dialog().textContent).toContain('£4.00 a month, paid yearly (£47.99 a year)');
  });
});

describe('anyone else', () => {
  it('an editor on someone else’s map is told to ask the owner, and offered nothing to buy', async () => {
    open('photosPerCountry', { used: 30, max: 30, place: 'FR' }, { map: { ...OWNER_MAP, isOwner: false, ownerName: 'Sam' } });
    expect(await screen.findByText('A map’s plan is its owner’s. Ask Sam, the map’s owner, if they’d like to upgrade it.')).toBeTruthy();
    expect(getBilling).not.toHaveBeenCalled();
    expect(plansShown()).toEqual([]);
    expect(screen.getByText('Compare the plans').getAttribute('href')).toBe('/pricing');
  });

  it('one of the free Economy maps says how to move it onto the plan', async () => {
    open('photosPerCountry', { used: 30, max: 30 }, { map: { ...OWNER_MAP, tier: 'ECONOMY' } });
    expect(await screen.findByText(/one of your two free maps/)).toBeTruthy();
    expect(plansShown()).toEqual([]);
  });

  it('Compare the plans is counted and closes it', async () => {
    open('photosPerCountry', { used: 30, max: 30 });
    fireEvent.click(await screen.findByText('Compare the plans'));
    expect(trackUpgradeChosen).toHaveBeenCalledWith('photosPerCountry', 'compare');
    await waitFor(() => expect(dialog()).toBeNull());
  });
});

describe('useUpgradeDialog', () => {
  function FromError({ err }) {
    const upgrade = useUpgradeDialog();
    return (
      <button type='button' onClick={() => upgrade.fromError(err)}>
        Refused
      </button>
    );
  }
  const refuse = (err) => {
    const view = renderPage(
      <UpgradeDialogHost>
        <UpgradeMapContext.Provider value={OWNER_MAP}>
          <FromError err={err} />
        </UpgradeMapContext.Provider>
      </UpgradeDialogHost>,
      { auth: signedIn() },
    );
    fireEvent.click(screen.getByText('Refused'));
    return view;
  };

  it('opens for a refusal that names its limit, with the server’s words', async () => {
    refuse(Object.assign(new Error('x'), { friendlyMessage: '200 of 200 photos of Spain on this map.', planLimit: { limit: 'photosPerCountry', used: 200, max: 200 } }));
    expect(await screen.findByText('200 of 200 photos of Spain on this map.')).toBeTruthy();
  });

  it('never for an extra map (its own dialog) or a refusal with no limit', async () => {
    const first = refuse(Object.assign(new Error('x'), { planLimit: { limit: 'extraMap', used: 3, max: 3 } }));
    first.unmount();
    refuse(new Error('plain'));
    await new Promise((resolve) => setTimeout(resolve, 50));
    expect(dialog()).toBeNull();
  });

  it('upgradeMapOf reads the map reply, else its upload rules', () => {
    expect(upgradeMapOf({ plan: { id: 'REGULAR' }, tier: 'PLAN', ownerName: 'Sam' }, { isOwner: true })).toEqual({
      mapPlan: 'REGULAR',
      tier: 'PLAN',
      isOwner: true,
      ownerName: 'Sam',
    });
    expect(upgradeMapOf(null, { uploadRules: { plan: 'FREE', tier: 'ECONOMY' } })).toEqual({
      mapPlan: 'FREE',
      tier: 'ECONOMY',
      isOwner: false,
      ownerName: null,
    });
  });
});

// A special offer the account was sent (HISTORY.md job 22)
describe('an owner at a limit, with a special offer running', () => {
  const DEAL = { id: 'deal-1', percentOff: 25, endsAt: '2027-03-17T00:00:00.000Z', prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } };

  it('shows each plan at it, the usual price struck through, and its last day', async () => {
    getBilling.mockResolvedValue(billing({ deal: DEAL }));
    open('photosPerCountry', { used: 30, max: 30, place: 'FR' });
    await waitFor(() => expect(plansShown()).toEqual(['REGULAR', 'PREMIUM']));
    expect(dialog().querySelector('[data-deal-offer="25"]').textContent).toBe(
      'Your special offer: 25% off Business or First Class, for as long as you keep it. Until Tuesday 16 March.',
    );
    expect(dialog().querySelector('[data-deal-price="REGULAR"]').textContent).toBe('£4.00 £3.00 a month, paid yearly (£35.99 a year), usually £47.99 a year');
    expect(dialog().querySelector('[data-founding-price]')).toBe(null);
  });
});
