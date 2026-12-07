// Free trials (docs/API.md "Free trials"; 7 Dec 2026, the user's wish): 30 days of Business or
// First Class with no card, as a complimentary membership; once per plan per account; a
// Business member keeps paying Business; the reminders a week and a day before the end.
import { afterAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, givePlan, prisma, sentEmails, signUp } from './helpers.js';

afterAll(cleanUp);

const DAY = 24 * 60 * 60 * 1000;
const CRON = 'trials-cron-secret';

const billingOf = async (agent) => data(await agent.get('/api/billing'));
const capOf = async (agent, mapId) => data(await agent.get(`/api/maps/${mapId}`)).map.uploadRules.photosPerCountry;

/** Move an account's trial of `plan` (and its membership) to end `days` from now. */
async function endTrialIn(userId, plan, days) {
  const trial = await prisma.planTrial.findUnique({ where: { userId_plan: { userId, plan } } });
  const endsAt = new Date(Date.now() + days * DAY);
  const startedAt = new Date(endsAt.getTime() - 30 * DAY);
  await prisma.planTrial.update({ where: { id: trial.id }, data: { endsAt, startedAt } });
  await prisma.planGrant.update({ where: { id: trial.grantId }, data: { endsAt, startsAt: startedAt } });
}

const runEmails = () => anon().get('/api/emails/on-this-day/cron').set('Authorization', `Bearer ${CRON}`);
const trialEmailsTo = (email) => sentEmails().filter((e) => e.kind === 'billing' && e.to === email);

describe('free trials', () => {
  it('Economy tries Business: 30 days of its limits at once, once', async () => {
    const { agent, user } = await signUp('Trial economy');
    const map = await defaultMapOf(agent);
    const before = await billingOf(agent);
    expect(before).toMatchObject({ plan: 'FREE', trials: ['REGULAR', 'PREMIUM'], trial: null, basePlan: 'FREE', subscriptionPlan: null });
    expect(await capOf(agent, map.id)).toBe(30);

    const started = await agent.post('/api/billing/trials').send({ plan: 'REGULAR' });
    expect(started.status).toBe(201);
    const { billing } = data(started);
    expect(billing).toMatchObject({ plan: 'REGULAR', source: 'COMPLIMENTARY', basePlan: 'FREE', baseSource: 'FREE', trials: ['PREMIUM'] });
    expect(billing.trial).toMatchObject({ plan: 'REGULAR', planName: 'Business', daysLeft: 30 });
    expect(await capOf(agent, map.id)).toBe(200);
    // A membership named for it, and the trial kept
    const grants = await prisma.planGrant.findMany({ where: { userId: user.id } });
    expect(grants).toHaveLength(1);
    expect(grants[0]).toMatchObject({ plan: 'REGULAR', reason: 'Free trial' });
    expect(Math.round((grants[0].endsAt - grants[0].startsAt) / DAY)).toBe(30);
    expect(data(await agent.get('/api/billing/trial')).trial).toMatchObject({ plan: 'REGULAR', daysLeft: 30 });

    // Not twice, and never a plan that isn't paid
    expect((await agent.post('/api/billing/trials').send({ plan: 'REGULAR' })).status).toBe(409);
    expect((await agent.post('/api/billing/trials').send({ plan: 'FREE' })).status).toBe(400);
    expect((await agent.post('/api/billing/trials').send({})).status).toBe(400);

    // Ended: back to Economy, nothing to try but First Class
    await endTrialIn(user.id, 'REGULAR', -1);
    expect(await billingOf(agent)).toMatchObject({ plan: 'FREE', trial: null, trials: ['PREMIUM'] });
    expect(await capOf(agent, map.id)).toBe(30);
    expect(data(await agent.get('/api/billing/trial')).trial).toBeNull();
    expect((await agent.post('/api/billing/trials').send({ plan: 'REGULAR' })).status).toBe(409);
  });

  it('a Business member tries First Class and keeps paying Business', async () => {
    const { agent, user } = await signUp('Trial business');
    const map = await defaultMapOf(agent);
    await givePlan(user.id, { plan: 'REGULAR' });
    expect(await billingOf(agent)).toMatchObject({ plan: 'REGULAR', trials: ['PREMIUM'], subscriptionPlan: 'REGULAR' });
    expect((await agent.post('/api/billing/trials').send({ plan: 'REGULAR' })).status).toBe(409);

    const { billing } = data(await agent.post('/api/billing/trials').send({ plan: 'PREMIUM' }));
    expect(billing).toMatchObject({ plan: 'PREMIUM', basePlan: 'REGULAR', baseSource: 'STRIPE', trials: [], status: 'active' });
    expect(billing.trial).toMatchObject({ plan: 'PREMIUM', planName: 'First Class' });
    expect(await capOf(agent, map.id)).toBe(1000);
    // Nothing in Stripe changed
    expect(await prisma.subscription.findUnique({ where: { userId: user.id } })).toMatchObject({ plan: 'REGULAR', status: 'active' });

    await endTrialIn(user.id, 'PREMIUM', -1);
    expect(await billingOf(agent)).toMatchObject({ plan: 'REGULAR', trial: null, trials: [] });
  });

  it('none for First Class, for a plan once paid for, or without a verified address', async () => {
    const top = await signUp('Trial first');
    await givePlan(top.user.id, { plan: 'PREMIUM' });
    expect((await billingOf(top.agent)).trials).toEqual([]);
    expect((await top.agent.post('/api/billing/trials').send({ plan: 'PREMIUM' })).status).toBe(409);

    // Paid for Business once, cancelled since: First Class only
    const lapsed = await signUp('Trial lapsed');
    await givePlan(lapsed.user.id, { plan: 'REGULAR', status: 'canceled' });
    expect(await billingOf(lapsed.agent)).toMatchObject({ plan: 'FREE', trials: ['PREMIUM'] });

    const unverified = await signUp('Trial unverified', { verified: false });
    expect((await unverified.agent.post('/api/billing/trials').send({ plan: 'REGULAR' })).status).toBe(403);
    expect((await anon().post('/api/billing/trials').send({ plan: 'REGULAR' })).status).toBe(401);
  });

  it('two at once give one trial', async () => {
    const { agent, user } = await signUp('Trial twice');
    const [a, b] = await Promise.all([
      agent.post('/api/billing/trials').send({ plan: 'PREMIUM' }),
      agent.post('/api/billing/trials').send({ plan: 'PREMIUM' }),
    ]);
    expect([a.status, b.status].sort()).toEqual([201, 409]);
    expect(await prisma.planGrant.count({ where: { userId: user.id } })).toBe(1);
  });
});

describe('the reminders before a trial ends', () => {
  it('a week before and the day before, once each, from the daily run', async () => {
    process.env.CRON_SECRET = CRON;
    const { agent, user } = await signUp('Trial reminders');
    await agent.post('/api/billing/trials').send({ plan: 'PREMIUM' });

    // 20 days left: nothing yet
    await endTrialIn(user.id, 'PREMIUM', 20);
    expect((await runEmails()).status).toBe(200);
    expect(trialEmailsTo(user.email)).toHaveLength(0);

    await endTrialIn(user.id, 'PREMIUM', 6.9);
    const run = await runEmails();
    expect(data(run).trials).toMatchObject({ quotaReached: false });
    expect(data(run).trials.sent).toBeGreaterThanOrEqual(1);
    const [week] = trialEmailsTo(user.email);
    expect(week).toMatchObject({ subject: 'Your First Class trial ends in 7 days', template: 'trialEndingEmail' });
    expect(week.context.keepUrl).toMatch(/\/account#account-plan-heading$/);
    // Not again the next run
    await runEmails();
    expect(trialEmailsTo(user.email)).toHaveLength(1);

    await endTrialIn(user.id, 'PREMIUM', 0.5);
    await runEmails();
    await runEmails();
    const emails = trialEmailsTo(user.email);
    expect(emails.map((e) => e.subject)).toEqual(['Your First Class trial ends in 7 days', 'Your First Class trial ends tomorrow']);
  });

  it('none once the account has chosen the plan', async () => {
    const { agent, user } = await signUp('Trial kept');
    await agent.post('/api/billing/trials').send({ plan: 'REGULAR' });
    await givePlan(user.id, { plan: 'REGULAR' });
    await endTrialIn(user.id, 'REGULAR', 3);
    await runEmails();
    expect(trialEmailsTo(user.email)).toHaveLength(0);
    // And no note of days left: Business is theirs
    expect(data(await agent.get('/api/billing/trial')).trial).toBeNull();
  });
});
