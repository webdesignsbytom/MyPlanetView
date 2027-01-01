import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, screen, waitFor } from '@testing-library/react';
import WelcomePlanPage from '@/pages/onboarding/WelcomePlanPage';
import { getBilling, startCheckout, startTrial } from '@/api/plansApi';
import { goToUrl } from '@/utils/plans/billing';
import { trackCheckoutStarted, trackTrialCheckout } from '@/utils/analytics/siteActions';
import { WELCOME_PLAN_PAGE_URL } from '@/utils/constants/routes';
import { elsewhere, headings, onlyMain, renderPage, signedIn } from '../renderPage';

vi.mock('@/api/plansApi', async (importOriginal) => ({
  ...(await importOriginal()),
  getBilling: vi.fn(),
  startCheckout: vi.fn(),
  startTrial: vi.fn(),
}));
vi.mock('@/utils/plans/billing', async (importOriginal) => ({ ...(await importOriginal()), goToUrl: vi.fn() }));
vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({
  ...(await importOriginal()),
  trackCheckoutStarted: vi.fn(),
  trackTrialCheckout: vi.fn(),
}));

// A new account as GET /billing has it: Economy, both trials open, payments on
const NEW = {
  plan: 'FREE',
  source: 'NONE',
  status: null,
  interval: null,
  paymentsEnabled: true,
  trials: ['REGULAR', 'PREMIUM'],
  promoTrial: null,
  inviteOffer: null,
  founding: null,
  currency: 'GBP',
};

const open = (at = WELCOME_PLAN_PAGE_URL, user = {}) => renderPage(<WelcomePlanPage />, { path: WELCOME_PLAN_PAGE_URL, at, auth: signedIn(user) });
const plans = () => [...document.querySelectorAll('li[data-plan-choice]')].map((li) => li.getAttribute('data-plan-choice'));

beforeEach(() => {
  vi.clearAllMocks();
});

// 25 Dec 2026, the user's wish: pick a plan straight after sign-up and go on to pay
describe('WelcomePlanPage', { timeout: 20000 }, () => {
  it('has one main and one h1, with the plans’ loading stamp', () => {
    getBilling.mockReturnValue(new Promise(() => {}));
    open();
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('welcome-plan-heading');
    expect(main.getAttribute('aria-describedby')).toBe('welcome-plan-intro');
    expect(headings()).toEqual(['Choose your plan']);
    // No stub on this pass (25 Dec 2026, the user's wish): one column, no barcode
    const pass = main.querySelector('article');
    expect(pass.className).not.toMatch(/grid-cols-\[minmax\(0,1fr\)_9/);
    expect(pass.querySelector('[data-barcode], .atlas-barcode')).toBeNull();
    expect(pass.textContent).not.toMatch(/Gate:|Seat:/);
    const busy = main.querySelector('[data-panel-busy]');
    expect(busy.querySelector('p').textContent).toBe('Loading the plans…');
    expect(main.querySelector('.animate-spin')).toBeNull();
  });

  it('offers Economy, Business and First Class; Economy goes on to the map’s setup', async () => {
    getBilling.mockResolvedValue(NEW);
    open();
    await waitFor(() => expect(plans()).toEqual(['FREE', 'REGULAR', 'PREMIUM']));
    expect(screen.getByText(/then come back to set up your map\./)).toBeTruthy();
    fireEvent.click(screen.getByText('Carry on with Economy'));
    await waitFor(() => expect(elsewhere()?.getAttribute('data-elsewhere')).toBe('/welcome'));
    expect(startCheckout).not.toHaveBeenCalled();
    expect(startTrial).not.toHaveBeenCalled();
  });

  it('a trial goes to Stripe’s Checkout, saying it’s from sign-up, paid yearly to start with', async () => {
    getBilling.mockResolvedValue(NEW);
    startTrial.mockResolvedValue({ url: 'https://checkout.stripe.test/trial' });
    open();
    fireEvent.click(await screen.findByText('Try Business free'));
    await waitFor(() => expect(goToUrl).toHaveBeenCalledWith('https://checkout.stripe.test/trial'));
    expect(startTrial).toHaveBeenCalledWith('REGULAR', 'YEAR', { from: 'sign-up' });
    expect(trackTrialCheckout).toHaveBeenCalledWith('REGULAR', 'sign-up', 'YEAR');
  });

  it('paying now goes to Stripe’s Checkout on the interval chosen', async () => {
    getBilling.mockResolvedValue(NEW);
    startCheckout.mockResolvedValue({ url: 'https://checkout.stripe.test/pay' });
    open();
    await screen.findByText('Upgrade to First Class');
    fireEvent.click(screen.getByText('Monthly'));
    fireEvent.click(screen.getByText('Upgrade to First Class'));
    await waitFor(() => expect(goToUrl).toHaveBeenCalledWith('https://checkout.stripe.test/pay'));
    expect(startCheckout).toHaveBeenCalledWith({ plan: 'PREMIUM', interval: 'MONTH', from: 'sign-up' });
    expect(trackCheckoutStarted).toHaveBeenCalledWith(expect.objectContaining({ item: 'plan', plan: 'PREMIUM', interval: 'MONTH', currency: 'GBP' }));
  });

  // Back from Stripe with the back button: the browser may show the page as it was left
  it('is ready again when the browser brings it back from its back-forward cache', async () => {
    getBilling.mockResolvedValue(NEW);
    startTrial.mockResolvedValue({ url: 'https://checkout.stripe.test/trial' });
    open();
    fireEvent.click(await screen.findByText('Try Business free'));
    await waitFor(() => expect(goToUrl).toHaveBeenCalled());
    const economy = () => screen.getByText('Carry on with Economy').closest('button');
    expect(economy().disabled).toBe(true);
    // A fresh load (not from the cache) changes nothing
    act(() => window.dispatchEvent(Object.assign(new Event('pageshow'), { persisted: false })));
    expect(economy().disabled).toBe(true);
    act(() => window.dispatchEvent(Object.assign(new Event('pageshow'), { persisted: true })));
    await waitFor(() => expect(economy().disabled).toBe(false));
  });

  it('says why a Checkout couldn’t start, and lets them choose again', async () => {
    getBilling.mockResolvedValue(NEW);
    startTrial.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Stripe is resting.' }));
    open();
    fireEvent.click(await screen.findByText('Try First Class free'));
    expect(await screen.findByText('Stripe is resting.')).toBeTruthy();
    expect(goToUrl).not.toHaveBeenCalled();
    expect(screen.getByText('Carry on with Economy').closest('button').disabled).toBe(false);
  });

  // 26 Dec 2026: Back from Stripe straight after paying, before its news arrived; the server finds
  // the subscription at Stripe, records it and refuses a second Checkout
  it('goes on to the map’s setup when a second Checkout is refused for a plan already paid for', async () => {
    getBilling.mockResolvedValueOnce(NEW).mockResolvedValueOnce({ ...NEW, plan: 'REGULAR', source: 'SUBSCRIPTION', status: 'active', interval: 'YEAR' });
    startCheckout.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'You already have a subscription. Change its plan or extra maps instead.' }));
    open();
    fireEvent.click(await screen.findByText('Upgrade to First Class'));
    await waitFor(() => expect(elsewhere()?.getAttribute('data-elsewhere')).toBe('/welcome'));
    expect(screen.queryByText(/You already have a subscription/)).toBeNull();
    expect(goToUrl).not.toHaveBeenCalled();
  });

  it('names a plan picked on the Pricing page, and says a cancelled Checkout charged nothing', async () => {
    getBilling.mockResolvedValue(NEW);
    open('/welcome/plan?plan=first-class&billing=cancelled');
    expect(await screen.findByText(/You picked First Class on the Pricing page/)).toBeTruthy();
    expect(screen.getByText(/Checkout was cancelled, so nothing was charged/)).toBeTruthy();
  });

  it.each([
    ['on a plan already (a code’s plan for life)', { ...NEW, plan: 'PREMIUM', source: 'COMPLIMENTARY' }],
    ['with payments not set up', { ...NEW, paymentsEnabled: false }],
  ])('goes straight on to the map’s setup %s', async (_, billing) => {
    getBilling.mockResolvedValue(billing);
    open();
    await waitFor(() => expect(elsewhere()?.getAttribute('data-elsewhere')).toBe('/welcome'));
  });

  it('when the plans can’t be loaded, says so and links on to the map’s setup', async () => {
    getBilling.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Plans are resting.' }));
    open();
    expect(await screen.findByText('Plans are resting.')).toBeTruthy();
    expect(screen.getByText('Set up your map').getAttribute('href')).toBe('/welcome');
    expect(document.querySelector('main [data-panel-busy]')).toBeNull();
  });
});
