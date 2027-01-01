import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import AccountPlanSection from '@/components/account/AccountPlanSection';
import { AuthContext } from '@/auth/AuthContext';
import { changePlan, getBilling, openBillingPortal, refundPlan, setExtraMaps, startCheckout, startTrial, syncBilling } from '@/api/plansApi';
import { createMap } from '@/api/travelApi';
import { forgetMapLists, myMaps } from '@/utils/map/mapListCache';
import { goToUrl, readPendingMap, savePendingMap } from '@/utils/plans/billing';
import { mapPath } from '@/utils/constants/routes';
import { onPlanChanged } from '@/utils/plans/planEvents';
import { goToAccountSection } from '@/hooks/useAccountSection';

vi.mock('@/api/plansApi', () => ({
  changePlan: vi.fn(),
  getBilling: vi.fn(),
  openBillingPortal: vi.fn(),
  refundPlan: vi.fn(),
  setExtraMaps: vi.fn(),
  startCheckout: vi.fn(),
  startTrial: vi.fn(),
  syncBilling: vi.fn(),
}));
vi.mock('@/api/travelApi', () => ({ createMap: vi.fn() }));
vi.mock('@/hooks/useAccountSection', () => ({ goToAccountSection: vi.fn() }));
vi.mock('@/utils/map/mapListCache', () => ({ forgetMapLists: vi.fn(), myMaps: { load: vi.fn() } }));
vi.mock('@/utils/plans/billing', async (importOriginal) => ({ ...(await importOriginal()), goToUrl: vi.fn() }));
// The cards it holds have their own tests: stand-ins that hand back their choices
vi.mock('@/components/account/PlanSummary', () => ({ default: ({ billing }) => <p data-plan-summary>{billing.plan}</p> }));
vi.mock('@/components/account/PlanChoices', () => ({
  default: ({ onChoose, onTry, onEconomy, interval, busy }) => (
    <>
      <button type='button' data-choose-plan={interval} disabled={busy} onClick={() => onChoose('PREMIUM')}>
        Choose First Class
      </button>
      <button type='button' disabled={busy} onClick={() => onTry('REGULAR')}>
        Try Business free
      </button>
      <button type='button' disabled={busy} onClick={onEconomy}>
        Change to Economy
      </button>
    </>
  ),
}));
vi.mock('@/components/account/ExtraMapsSummary', () => ({
  default: ({ onAdd, onRemoveUnused, lockedNames }) => (
    <div data-extra-maps={lockedNames.join('|')}>
      <button type='button' onClick={onAdd}>
        Add an extra map
      </button>
      <button type='button' onClick={onRemoveUnused}>
        Stop paying for one
      </button>
    </div>
  ),
}));
vi.mock('@/components/plans/IntervalPicker', () => ({
  default: ({ value, onChange }) => (
    <button type='button' data-interval={value} onClick={() => onChange('YEAR')}>
      Yearly
    </button>
  ),
}));

const BASE = { plan: 'FREE', paymentsEnabled: true, extraMapsPaid: 0, status: null, interval: null, lockedMapIds: [] };
const USER = { id: 'u1', email: 'sam@example.com' };

const open = (search = '') =>
  render(
    <AuthContext.Provider value={{ user: USER }}>
      <MemoryRouter initialEntries={[`/account${search}`]}>
        <AccountPlanSection />
      </MemoryRouter>
    </AuthContext.Provider>,
  );

const flush = () =>
  act(async () => {
    await Promise.resolve();
  });

beforeEach(() => {
  for (const fn of [changePlan, getBilling, openBillingPortal, refundPlan, setExtraMaps, startCheckout, startTrial, syncBilling, createMap, forgetMapLists, myMaps.load, goToUrl, goToAccountSection]) fn.mockReset();
  myMaps.load.mockResolvedValue([]);
  // Back from Checkout the first read records what Stripe has (POST /billing/sync): as a read here
  syncBilling.mockImplementation(() => getBilling());
});

afterEach(() => {
  vi.useRealTimers();
});

describe('AccountPlanSection', () => {
  it('says it’s loading, then shows the plan', async () => {
    let resolve;
    getBilling.mockReturnValue(new Promise((r) => (resolve = r)));
    open();
    expect(screen.getByText('Loading your plan…')).toBeTruthy();
    await act(async () => resolve({ ...BASE, plan: 'REGULAR' }));
    expect(document.querySelector('[data-plan-summary]').textContent).toBe('REGULAR');
    expect(screen.queryByText('Loading your plan…')).toBeNull();
  });

  it('says why when the plan can’t be loaded', async () => {
    getBilling.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'The server is down.' }));
    open();
    expect((await screen.findByText('The server is down.')).getAttribute('role')).toBe('alert');
  });

  it('with no subscription, a plan goes to Stripe’s Checkout at the interval chosen', async () => {
    getBilling.mockResolvedValue(BASE);
    startCheckout.mockResolvedValue({ url: 'https://checkout.stripe.test/s1' });
    open();
    await screen.findByText('Choose First Class');
    fireEvent.click(screen.getByText('Yearly'));
    expect(document.querySelector('[data-choose-plan]').getAttribute('data-choose-plan')).toBe('YEAR');
    await act(async () => fireEvent.click(screen.getByText('Choose First Class')));
    expect(startCheckout).toHaveBeenCalledWith({ plan: 'PREMIUM', interval: 'YEAR' });
    expect(changePlan).not.toHaveBeenCalled();
    expect(goToUrl).toHaveBeenCalledWith('https://checkout.stripe.test/s1');
    // still busy while the browser leaves
    expect(document.querySelector('[data-choose-plan]').disabled).toBe(true);
    // The checkout kept for its purchase event: the usual price, in the account's currency (this
    // browser's pick, pounds, as GET /billing names none here)
    expect(JSON.parse(sessionStorage.getItem('mpv:checkoutStarted'))).toEqual({ item: 'plan', plan: 'PREMIUM', interval: 'YEAR', pence: 6399, currency: 'GBP' });
  });

  it('counts a founding member’s Checkout at the founding price, in the prices’ currency', async () => {
    sessionStorage.removeItem('mpv:checkoutStarted');
    getBilling.mockResolvedValue({
      ...BASE,
      prices: { currency: 'gbp', plans: { REGULAR: { MONTH: 599, YEAR: 4799 }, PREMIUM: { MONTH: 799, YEAR: 6399 } } },
      founding: { places: 250, left: 12, standing: null, applies: true, prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } },
    });
    startCheckout.mockResolvedValue({ url: 'https://checkout.stripe.test/s2' });
    open();
    await screen.findByText('Choose First Class');
    await act(async () => fireEvent.click(screen.getByText('Choose First Class')));
    expect(JSON.parse(sessionStorage.getItem('mpv:checkoutStarted'))).toEqual({ item: 'plan', plan: 'PREMIUM', interval: 'YEAR', pence: 4799, currency: 'GBP' });
    sessionStorage.removeItem('mpv:checkoutStarted');
  });

  it('with a subscription, changes the plan in place and says so', async () => {
    getBilling.mockResolvedValue({ ...BASE, plan: 'REGULAR', status: 'active', interval: 'MONTH' });
    changePlan.mockResolvedValue({ billing: { ...BASE, plan: 'PREMIUM', status: 'active', interval: 'MONTH' } });
    open();
    await screen.findByText('Choose First Class');
    await act(async () => fireEvent.click(screen.getByText('Choose First Class')));
    expect(changePlan).toHaveBeenCalledWith({ plan: 'PREMIUM', interval: 'MONTH' });
    expect(startCheckout).not.toHaveBeenCalled();
    expect(screen.getByText('Done: you’re on First Class, paid monthly.')).toBeTruthy();
    expect(document.querySelector('[data-plan-summary]').textContent).toBe('PREMIUM');
    expect(forgetMapLists).toHaveBeenCalled();
  });

  // A trial takes a card (7 Dec 2026): Stripe's Checkout, as a plan's
  it('a free trial goes to Stripe’s Checkout, on the interval chosen (yearly to start with)', async () => {
    getBilling.mockResolvedValue(BASE);
    startTrial.mockResolvedValue({ url: 'https://checkout.stripe.com/c/trial' });
    open();
    const tryIt = await screen.findByText('Try Business free');
    await act(async () => fireEvent.click(tryIt));
    // The plan choice starts on yearly (19 Dec 2026, the user’s wish)
    expect(startTrial).toHaveBeenCalledWith('REGULAR', 'YEAR');
    expect(goToUrl).toHaveBeenCalledWith('https://checkout.stripe.com/c/trial');
    expect(tryIt.closest('button').disabled).toBe(true);
    // Counted as started once back with the card given
    expect(JSON.parse(sessionStorage.getItem('mpv:trialCheckout'))).toEqual({ plan: 'REGULAR', method: 'account', interval: 'YEAR' });
  });

  it('a Business member’s trial starts at once: says so, and tells the page its plan changed', async () => {
    const heard = vi.fn();
    const stop = onPlanChanged(heard);
    getBilling.mockResolvedValue(BASE);
    startTrial.mockResolvedValue({
      billing: { ...BASE, plan: 'PREMIUM', trial: { plan: 'PREMIUM', endsAt: '2027-01-06T08:00:00.000Z', daysLeft: 30, interval: 'MONTH' } },
    });
    open();
    const tryIt = await screen.findByText('Try Business free');
    await act(async () => fireEvent.click(tryIt));
    expect(goToUrl).not.toHaveBeenCalled();
    expect(screen.getByText('First Class is yours free until 6 Jan 2027. Then £7.99 a month, unless you change plan or cancel before then.')).toBeTruthy();
    expect(document.querySelector('[data-plan-summary]').textContent).toBe('PREMIUM');
    expect(heard).toHaveBeenCalledTimes(1);
    stop();
  });

  it('opens on the subscription’s own interval', async () => {
    getBilling.mockResolvedValue({ ...BASE, status: 'active', interval: 'YEAR' });
    open();
    await screen.findByText('Yearly');
    expect(document.querySelector('[data-interval]').getAttribute('data-interval')).toBe('YEAR');
  });

  it('shows a failed change', async () => {
    getBilling.mockResolvedValue({ ...BASE, status: 'active' });
    changePlan.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Your card was declined.' }));
    open();
    await screen.findByText('Choose First Class');
    await act(async () => fireEvent.click(screen.getByText('Choose First Class')));
    expect(screen.getByText('Your card was declined.').getAttribute('role')).toBe('alert');
  });

  it('adds an extra map (with the interval when there’s no subscription) and stops paying for an unused one', async () => {
    getBilling.mockResolvedValue({ ...BASE, extraMapsPaid: 1 });
    setExtraMaps.mockResolvedValueOnce({ billing: { ...BASE, extraMapsPaid: 2 } }).mockResolvedValueOnce({ billing: { ...BASE, extraMapsPaid: 1 } });
    open();
    await screen.findByText('Add an extra map');
    await act(async () => fireEvent.click(screen.getByText('Add an extra map')));
    expect(setExtraMaps).toHaveBeenCalledWith({ quantity: 2, interval: 'YEAR' });
    expect(screen.getByText('Done: you pay for 2 extra maps.')).toBeTruthy();
    await act(async () => fireEvent.click(screen.getByText('Stop paying for one')));
    expect(setExtraMaps).toHaveBeenLastCalledWith({ quantity: 1 });
    expect(screen.getByText('Done: you pay for 1 extra map.')).toBeTruthy();
  });

  it('names the maps that aren’t paid for', async () => {
    getBilling.mockResolvedValue({ ...BASE, lockedMapIds: ['m2'] });
    myMaps.load.mockResolvedValue([
      { id: 'm1', name: 'Mine' },
      { id: 'm2', name: 'Old trips' },
    ]);
    open();
    await waitFor(() => expect(document.querySelector('[data-extra-maps]').getAttribute('data-extra-maps')).toBe('Old trips'));
    expect(myMaps.load).toHaveBeenCalledWith('u1');
  });

  it('offers Stripe’s billing page to a subscriber, and says when payments are off', async () => {
    getBilling.mockResolvedValue({ ...BASE, status: 'active' });
    openBillingPortal.mockResolvedValue({ url: 'https://billing.stripe.test/p' });
    const { unmount } = open();
    await screen.findByText('Manage billing');
    await act(async () => fireEvent.click(screen.getByText('Manage billing')));
    expect(goToUrl).toHaveBeenCalledWith('https://billing.stripe.test/p');
    unmount();
    getBilling.mockResolvedValue({ ...BASE, paymentsEnabled: false });
    open();
    expect(await screen.findByText('Payments aren’t set up yet.')).toBeTruthy();
    expect(screen.queryByText('Manage billing')).toBeNull();
  });

  // 28 Dec 2026, the user's wish (docs/API.md "Refunds")
  it('offers "Cancel and refund" in the 14 days: asks first, then says how much is on its way back', async () => {
    const heard = vi.fn();
    const stop = onPlanChanged(heard);
    getBilling.mockResolvedValue({ ...BASE, plan: 'REGULAR', status: 'active', interval: 'MONTH', refund: { until: '2027-01-11T10:00:00.000Z' } });
    refundPlan.mockResolvedValue({ billing: { ...BASE, status: 'canceled', refund: null }, refunded: { amount: 599, currency: 'GBP' } });
    open();
    expect(await screen.findByText('Changed your mind?')).toBeTruthy();
    expect(screen.getByText(/^Until 11 Jan 2027, you can have your first payment back in full\./)).toBeTruthy();
    // Asked first: nothing happens on a cancel
    await act(async () => fireEvent.click(screen.getByText('Cancel and refund')));
    let dialog = screen.getByRole('dialog');
    expect(within(dialog).getByText(/Your plan ends now and you move to Economy\./)).toBeTruthy();
    await act(async () => fireEvent.click(within(dialog).getByText('Cancel')));
    expect(refundPlan).not.toHaveBeenCalled();
    // Confirmed
    await act(async () => fireEvent.click(screen.getByText('Cancel and refund')));
    dialog = screen.getByRole('dialog');
    await act(async () => fireEvent.click(within(dialog).getByText('Cancel and refund')));
    expect(refundPlan).toHaveBeenCalledTimes(1);
    expect(await screen.findByText('Done: £5.99 is on its way back to your card, and you’re on Economy. Your bank may take a few days to show it.')).toBeTruthy();
    // The card scrolls up to its notice, far above the button
    expect(goToAccountSection).toHaveBeenCalledWith('plan');
    expect(screen.queryByText('Changed your mind?')).toBeNull();
    expect(heard).toHaveBeenCalledTimes(1);
    stop();
  });

  it('back from Checkout, a refund leaves only its own notice, not the thanks for paying', async () => {
    getBilling.mockResolvedValue({ ...BASE, plan: 'REGULAR', status: 'active', interval: 'MONTH', refund: { until: '2027-01-11T10:00:00.000Z' } });
    refundPlan.mockResolvedValue({ billing: { ...BASE, status: 'canceled', refund: null }, refunded: { amount: 449, currency: 'GBP' } });
    open('?billing=success');
    expect(await screen.findByText('Thank you: checkout went through, and it’s all in place below.')).toBeTruthy();
    await act(async () => fireEvent.click(screen.getByText('Cancel and refund')));
    await act(async () => fireEvent.click(within(screen.getByRole('dialog')).getByText('Cancel and refund')));
    expect(await screen.findByText(/^Done: £4\.49 is on its way back to your card/)).toBeTruthy();
    expect(screen.queryByText(/^Thank you: checkout went through/)).toBeNull();
  });

  it('offers no refund outside the 14 days', async () => {
    getBilling.mockResolvedValue({ ...BASE, plan: 'REGULAR', status: 'active', refund: null });
    open();
    await screen.findByText('Manage billing');
    expect(screen.queryByText('Cancel and refund')).toBeNull();
  });

  it('says why a refund is refused', async () => {
    getBilling.mockResolvedValue({ ...BASE, plan: 'REGULAR', status: 'active', refund: { until: '2027-01-11T10:00:00.000Z' } });
    refundPlan.mockRejectedValue({ friendlyMessage: 'That card has already had a refund on another account.' });
    open();
    const button = await screen.findByText('Cancel and refund');
    await act(async () => fireEvent.click(button));
    await act(async () => fireEvent.click(within(screen.getByRole('dialog')).getByText('Cancel and refund')));
    // Said beside the button (the card's own notices are far above it), and the button stays
    const said = await screen.findByText('That card has already had a refund on another account.');
    expect(said.closest('[data-plan-part="refund"]')).toBeTruthy();
    expect(screen.getByText('Cancel and refund')).toBeTruthy();
    expect(goToAccountSection).not.toHaveBeenCalledWith('plan');
  });

  // 24 Dec 2026, the user's wish: Economy as a ticket (PlanChoices asks first)
  it('takes a paying member to Economy: Stripe’s cancel page, or at once with extra maps paid for', async () => {
    const paying = { ...BASE, plan: 'PREMIUM', source: 'STRIPE', status: 'active', interval: 'YEAR' };
    getBilling.mockResolvedValue(paying);
    openBillingPortal.mockResolvedValue({ url: 'https://billing.stripe.test/cancel' });
    const { unmount } = open();
    await screen.findByText('Change to Economy');
    await act(async () => fireEvent.click(screen.getByText('Change to Economy')));
    expect(openBillingPortal).toHaveBeenCalledWith({ flow: 'cancel' });
    expect(goToUrl).toHaveBeenCalledWith('https://billing.stripe.test/cancel');
    expect(changePlan).not.toHaveBeenCalled();
    unmount();

    // With extra maps, the plan line goes and they carry on, on the interval they're paid on
    getBilling.mockResolvedValue({ ...paying, extraMapsPaid: 2 });
    changePlan.mockResolvedValue({ billing: { ...paying, plan: 'FREE', extraMapsPaid: 2 } });
    open();
    await screen.findByText('Change to Economy');
    await act(async () => fireEvent.click(screen.getByText('Change to Economy')));
    expect(changePlan).toHaveBeenCalledWith({ plan: 'FREE', interval: 'YEAR' });
    expect(screen.getByText('Done: you’re on Economy, and your extra maps carry on.')).toBeTruthy();
  });

  // 27 Dec 2026: Stripe's notice may come late (or, on a laptop, never), so coming back from
  // Checkout the server is asked to record what Stripe has before the plan is shown
  it('back from Checkout, records what was paid for first; on a plain visit, only reads', async () => {
    syncBilling.mockReset();
    syncBilling.mockResolvedValue({ ...BASE, plan: 'REGULAR', planName: 'Business' });
    getBilling.mockResolvedValue(BASE);
    open('?billing=success');
    await flush();
    expect(syncBilling).toHaveBeenCalledTimes(1);
    expect(getBilling).not.toHaveBeenCalled();
    cleanup();
    syncBilling.mockClear();
    open('');
    await flush();
    expect(syncBilling).not.toHaveBeenCalled();
    expect(getBilling).toHaveBeenCalledTimes(1);
  });

  it('back from Checkout, reads the plan as it is when recording it fails', async () => {
    syncBilling.mockReset();
    syncBilling.mockRejectedValue(new Error('Stripe unreachable'));
    getBilling.mockResolvedValue(BASE);
    open('?billing=trial');
    await flush();
    expect(syncBilling).toHaveBeenCalledTimes(1);
    expect(getBilling).toHaveBeenCalledTimes(1);
    expect(screen.queryByText('Your plan could not be loaded.')).toBeNull();
  });

  it('back from Checkout: thanks them and reads the plan again after 3 s and 8 s', async () => {
    vi.useFakeTimers();
    getBilling.mockResolvedValue(BASE);
    open('?billing=success');
    await flush();
    expect(screen.getByText(/checkout went through\. Your plan shows here as soon as Stripe confirms it/)).toBeTruthy();
    expect(getBilling).toHaveBeenCalledTimes(1);
    await act(async () => {
      vi.advanceTimersByTime(2999);
    });
    expect(getBilling).toHaveBeenCalledTimes(1);
    await act(async () => {
      vi.advanceTimersByTime(1);
    });
    expect(getBilling).toHaveBeenCalledTimes(2);
    await act(async () => {
      vi.advanceTimersByTime(5000);
    });
    expect(getBilling).toHaveBeenCalledTimes(3);
    await act(async () => {
      vi.advanceTimersByTime(60000);
    });
    expect(getBilling).toHaveBeenCalledTimes(3);
  });

  it('back from Checkout with the subscription already on record: says it’s in place, not on its way', async () => {
    getBilling.mockResolvedValue({ ...BASE, plan: 'REGULAR', status: 'active' });
    open('?billing=success');
    expect(await screen.findByText('Thank you: checkout went through, and it’s all in place below.')).toBeTruthy();
    expect(screen.queryByText(/as soon as Stripe confirms it/)).toBeNull();
    cleanup();
    getBilling.mockResolvedValue({ ...BASE, plan: 'REGULAR', status: 'trialing' });
    open('?billing=trial');
    const note = await screen.findByText(/Your free trial has started/);
    expect(note.textContent).toBe('Your free trial has started: nothing is charged until it ends, and we email you a week before.');
  });

  // 28 Dec 2026: back from cancelling on Stripe's page, it came back at the page's top
  it('back from Stripe’s billing page: opens on this card with what was changed there recorded, and says nothing', async () => {
    syncBilling.mockReset();
    syncBilling.mockResolvedValue({ ...BASE, plan: 'REGULAR', status: 'active', cancelAtPeriodEnd: true });
    getBilling.mockResolvedValue(BASE);
    open('?billing=portal');
    await flush();
    expect(syncBilling).toHaveBeenCalledTimes(1);
    expect(goToAccountSection).toHaveBeenCalledWith('plan', { instant: true });
    expect(screen.queryByText(/Checkout was cancelled/)).toBeNull();
    expect(screen.queryByText(/payment went through/)).toBeNull();
    expect(createMap).not.toHaveBeenCalled();
  });

  it.each(['success', 'trial', 'cancelled'])('back from Checkout (%s): opens the page on this card, at once', async (how) => {
    getBilling.mockResolvedValue(BASE);
    open(`?billing=${how}`);
    await flush();
    expect(goToAccountSection).toHaveBeenCalledTimes(1);
    expect(goToAccountSection).toHaveBeenCalledWith('plan', { instant: true });
  });

  it('on a plain visit, leaves the page where it is', async () => {
    getBilling.mockResolvedValue(BASE);
    open();
    await flush();
    expect(goToAccountSection).not.toHaveBeenCalled();
  });

  it('back from a cancelled Checkout: says nothing was charged, and reads nothing again', async () => {
    vi.useFakeTimers();
    getBilling.mockResolvedValue(BASE);
    open('?billing=cancelled');
    await flush();
    expect(screen.getByText('Checkout was cancelled, so nothing was charged.')).toBeTruthy();
    await act(async () => {
      vi.advanceTimersByTime(10000);
    });
    expect(getBilling).toHaveBeenCalledTimes(1);
  });

  it('makes the new map that was waiting for its extra map, once paid', async () => {
    getBilling.mockResolvedValue(BASE);
    savePendingMap('u1', { name: 'Japan 2027' });
    createMap.mockResolvedValue({ map: { id: 'm9', name: 'Japan 2027' } });
    open('?billing=success');
    expect(await screen.findByText(/is ready/)).toBeTruthy();
    expect(createMap).toHaveBeenCalledWith({ name: 'Japan 2027' });
    expect(screen.getByText('Open it').getAttribute('href')).toBe(mapPath('m9'));
    expect(readPendingMap('u1')).toBeNull();
    expect(forgetMapLists).toHaveBeenCalled();
  });

  it('keeps trying while Stripe hasn’t confirmed the extra map, then offers to try again', { timeout: 20000 }, async () => {
    vi.useFakeTimers();
    getBilling.mockResolvedValue(BASE);
    savePendingMap('u1', { name: 'Japan 2027' });
    createMap.mockRejectedValue(Object.assign(new Error('x'), { response: { status: 402 } }));
    open('?billing=success');
    await flush();
    expect(screen.getByText('Making your new map “Japan 2027”…')).toBeTruthy();
    for (let i = 0; i < 4; i += 1) {
      await act(async () => {
        vi.advanceTimersByTime(2500);
      });
    }
    expect(createMap).toHaveBeenCalledTimes(4);
    expect(screen.getByText(/Stripe hasn’t confirmed the extra map yet/)).toBeTruthy();
    createMap.mockResolvedValue({ map: { id: 'm9', name: 'Japan 2027' } });
    await act(async () => fireEvent.click(screen.getByText('Make “Japan 2027” now')));
    expect(screen.getByText(/is ready/)).toBeTruthy();
  });

  it('back from a trial’s Checkout: says it started, counts it, reads the plan again, and leaves a waiting map be', async () => {
    getBilling.mockResolvedValue(BASE);
    sessionStorage.setItem('mpv:trialCheckout', JSON.stringify({ plan: 'REGULAR', method: 'pricing' }));
    savePendingMap('u1', { name: 'Japan 2027' });
    open('?billing=trial');
    expect(await screen.findByText(/Your free trial has started: nothing is charged until it ends, and we email you a week before\./)).toBeTruthy();
    expect(screen.queryByText(/checkout went through/)).toBeNull();
    expect(sessionStorage.getItem('mpv:trialCheckout')).toBeNull();
    await waitFor(() => expect(getBilling).toHaveBeenCalledTimes(2), { timeout: 4500 });
    expect(createMap).not.toHaveBeenCalled();
    expect(readPendingMap('u1')).toEqual({ name: 'Japan 2027' });
  });

  // One free trial per card (26 Dec 2026): free days on a card that had a free trial on another
  // account were refused, said instead of the trial's start or the thanks
  it('back from a Checkout whose free days were refused: says why, not that a trial started', async () => {
    getBilling.mockResolvedValue({ ...BASE, trialRefused: { at: '2026-12-26T10:00:00.000Z' } });
    open('?billing=trial');
    const note = (await screen.findByText(/This card has had a free trial already, on another account/)).closest('[role="status"]');
    expect(note.className.split(' ')).toContain('alert-info');
    expect(note.textContent).toMatch(/nothing was charged\. Each card has one free trial/);
    expect(screen.queryByText(/Your free trial has started/)).toBeNull();
    cleanup();
    getBilling.mockResolvedValue({ ...BASE, trialRefused: { at: '2026-12-26T10:00:00.000Z' } });
    open('?billing=success');
    expect(await screen.findByText(/This card has had a free trial already/)).toBeTruthy();
    expect(screen.queryByText(/checkout went through/)).toBeNull();
    // None refused: the usual words
    cleanup();
    getBilling.mockResolvedValue({ ...BASE, trialRefused: null });
    open('?billing=trial');
    expect(await screen.findByText(/Your free trial has started/)).toBeTruthy();
    expect(screen.queryByText(/This card has had a free trial already/)).toBeNull();
  });

  it('says why a waiting map couldn’t be made', async () => {
    getBilling.mockResolvedValue(BASE);
    savePendingMap('u1', { name: 'Japan 2027' });
    createMap.mockRejectedValue(Object.assign(new Error('x'), { response: { status: 500 }, friendlyMessage: 'Server trouble.' }));
    open('?billing=success');
    expect(await screen.findByText('Server trouble.')).toBeTruthy();
    expect(createMap).toHaveBeenCalledTimes(1);
  });

  it('drops a waiting map when Checkout was cancelled', async () => {
    getBilling.mockResolvedValue(BASE);
    savePendingMap('u1', { name: 'Japan 2027' });
    open('?billing=cancelled');
    expect(await screen.findByText('Your new map “Japan 2027” wasn’t made, as nothing was paid.')).toBeTruthy();
    expect(createMap).not.toHaveBeenCalled();
    expect(readPendingMap('u1')).toBeNull();
  });
});
