import { beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { effectivePlan, extraMapsPaid, setMockPlan, subscriptionOf } from '@/dev/mock/plans';
import { ALEX, HOME_MAP, JO, SAM, SAM_MAP, USER, db, freshStore, get, patch, post, put, registerAllRoutes, setVerified, signOut, testUser } from '../mockApi';

beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

const noSubscription = () => {
  db().subscriptions = db().subscriptions.filter((s) => s.userId !== USER);
};

describe('GET /api/billing', () => {
  it('answers the test user’s plan, and 401 signed out', async () => {
    expect((await get('/api/billing')).data).toMatchObject({ plan: 'REGULAR', extraMapsPaid: 1, paymentsEnabled: true });
    signOut();
    expect((await get('/api/billing')).status).toBe(401);
  });
});

// Back from Checkout (27 Dec 2026): the server records what Stripe has; mock mode's Checkout made it
// at once, so it answers the billing view as it is
describe('POST /api/billing/sync', () => {
  it('answers the plan as GET /api/billing does, and 401 signed out', async () => {
    expect((await post('/api/billing/sync', {})).data).toEqual((await get('/api/billing')).data);
    signOut();
    expect((await post('/api/billing/sync', {})).status).toBe(401);
  });
});

// Prices in each visitor's currency (docs/API.md "Prices in your currency"; job 5, 19 Dec 2026),
// as the server's: billed, else asked, else saved, else guessed, else US dollars
describe('the currency', () => {
  it('a subscription from before currencies is billed in pounds, fixed whatever is asked', async () => {
    const billing = (await get('/api/billing', { currency: 'EUR' })).data;
    expect(billing).toMatchObject({ currency: 'GBP', currencyFixed: true, prices: { currency: 'GBP' } });
    expect(billing.prices.plans.REGULAR).toEqual({ MONTH: 599, YEAR: 4799 });
  });

  it('with nothing billed, follows the ask, the saved one, the guess, else US dollars', async () => {
    noSubscription();
    expect((await get('/api/billing')).data).toMatchObject({ currency: 'USD', currencyFixed: false });
    expect((await get('/api/billing', { guess: 'AUD' })).data.currency).toBe('AUD');
    const saved = await put('/api/billing/currency', { currency: 'cad' });
    expect(saved.data).toEqual({ currency: 'CAD', fixed: false });
    expect(testUser().currency).toBe('cad');
    expect((await get('/api/billing', { guess: 'AUD' })).data.currency).toBe('CAD');
    const asked = (await get('/api/billing', { currency: 'EUR', guess: 'AUD' })).data;
    expect(asked).toMatchObject({ currency: 'EUR', savedCurrency: 'CAD', prices: { currency: 'EUR' } });
    expect(asked.prices.plans.PREMIUM).toEqual({ MONTH: 899, YEAR: 7499 });
  });

  it('refuses a currency it doesn’t have', async () => {
    expect((await put('/api/billing/currency', { currency: 'JPY' })).status).toBe(400);
    signOut();
    expect((await put('/api/billing/currency', { currency: 'EUR' })).status).toBe(401);
  });

  it('a Checkout charges the account’s currency, and it stays', async () => {
    noSubscription();
    db().foundingTaken = 250;
    expect((await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH', currency: 'AUD' })).status).toBe(200);
    expect(subscriptionOf(USER)).toMatchObject({ currency: 'aud' });
    expect((await get('/api/billing', { currency: 'GBP' })).data).toMatchObject({ currency: 'AUD', currencyFixed: true });
  });

  it('from the plan page after sign-up, comes back to the map’s setup', async () => {
    noSubscription();
    setVerified(false);
    expect((await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'YEAR', from: 'sign-up' })).data).toEqual({ url: '/welcome?billing=success' });
    setVerified(true);
  });
});

// Free trials (docs/API.md "Free trials"; 7 Dec 2026, the user's wishes, and a trial takes a
// card): 30 days of a paid plan through Checkout, then its price unless cancelled, once per plan
// per account, as the server's
// "Cancel and refund" (docs/API.md "Refunds"; 28 Dec 2026), as the server's
describe('"Cancel and refund"', () => {
  it('in the 14 days after the first payment: gives it back, ends the plan now and gives the founding place back, once', async () => {
    noSubscription();
    expect((await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH', currency: 'GBP' })).status).toBe(200);
    expect(db().foundingPlaces.some((p) => p.userId === USER)).toBe(true);
    const before = (await get('/api/billing')).data;
    const { refund } = before;
    // A founding member's price, as Checkout charged it (£4.49 a month)
    expect(before.founding.standing).toBe('MEMBER');
    expect(new Date(refund.until).getTime()).toBeGreaterThan(Date.now() + 13.9 * 86400000);

    const res = await post('/api/billing/refund', {});
    expect(res.status).toBe(200);
    expect(res.data.refunded).toEqual({ amount: 449, currency: 'GBP' });
    expect(res.data.billing).toMatchObject({ plan: 'FREE', status: 'canceled', extraMapsPaid: 0, refund: null });
    expect(db().foundingPlaces.some((p) => p.userId === USER)).toBe(false);
    expect((await post('/api/billing/refund', {})).status).toBe(409);
    // Subscribed again: not the first payment, and the account had its refund
    await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH' });
    expect((await get('/api/billing')).data).toMatchObject({ plan: 'REGULAR', refund: null });
  });

  it('none in a free trial, nor after the 14 days; the trial’s end starts them', async () => {
    // The seeded plan was never charged here
    expect((await get('/api/billing')).data.refund).toBeNull();
    setMockPlan(USER, 'FREE', 0);
    await post('/api/billing/trials', { plan: 'PREMIUM' });
    expect((await get('/api/billing')).data.refund).toBeNull();
    expect((await post('/api/billing/refund', {})).status).toBe(409);
    await post('/api/billing/change-plan', { plan: 'REGULAR', interval: 'MONTH' });
    expect((await get('/api/billing')).data.refund).toEqual({ until: expect.any(String) });
    const late = new Date(Date.now() - 15 * 86400000).toISOString();
    subscriptionOf(USER).chargedAt = late;
    db().firstCharges[USER] = late;
    expect((await get('/api/billing')).data.refund).toBeNull();
    signOut();
    expect((await post('/api/billing/refund', {})).status).toBe(401);
  });
});

describe('free trials', () => {
  const DAY = 24 * 60 * 60 * 1000;

  it('Economy may try Business and First Class; one goes through Checkout, a subscription in its trial', async () => {
    setMockPlan(USER, 'FREE', 0);
    const before = (await get('/api/billing')).data;
    expect(before).toMatchObject({ plan: 'FREE', trials: ['REGULAR', 'PREMIUM'], trial: null });
    expect(before).not.toHaveProperty('basePlan');
    expect((await get('/api/billing/trial')).data).toEqual({ trial: null, trialRefused: null });

    const started = await post('/api/billing/trials', { plan: 'REGULAR' });
    expect(started.status).toBe(200);
    expect(started.data).toEqual({ url: '/account?billing=trial' });
    const sub = subscriptionOf(USER);
    expect(sub).toMatchObject({ plan: 'REGULAR', interval: 'MONTH', status: 'trialing', extraMaps: 0, cancelAtPeriodEnd: false });
    expect(new Date(sub.currentPeriodEnd) - Date.now()).toBeGreaterThan(30 * DAY - 60000);
    expect(db().planGrants.some((g) => g.userId === USER)).toBe(false);
    expect(db().planTrials.filter((t) => t.userId === USER)).toEqual([expect.objectContaining({ plan: 'REGULAR', weekNoticeAt: null, dayNoticeAt: null })]);
    expect(effectivePlan(USER).plan).toBe('REGULAR');
    const billing = (await get('/api/billing')).data;
    // Nothing more to try while it runs: free days never follow free days
    expect(billing).toMatchObject({ plan: 'REGULAR', trials: [], trial: { plan: 'REGULAR', planName: 'Business', daysLeft: 30, interval: 'MONTH', cancelling: false } });
    expect((await post('/api/billing/trials', { plan: 'PREMIUM' })).status).toBe(409);
    expect((await get('/api/billing/trial')).data.trial).toMatchObject({ plan: 'REGULAR', daysLeft: 30 });
  });

  it('a trial paid yearly after, and a cancelled one says so', async () => {
    setMockPlan(USER, 'FREE', 0);
    await post('/api/billing/trials', { plan: 'PREMIUM', interval: 'YEAR' });
    expect(subscriptionOf(USER)).toMatchObject({ plan: 'PREMIUM', interval: 'YEAR', status: 'trialing' });
    subscriptionOf(USER).cancelAtPeriodEnd = true;
    expect((await get('/api/billing')).data.trial).toMatchObject({ plan: 'PREMIUM', interval: 'YEAR', cancelling: true });
  });

  it('a new plan chosen in the trial ends it: paid from now', async () => {
    setMockPlan(USER, 'FREE', 0);
    await post('/api/billing/trials', { plan: 'PREMIUM' });
    const { data } = await post('/api/billing/change-plan', { plan: 'REGULAR', interval: 'MONTH' });
    expect(data.billing).toMatchObject({ plan: 'REGULAR', status: 'active', trial: null, trials: [] });
  });

  it('a promo code’s free month not yet used is the trial', async () => {
    setMockPlan(USER, 'FREE', 0);
    db().subscriptions = db().subscriptions.filter((s) => s.userId !== USER);
    const promo = db().promoCodes.find((c) => c.code === 'SAMTRAVELS');
    Object.assign(testUser(), { promoCodeId: promo.id, promoTrialUsedAt: null });
    expect((await get('/api/billing')).data.promoTrial).toEqual({ code: 'SAMTRAVELS', days: 60 });
    await post('/api/billing/trials', { plan: 'REGULAR' });
    expect(testUser().promoTrialUsedAt).not.toBeNull();
    const billing = (await get('/api/billing')).data;
    expect(billing.promoTrial).toBeNull();
    // A creator's code: the trial is its 60 days, not 30 (9 Dec 2026)
    expect(billing.trial).toMatchObject({ plan: 'REGULAR', daysLeft: 60 });
  });

  // One free trial per card (26 Dec 2026; the server's services/billing/trialCards.js): the panel's
  // "Card had a free trial" stands for a card that had one on another account
  it('free days on a card that had a free trial are refused: nothing starts, nothing is used, and it’s said for a day', async () => {
    setMockPlan(USER, 'FREE', 0);
    db().subscriptions = db().subscriptions.filter((s) => s.userId !== USER);
    const promo = db().promoCodes.find((c) => c.code === 'SAMTRAVELS');
    Object.assign(testUser(), { promoCodeId: promo.id, promoTrialUsedAt: null, mockCardHadTrial: true });
    const started = await post('/api/billing/trials', { plan: 'REGULAR' });
    // Back from "Checkout" as from Stripe's, then refused
    expect(started.data).toEqual({ url: '/account?billing=trial' });
    expect(subscriptionOf(USER)).toBeFalsy();
    expect(db().planTrials.filter((t) => t.userId === USER)).toEqual([]);
    expect(testUser().promoTrialUsedAt).toBeNull();
    const billing = (await get('/api/billing')).data;
    expect(billing).toMatchObject({ plan: 'FREE', trial: null, trials: ['REGULAR', 'PREMIUM'], trialRefused: { at: expect.any(String) } });
    expect((await get('/api/billing/trial')).data).toEqual({ trial: null, trialRefused: billing.trialRefused });
    // A promo code's month at Checkout too, back as a trial the welcome page says was refused
    expect((await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH' })).data).toEqual({ url: '/account?billing=trial' });
    expect(subscriptionOf(USER)).toBeFalsy();
    expect(testUser().promoTrialUsedAt).toBeNull();

    // Another card: it goes through, and the notice goes
    testUser().mockCardHadTrial = false;
    await post('/api/billing/trials', { plan: 'REGULAR' });
    expect((await get('/api/billing')).data).toMatchObject({ plan: 'REGULAR', trialRefused: null });
  });

  it('the notice goes after a day, or once a plan is paid for with no free days', async () => {
    setMockPlan(USER, 'FREE', 0);
    db().subscriptions = db().subscriptions.filter((s) => s.userId !== USER);
    Object.assign(testUser(), { trialRefusedAt: new Date(Date.now() - 25 * 60 * 60 * 1000).toISOString() });
    expect((await get('/api/billing')).data.trialRefused).toBeNull();
    testUser().trialRefusedAt = new Date().toISOString();
    expect((await get('/api/billing')).data.trialRefused).not.toBeNull();
    Object.assign(testUser(), { promoCodeId: null, inviteOfferUsedAt: new Date().toISOString() });
    await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH' });
    expect((await get('/api/billing')).data).toMatchObject({ plan: 'REGULAR', trialRefused: null });
  });

  it('a plan once, never one already had or a lower one, and First Class has none', async () => {
    setMockPlan(USER, 'FREE', 0);
    await post('/api/billing/trials', { plan: 'REGULAR' });
    const again = await post('/api/billing/trials', { plan: 'REGULAR' });
    expect(again.status).toBe(409);
    expect(again.message).toBe("You can't try that plan: you have it or a better one already, or you've tried it before.");
    // A paying Business member: nothing to try, First Class is an upgrade (28 Dec 2026)
    setMockPlan(USER, 'REGULAR', 0);
    expect((await get('/api/billing')).data.trials).toEqual([]);
    expect((await post('/api/billing/trials', { plan: 'REGULAR' })).status).toBe(409);
    expect((await post('/api/billing/trials', { plan: 'PREMIUM' })).status).toBe(409);
    setMockPlan(USER, 'PREMIUM', 0);
    expect((await get('/api/billing')).data.trials).toEqual([]);
    expect((await post('/api/billing/trials', { plan: 'PREMIUM' })).status).toBe(409);
  });

  it('refuses a plan that isn’t a paid one, an interval that isn’t one, or signed out, but not unverified', async () => {
    setMockPlan(USER, 'FREE', 0);
    expect((await post('/api/billing/trials', { plan: 'FREE' })).status).toBe(400);
    expect((await post('/api/billing/trials', {})).message).toBe('A trial is of REGULAR (Business) or PREMIUM (First Class).');
    expect((await post('/api/billing/trials', { plan: 'REGULAR', interval: 'WEEK' })).status).toBe(400);
    // Straight after sign-up, before the email link (25 Dec 2026, the user's decision)
    setVerified(false);
    expect((await post('/api/billing/trials', { plan: 'REGULAR' })).status).toBe(200);
    // Stripe's portal too, so whoever paid can always cancel, and changing plan (26 Dec 2026); a
    // gift still needs it, as it emails someone else
    expect((await post('/api/billing/portal', {})).status).not.toBe(403);
    expect((await post('/api/billing/change-plan', { plan: 'PREMIUM', interval: 'MONTH' })).status).not.toBe(403);
    expect((await post('/api/billing/gift-checkout', { plan: 'REGULAR' })).status).toBe(403);
    setVerified(true);
    signOut();
    expect((await post('/api/billing/trials', { plan: 'REGULAR' })).status).toBe(401);
    expect((await get('/api/billing/trial')).status).toBe(401);
  });

  it('once a plan is paid for, no trial ever again: not on Economy after it either', async () => {
    setMockPlan(USER, 'FREE', 0);
    expect((await get('/api/billing')).data.trials).toEqual(['REGULAR', 'PREMIUM']);
    // Paid for Business at "Checkout"
    expect((await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    expect(testUser().paidForPlanAt).toEqual(expect.any(String));
    expect((await get('/api/billing')).data.trials).toEqual([]);
    // Its subscription gone, back on Economy: still none
    db().subscriptions = db().subscriptions.filter((s) => s.userId !== USER);
    expect((await get('/api/billing')).data).toMatchObject({ plan: 'FREE', trials: [] });
    expect((await post('/api/billing/trials', { plan: 'PREMIUM' })).status).toBe(409);
  });

  it('an Economy member paying for extra maps alone tries First Class: the subscription moves to it in a trial', async () => {
    setMockPlan(USER, 'FREE', 2);
    const { status, data } = await post('/api/billing/trials', { plan: 'PREMIUM' });
    expect(status).toBe(200);
    expect(data.billing).toMatchObject({ plan: 'PREMIUM', subscriptionPlan: 'PREMIUM', status: 'trialing', trials: [], trial: { plan: 'PREMIUM', daysLeft: 30 } });
    expect(db().planTrials.filter((t) => t.userId === USER).map((t) => t.plan)).toEqual(['PREMIUM']);
  });

  it('the badge’s plan choice starts afresh: the trials can be tried again', async () => {
    setMockPlan(USER, 'FREE', 0);
    await post('/api/billing/trials', { plan: 'PREMIUM' });
    setMockPlan(USER, 'FREE', 0);
    expect(db().planTrials.some((t) => t.userId === USER)).toBe(false);
    expect((await get('/api/billing')).data.trials).toEqual(['REGULAR', 'PREMIUM']);
  });
});

describe('Checkout', () => {
  it('applies a plan at once and sends the person back to their account', async () => {
    noSubscription();
    const { data } = await post('/api/billing/checkout', { plan: 'PREMIUM', interval: 'YEAR' });
    expect(data).toEqual({ url: '/account?billing=success' });
    expect(subscriptionOf(USER)).toMatchObject({ plan: 'PREMIUM', interval: 'YEAR', status: 'active', extraMaps: 0 });
  });

  it('refuses a second subscription, an unknown plan, a bad quantity or nothing at all', async () => {
    expect((await post('/api/billing/checkout', { plan: 'PREMIUM', interval: 'MONTH' })).status).toBe(409);
    noSubscription();
    expect((await post('/api/billing/checkout', { plan: 'GOLD', interval: 'MONTH' })).status).toBe(400);
    expect((await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'WEEK' })).status).toBe(400);
    expect((await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH', extraMaps: -1 })).status).toBe(400);
    expect((await post('/api/billing/checkout', { plan: 'FREE', interval: 'MONTH' })).message).toBe('Choose a plan, or at least one extra map.');
  });

  it('starts a promo code’s free month on the first paid Checkout, once', async () => {
    noSubscription();
    testUser().promoCodeId = 'promo-samtravels';
    // Nothing paid: back as a trial, never "your payment went through" (28 Dec 2026)
    expect((await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH', from: 'sign-up' })).data).toEqual({ url: '/welcome?billing=trial' });
    expect(subscriptionOf(USER).status).toBe('trialing');
    expect(testUser().promoTrialUsedAt).not.toBeNull();
  });

  it('gives no free month with extra maps in the same Checkout', async () => {
    noSubscription();
    testUser().promoCodeId = 'promo-samtravels';
    expect((await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH', extraMaps: 2 })).data).toEqual({ url: '/account?billing=success' });
    expect(subscriptionOf(USER)).toMatchObject({ status: 'active', extraMaps: 2 });
    expect(testUser().promoTrialUsedAt ?? null).toBeNull();
  });

  // handlers/billing.js:137 asks whether the offer is usable after line 134 has already made
  // the new live subscription, so usableInviteOffer always says no and the offer is never
  // marked used (it comes back if that subscription ends within the 7 days)
  it('uses the invite offer on the plan it’s for', async () => {
    noSubscription();
    Object.assign(testUser(), { inviteOfferPlan: 'PREMIUM', inviteOfferEndsAt: new Date(Date.now() + 86400000).toISOString(), inviteOfferUsedAt: null });
    await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH' });
    expect(testUser().inviteOfferUsedAt).not.toBeNull();
  });
});

describe('changing plan and extra maps', () => {
  it('changes the plan of a live subscription, ending a free month', async () => {
    db().subscriptions[0].status = 'trialing';
    const { data } = await post('/api/billing/change-plan', { plan: 'PREMIUM', interval: 'YEAR' });
    expect(data.billing).toMatchObject({ plan: 'PREMIUM', interval: 'YEAR', status: 'active' });
  });

  it('needs a subscription, and stops paying only in the portal', async () => {
    db().subscriptions[0].extraMaps = 0;
    expect((await post('/api/billing/change-plan', { plan: 'FREE', interval: 'MONTH' })).status).toBe(409);
    noSubscription();
    expect((await post('/api/billing/change-plan', { plan: 'PREMIUM', interval: 'MONTH' })).status).toBe(409);
    expect((await post('/api/billing/change-plan', { plan: 'NOPE', interval: 'MONTH' })).status).toBe(400);
  });

  it('changes the extra maps, or buys them with no subscription', async () => {
    expect((await post('/api/billing/extra-maps', { quantity: 3 })).data.billing.extraMapsPaid).toBe(3);
    noSubscription();
    expect((await post('/api/billing/extra-maps', { quantity: 0 })).status).toBe(400);
    expect((await post('/api/billing/extra-maps', { quantity: 2, interval: 'DAY' })).status).toBe(400);
    expect((await post('/api/billing/extra-maps', { quantity: 2 })).data).toEqual({ url: '/account?billing=success' });
    expect(subscriptionOf(USER)).toMatchObject({ plan: 'FREE', extraMaps: 2 });
    expect((await post('/api/billing/extra-maps', { quantity: 0 })).status).toBe(409);
    expect((await post('/api/billing/extra-maps', { quantity: 1.5 })).status).toBe(400);
  });

  it('waits for a free month to end before adding extra maps', async () => {
    db().subscriptions[0].status = 'trialing';
    expect((await post('/api/billing/extra-maps', { quantity: 2 })).message).toBe('Extra maps can be added once your free trial ends.');
    expect((await post('/api/billing/extra-maps', { quantity: 0 })).status).toBe(200);
  });

  it('opens the portal only with a billing account', async () => {
    expect((await post('/api/billing/portal')).data).toEqual({ url: '/account?billing=portal' });
    noSubscription();
    expect((await post('/api/billing/portal')).status).toBe(409);
  });

  // 24 Dec 2026, the user's wish: the account page's Economy ticket, as the server's flow 'cancel'
  it('cancels the subscription at the end of its period on flow "cancel", once', async () => {
    expect((await post('/api/billing/portal', { flow: 'refund' })).status).toBe(400);
    expect((await post('/api/billing/portal', { flow: 'cancel' })).data).toEqual({ url: '/account?billing=portal' });
    expect(subscriptionOf(USER)).toMatchObject({ plan: 'REGULAR', cancelAtPeriodEnd: true });
    expect((await get('/api/billing')).data).toMatchObject({ plan: 'REGULAR', cancelAtPeriodEnd: true });
    const again = await post('/api/billing/portal', { flow: 'cancel' });
    expect(again.status).toBe(409);
    expect(again.message).toBe('Your plan already stops at the end of the time you’ve paid for.');
    db().subscriptions[0].status = 'canceled';
    db().subscriptions[0].cancelAtPeriodEnd = false;
    expect((await post('/api/billing/portal', { flow: 'cancel' })).status).toBe(409);
  });
});

describe('leaving', () => {
  it('lists the maps the person owns with who is on them, and their photos elsewhere', async () => {
    db().photos.push({ id: 'p-elsewhere', mapId: SAM_MAP, uploaderId: USER });
    const { data } = await get('/api/users/leaving-options');
    expect(data.maps).toEqual([
      {
        id: HOME_MAP,
        name: "Charlie & Alex's travels",
        members: [
          { userId: ALEX, name: 'Alex Morgan', role: 'EDITOR', isActive: true },
          { userId: SAM, name: 'Sam Rivers', role: 'VIEWER', isActive: true },
        ],
      },
    ]);
    expect(data.photosOnOtherMaps).toBe(1);
  });

  it('saves a plan naming every owned map once, for an hour', async () => {
    vi.spyOn(console, 'info').mockImplementation(() => {});
    const { data } = await put('/api/users/leaving-plan', { maps: [{ mapId: HOME_MAP, action: 'TRANSFER', toUserId: ALEX }], leavePhotos: false });
    expect(data.leavingPlan).toEqual({ maps: [{ mapId: HOME_MAP, action: 'TRANSFER', toUserId: ALEX }], leavePhotos: false });
    expect(Date.parse(data.expiresAt) - Date.parse(data.savedAt)).toBe(3600000);
    expect(console.info).toHaveBeenCalledWith('[mock] leaving plan saved', expect.any(String));
  });

  it('refuses a plan that misses a map, names one twice, or hands one to someone not on it', async () => {
    const bad = [
      { maps: [] },
      { maps: [{ mapId: HOME_MAP, action: 'DELETE' }, { mapId: HOME_MAP, action: 'DELETE' }] },
      { maps: [{ mapId: HOME_MAP, action: 'TRANSFER', toUserId: JO }] },
      { maps: [{ mapId: HOME_MAP, action: 'DELETE', toUserId: ALEX }] },
      { maps: [{ mapId: HOME_MAP, action: 'KEEP' }] },
      { maps: [{ mapId: HOME_MAP, action: 'DELETE' }], leavePhotos: 'yes' },
      [],
    ];
    for (const body of bad) expect((await put('/api/users/leaving-plan', body)).status).toBe(400);
  });
});

describe('admin memberships', () => {
  const asAdmin = () => (testUser().role = 'ADMIN');

  it('are for admins only', async () => {
    expect((await get(`/api/users/admin/plan-grants/${SAM}`)).status).toBe(403);
    signOut();
    expect((await get(`/api/users/admin/plan-grants/${SAM}`)).status).toBe(401);
  });

  it('gives someone else months of a paid plan, then ends it early', async () => {
    asAdmin();
    const { status, data } = await post(`/api/users/admin/plan-grants/${SAM}`, { plan: 'PREMIUM', months: 24, reason: ' Creator ' });
    expect(status).toBe(201);
    expect(data.grant).toMatchObject({ plan: 'PREMIUM', reason: 'Creator', grantedById: USER, active: true });
    expect(effectivePlan(SAM)).toMatchObject({ plan: 'PREMIUM', source: 'COMPLIMENTARY' });
    expect((await get(`/api/users/admin/plan-grants/${SAM}`)).data).toMatchObject({ plan: 'PREMIUM', source: 'COMPLIMENTARY', grants: [{ id: data.grant.id }] });
    expect((await patch(`/api/users/admin/end-plan-grant/${data.grant.id}`)).data.grant.active).toBe(false);
    expect((await patch(`/api/users/admin/end-plan-grant/${data.grant.id}`)).status).toBe(409);
    expect((await patch('/api/users/admin/end-plan-grant/nope')).status).toBe(404);
  });

  it('gives a membership for life with extra maps, as the server does', async () => {
    asAdmin();
    const { status, data } = await post(`/api/users/admin/plan-grants/${SAM}`, { plan: 'PREMIUM', forLife: true, extraMaps: 2 });
    expect(status).toBe(201);
    expect(data.grant).toMatchObject({ plan: 'PREMIUM', endsAt: '9999-12-31T00:00:00.000Z', extraMaps: 2, active: true });
    expect((await post(`/api/users/admin/plan-grants/${SAM}`, { plan: 'REGULAR', forLife: true })).data.grant.extraMaps).toBe(0);
    for (const body of [
      { plan: 'PREMIUM', forLife: true, months: 12 },
      { plan: 'PREMIUM', forLife: 'yes' },
      { plan: 'PREMIUM', forLife: true, extraMaps: -1 },
      { plan: 'PREMIUM', months: 12, extraMaps: 1.5 },
    ]) {
      expect((await post(`/api/users/admin/plan-grants/${SAM}`, body)).status).toBe(400);
    }
  });

  it('refuses a grant to yourself, a free plan, months out of range or no such person', async () => {
    asAdmin();
    expect((await post(`/api/users/admin/plan-grants/${USER}`, { plan: 'PREMIUM', months: 1 })).status).toBe(403);
    expect((await post(`/api/users/admin/plan-grants/${SAM}`, { plan: 'FREE', months: 1 })).status).toBe(400);
    expect((await post(`/api/users/admin/plan-grants/${SAM}`, { plan: 'REGULAR', months: 37 })).status).toBe(400);
    expect((await post('/api/users/admin/plan-grants/nope', { plan: 'REGULAR', months: 1 })).status).toBe(404);
  });

  it('a developer’s memberships only a developer gives or ends, as the server', async () => {
    testUser().role = 'DEVELOPER';
    const { data } = await post(`/api/users/admin/plan-grants/${SAM}`, { plan: 'PREMIUM', forLife: true });
    db().users.find((u) => u.id === SAM).role = 'DEVELOPER';
    asAdmin();
    const refused = await post(`/api/users/admin/plan-grants/${SAM}`, { plan: 'REGULAR', months: 1 });
    expect(refused).toMatchObject({ status: 403, message: 'Only a developer can manage developer accounts.' });
    expect((await patch(`/api/users/admin/end-plan-grant/${data.grant.id}`)).status).toBe(403);
    expect(effectivePlan(SAM)).toMatchObject({ plan: 'PREMIUM', source: 'COMPLIMENTARY' });
    testUser().role = 'DEVELOPER';
    expect((await patch(`/api/users/admin/end-plan-grant/${data.grant.id}`)).data.grant.active).toBe(false);
  });

  // 31 Dec 2026: admins manage members only, as the server
  it('an admin’s memberships only a developer gives or ends, as the server', async () => {
    testUser().role = 'DEVELOPER';
    const { data } = await post(`/api/users/admin/plan-grants/${SAM}`, { plan: 'REGULAR', months: 3 });
    db().users.find((u) => u.id === SAM).role = 'ADMIN';
    asAdmin();
    const refused = await post(`/api/users/admin/plan-grants/${SAM}`, { plan: 'PREMIUM', forLife: true });
    expect(refused).toMatchObject({ status: 403, message: 'Only a developer can manage admin accounts.' });
    expect((await patch(`/api/users/admin/end-plan-grant/${data.grant.id}`)).message).toBe('Only a developer can manage admin accounts.');
    expect(effectivePlan(SAM)).toMatchObject({ plan: 'REGULAR', source: 'COMPLIMENTARY' });
    testUser().role = 'DEVELOPER';
    expect((await patch(`/api/users/admin/end-plan-grant/${data.grant.id}`)).data.grant.active).toBe(false);
  });
});

describe('an admin’s map transfer', () => {
  const transfer = (body) => post('/api/users/admin/transfer-map', body);

  it('moves a map to an active, verified account by address', async () => {
    testUser().role = 'ADMIN';
    const { data } = await transfer({ mapId: SAM_MAP, toEmail: ' JO@example.test ' });
    expect(data.map).toMatchObject({ id: SAM_MAP, ownerId: JO, previousOwnerId: SAM });
    expect(db().maps.find((m) => m.ownerId === SAM && m.isDefault).name).toBe('My map');
  });

  it('refuses no admin, no map, no account, the owner, the admin and an unverified owner-to-be', async () => {
    expect((await transfer({ mapId: SAM_MAP, toEmail: 'jo@example.test' })).status).toBe(403);
    testUser().role = 'ADMIN';
    expect((await transfer({ mapId: 'nope', toEmail: 'jo@example.test' })).status).toBe(404);
    expect((await transfer({ mapId: SAM_MAP, toEmail: 'nope' })).status).toBe(400);
    expect((await transfer({ mapId: SAM_MAP, toEmail: 'paused@example.test' })).status).toBe(400);
    expect((await transfer({ mapId: SAM_MAP, toEmail: 'sam@example.test' })).message).toBe('You already own this map.');
    expect((await transfer({ mapId: SAM_MAP, toEmail: 'test@myplanetview.local' })).status).toBe(403);
    expect((await transfer({ mapId: SAM_MAP, toEmail: 'jo@example.test', keepOldOwnerAsEditor: 'yes' })).status).toBe(400);
    db().users.find((u) => u.id === JO).emailVerified = false;
    expect((await transfer({ mapId: SAM_MAP, toEmail: 'jo@example.test' })).status).toBe(400);
    db().users.find((u) => u.id === SAM).role = 'DEVELOPER';
    expect((await transfer({ mapId: SAM_MAP, toEmail: 'tom@example.test' })).status).toBe(403);
    // Another admin's map too (31 Dec 2026)
    db().users.find((u) => u.id === SAM).role = 'ADMIN';
    expect((await transfer({ mapId: SAM_MAP, toEmail: 'tom@example.test' })).message).toBe('Only a developer can manage admin accounts.');
    expect(db().maps.find((m) => m.id === SAM_MAP).ownerId).toBe(SAM);
    expect(extraMapsPaid(USER)).toBe(1);
  });
});

// Special offers for free members (HISTORY.md job 22): as the server's, a running offer prices the
// next plan; Checkout takes it (once the founding places are gone), and the subscription keeps it
describe('special offers', () => {
  const DAY = 24 * 60 * 60 * 1000;
  const offerFor = (over = {}) => {
    const offer = { id: 'deal-test', userId: USER, percentOff: 25, sentAt: new Date(Date.now() - DAY).toISOString(), endsAt: new Date(Date.now() + 5 * DAY).toISOString(), takenAt: null, plan: null, ...over };
    db().dealOffers.push(offer);
    return offer;
  };

  it('shows a running offer to a free member, none with a subscription', async () => {
    const offer = offerFor();
    expect((await get('/api/billing')).data.deal).toBeNull();
    expect((await get('/api/billing/deal')).data).toEqual({ deal: null });
    noSubscription();
    // Priced in the account's currency: nothing billed, picked or guessed is US dollars
    const deal = { id: offer.id, percentOff: 25, endsAt: offer.endsAt, currency: 'USD', prices: { REGULAR: { MONTH: 599, YEAR: 4499 }, PREMIUM: { MONTH: 749, YEAR: 5999 } } };
    expect((await get('/api/billing')).data.deal).toEqual(deal);
    expect((await get('/api/billing/deal')).data).toEqual({ deal });
    const inPounds = { ...deal, currency: 'GBP', prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } };
    expect((await get('/api/billing', { currency: 'GBP' })).data.deal).toEqual(inPounds);
    expect((await get('/api/billing/deal', { guess: 'GBP' })).data).toEqual({ deal: inPounds });
    signOut();
    expect((await get('/api/billing/deal')).status).toBe(401);
  });

  it('Checkout takes it, once the founding places are gone, and the subscription keeps it', async () => {
    noSubscription();
    db().foundingTaken = 250;
    const offer = offerFor();
    expect((await post('/api/billing/checkout', { plan: 'PREMIUM', interval: 'YEAR' })).status).toBe(200);
    expect(offer).toMatchObject({ plan: 'PREMIUM' });
    expect(offer.takenAt).toBeTruthy();
    const billing = (await get('/api/billing')).data;
    expect(billing.deal).toBeNull();
    expect(billing.dealKept).toEqual({ percentOff: 25, since: offer.takenAt });
    expect((await get('/api/users/export')).data.account.specialOffers).toEqual([{ percentOff: 25, sent: offer.sentAt, ends: offer.endsAt, taken: offer.takenAt, plan: 'PREMIUM' }]);
  });

  it('never with the founding price, nor once ended', async () => {
    noSubscription();
    db().foundingTaken = 10;
    const offer = offerFor();
    await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH' });
    expect(offer.takenAt).toBeNull();
    expect(subscriptionOf(USER)).toMatchObject({ founding: true, dealOfferId: null });

    noSubscription();
    db().foundingTaken = 250;
    db().foundingPlaces = [];
    const ended = offerFor({ id: 'deal-ended', endsAt: new Date(Date.now() - 1000).toISOString() });
    await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH' });
    expect(ended.takenAt).toBeNull();
  });

  it('a trial started while it runs takes it', async () => {
    setMockPlan(USER, 'FREE', 0);
    db().foundingTaken = 250;
    const offer = offerFor();
    expect((await post('/api/billing/trials', { plan: 'REGULAR' })).status).toBe(200);
    expect(offer.plan).toBe('REGULAR');
    expect(subscriptionOf(USER).dealOfferId).toBe(offer.id);
  });

  it('the email’s link stops them, kept as said by unsubscribing', async () => {
    testUser().offerEmails = true;
    const res = await post('/api/emails/unsubscribe?u=mock-user&t=any&l=offers', {});
    expect(res.data).toEqual({ offers: false });
    expect(testUser()).toMatchObject({ offerEmails: false, offerEmailsVia: 'unsubscribe' });
  });
});
