// Influencer codes (docs/API.md, "Promo codes"): made by admins, checked before sign-up,
// and recorded on the new account, whose free days (a creator's code: 60) wait for its first paid Checkout
// (that part is in billing.test.js, which has the fake Stripe).
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { PASSWORD, anon, cleanUp, data, prisma, sentEmails, signUp, testEmail, trackUser } from './helpers.js';

const promoIds = [];
afterAll(async () => {
  await cleanUp();
  await prisma.promoCode.deleteMany({ where: { id: { in: promoIds } } });
});

const tokenOf = (link) => new URL(link).pathname.split('/').pop();

describe('promo codes', () => {
  let admin;
  let code;

  /** Sign up through better-auth with a code; returns the response and the agent. */
  const signUpWith = async (label, promoCode) => {
    const email = testEmail(label);
    const agent = anon();
    const res = await agent.post('/api/auth/sign-up/email').send({ agreedToTerms: true, email, password: PASSWORD, name: label, promoCode });
    const user = await prisma.user.findUnique({ where: { email } });
    if (user) trackUser(user.id);
    return { res, agent, email, user };
  };

  beforeAll(async () => {
    admin = await signUp('PromoAdmin');
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
  });

  it('are made by admins only, unique and well formed', async () => {
    const body = { code: `it-promo-${Date.now() % 100000}`, label: 'Sam Travels (YouTube)', maxUses: 2 };
    const user = await signUp('PromoNotAdmin');
    expect((await user.agent.post('/api/users/admin/promo-codes').send(body)).status).toBe(403);
    const made = await admin.agent.post('/api/users/admin/promo-codes').send(body);
    expect(made.status).toBe(201);
    code = data(made).promoCode;
    promoIds.push(code.id);
    expect(code).toMatchObject({ code: body.code.toUpperCase().replace(/-/g, ''), trialDays: 60, signUps: 0, trials: 0 });
    expect(code).not.toHaveProperty('offerPlan');
    expect((await admin.agent.post('/api/users/admin/promo-codes').send(body)).status).toBe(409);
    expect((await admin.agent.post('/api/users/admin/promo-codes').send({ ...body, code: 'x' })).status).toBe(400);
    expect((await admin.agent.post('/api/users/admin/promo-codes').send({ ...body, code: 'ITOTHER', maxUses: 0 })).status).toBe(400);
  });

  it('can be checked before signing up, without the label', async () => {
    const res = await anon().get(`/api/promo-codes/${code.code.toLowerCase()}`);
    expect(res.status).toBe(200);
    expect(data(res).promoCode).toEqual({ code: code.code, freePlan: null, trialDays: 60, fromFriend: null });
    expect((await anon().get('/api/promo-codes/NOSUCHCODE')).status).toBe(404);
  });

  it('refuse a sign-up with a code that does not work, and make no account', async () => {
    const { res, user } = await signUpWith('PromoBadCode', 'NOSUCHCODE');
    expect(res.status).toBe(400);
    expect(res.body.message).toMatch(/isn't valid/);
    expect(user).toBeNull();
  });

  it('go on the new account, whose free month waits for a paid Checkout', async () => {
    const { res, user, email, agent } = await signUpWith('PromoFollower', code.code);
    expect(res.status).toBe(200);
    expect(await prisma.profile.findUnique({ where: { userId: user.id } })).toMatchObject({ promoCodeId: code.id, promoTrialUsedAt: null });

    await vi.waitFor(() => expect(sentEmails().filter((e) => e.to === email && e.template === 'userVerificationEmail')).toHaveLength(1));
    const [verify] = sentEmails().filter((e) => e.to === email && e.template === 'userVerificationEmail');
    expect((await agent.get(`/api/auth/verify-email?token=${tokenOf(verify.context.confirmationUrl)}`)).status).toBe(200);

    // Verifying gives no membership: the month is a trial on the first paid Checkout
    expect(await prisma.planGrant.count({ where: { userId: user.id } })).toBe(0);
    expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'FREE', promoTrial: { code: code.code, days: 60 } });
  });

  it('of your own can give a plan for life: First Class from sign-up, with no end and no free month', async () => {
    const made = await admin.agent
      .post('/api/users/admin/promo-codes')
      .send({ code: `it-life-${Date.now() % 100000}`, label: 'Friends and family', freePlan: 'PREMIUM' });
    expect(made.status).toBe(201);
    const life = data(made).promoCode;
    promoIds.push(life.id);
    expect(life).toMatchObject({ freePlan: 'PREMIUM', trialDays: 0 });
    expect(life).not.toHaveProperty('createdById');
    expect(data(await anon().get(`/api/promo-codes/${life.code}`)).promoCode).toEqual({ code: life.code, freePlan: 'PREMIUM', trialDays: 0, fromFriend: null });
    // Only a paid plan, and never changed once made
    expect((await admin.agent.post('/api/users/admin/promo-codes').send({ code: 'ITLIFEFREE', label: 'x', freePlan: 'FREE' })).status).toBe(400);
    expect((await admin.agent.patch(`/api/users/admin/promo-codes/${life.id}`).send({ freePlan: 'REGULAR' })).status).toBe(400);

    const { res, user, email, agent } = await signUpWith('PromoForLife', life.code);
    expect(res.status).toBe(200);
    // Nothing until the address is verified
    expect(await prisma.planGrant.count({ where: { userId: user.id } })).toBe(0);
    expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'FREE', promoTrial: null });

    await vi.waitFor(() => expect(sentEmails().filter((e) => e.to === email && e.template === 'userVerificationEmail')).toHaveLength(1));
    const [verify] = sentEmails().filter((e) => e.to === email && e.template === 'userVerificationEmail');
    expect((await agent.get(`/api/auth/verify-email?token=${tokenOf(verify.context.confirmationUrl)}`)).status).toBe(200);
    const grants = await prisma.planGrant.findMany({ where: { userId: user.id } });
    expect(grants).toEqual([expect.objectContaining({ plan: 'PREMIUM', grantedById: admin.user.id })]);
    expect(grants[0].endsAt.toISOString()).toBe('9999-12-31T00:00:00.000Z');
    expect(grants[0].reason).toMatch(/for life/);
    const billing = data(await agent.get('/api/billing'));
    expect(billing).toMatchObject({ plan: 'PREMIUM', source: 'COMPLIMENTARY', promoTrial: null });
    expect(billing.grant).toMatchObject({ plan: 'PREMIUM', endsAt: '9999-12-31T00:00:00.000Z' });

    // Given once: another change to the verified account gives no second membership
    expect((await agent.post('/api/auth/update-user').send({ name: 'Promo For Life' })).status).toBe(200);
    expect(await prisma.planGrant.count({ where: { userId: user.id } })).toBe(1);
  });

  it('hold their limit when sign-ups come at the same moment', async () => {
    const made = await admin.agent
      .post('/api/users/admin/promo-codes')
      .send({ code: `it-one-${Date.now() % 100000}`, label: 'One person only', maxUses: 1, freePlan: 'REGULAR' });
    const one = data(made).promoCode;
    promoIds.push(one.id);
    const results = await Promise.all(['PromoRaceA', 'PromoRaceB', 'PromoRaceC'].map((label) => signUpWith(label, one.code)));
    // Every account is made (the code was usable when each was checked), but only one has it
    expect(results.every((r) => r.res.status === 200)).toBe(true);
    expect(await prisma.profile.count({ where: { promoCodeId: one.id } })).toBe(1);
  });

  // 25 Dec 2026: a trial may start before the email link is clicked; past the day's hold, an
  // unverified account counts only once its free days have started
  it('count an unverified account whose free days started, after the day’s hold too', async () => {
    const made = await admin.agent.post('/api/users/admin/promo-codes').send({ code: `it-hold-${Date.now() % 100000}`, label: 'Held', maxUses: 1 });
    const held = data(made).promoCode;
    promoIds.push(held.id);
    const first = await signUpWith('PromoHeldA', held.code);
    expect(first.res.status).toBe(200);
    const dayAgo = new Date(Date.now() - 25 * 60 * 60 * 1000);
    await prisma.user.update({ where: { id: first.user.id }, data: { createdAt: dayAgo } });
    // Unverified, a day old, no free days: the place is free again
    expect(data(await anon().get(`/api/promo-codes/${held.code}`)).promoCode).toMatchObject({ code: held.code });
    // Its free days started: the code is used up
    await prisma.profile.update({ where: { userId: first.user.id }, data: { promoTrialUsedAt: new Date() } });
    expect((await anon().get(`/api/promo-codes/${held.code}`)).status).toBe(404);
    expect((await signUpWith('PromoHeldB', held.code)).res.status).toBe(400);
  });

  it('stop at their limit, and when turned off', async () => {
    expect((await signUpWith('PromoSecond', code.code)).res.status).toBe(200);
    expect((await signUpWith('PromoThird', code.code)).res.status).toBe(400);

    const listed = data(await admin.agent.get('/api/users/admin/promo-codes')).promoCodes.find((p) => p.id === code.id);
    expect(listed).toMatchObject({ signUps: 2, verified: 1, trials: 0, paying: 0 });

    const off = await admin.agent.patch(`/api/users/admin/promo-codes/${code.id}`).send({ active: false, maxUses: null });
    expect(data(off).promoCode).toMatchObject({ active: false, maxUses: null, code: code.code });
    expect((await anon().get(`/api/promo-codes/${code.code}`)).status).toBe(404);
    expect((await admin.agent.patch(`/api/users/admin/promo-codes/${code.id}`).send({ code: 'RENAMED' })).status).toBe(400);
  });
});
