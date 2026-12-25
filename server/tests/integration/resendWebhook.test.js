// Resend's webhook (docs/API.md "Bounces"; 26 Dec 2026): signed notices only; a permanent bounce
// is noted on the account and holds back "On this day", "Welcome home" and special offers until
// the address changes, and the account page says so; a spam report switches every email the
// person can stop off.
import crypto from 'node:crypto';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

const { findDealCandidates } = await import('../../src/domain/dealOffers.js');
const { findOnThisDayCandidates } = await import('../../src/domain/onThisDay.js');
const { findTripShareCandidates } = await import('../../src/domain/tripShare.js');

const KEY = crypto.randomBytes(24);
const SECRET = `whsec_${KEY.toString('base64')}`;
const PATH = '/api/emails/resend-webhook';
let savedSecret;

beforeAll(() => {
  savedSecret = process.env.RESEND_WEBHOOK_SECRET;
  process.env.RESEND_WEBHOOK_SECRET = SECRET;
});
afterAll(async () => {
  if (savedSecret === undefined) delete process.env.RESEND_WEBHOOK_SECRET;
  else process.env.RESEND_WEBHOOK_SECRET = savedSecret;
  await cleanUp();
});

/** POST a notice as Resend does: raw JSON, signed with the secret (or `key`). */
function notify(event, { key = KEY, id = `msg_${crypto.randomUUID()}`, at = Math.floor(Date.now() / 1000) } = {}) {
  const body = JSON.stringify(event);
  const signature = crypto.createHmac('sha256', key).update(`${id}.${at}.${body}`).digest('base64');
  return anon()
    .post(PATH)
    .set('Content-Type', 'application/json')
    .set('svix-id', id)
    .set('svix-timestamp', String(at))
    .set('svix-signature', `v1,${signature}`)
    .send(body);
}

const bounced = (email, type = 'Permanent') => ({
  type: 'email.bounced',
  created_at: new Date().toISOString(),
  data: { email_id: 'em_1', from: 'memories@myplanetview.me', to: [email], subject: 'On this day', bounce: { type, subType: 'General', message: 'No such user' } },
});
const complained = (email) => ({
  type: 'email.complained',
  created_at: new Date().toISOString(),
  data: { email_id: 'em_2', from: 'memories@myplanetview.me', to: [email], subject: 'On this day' },
});
const bounceState = (userId) => prisma.user.findUnique({ where: { id: userId }, select: { bouncedEmail: true, bouncedEmailAt: true } });

describe('the webhook’s checks', () => {
  it('refuses a notice with a bad signature, or none, and changes nothing', async () => {
    const ann = await signUp('BounceUnsigned');
    const forged = await notify(bounced(ann.email), { key: crypto.randomBytes(24) });
    expect(forged.status).toBe(400);
    expect((await anon().post(PATH).set('Content-Type', 'application/json').send(JSON.stringify(bounced(ann.email)))).status).toBe(400);
    const old = await notify(bounced(ann.email), { at: Math.floor(Date.now() / 1000) - 600 });
    expect(old.status).toBe(400);
    expect(await bounceState(ann.user.id)).toEqual({ bouncedEmail: null, bouncedEmailAt: null });
  });

  it('answers 503 while the secret isn’t set', async () => {
    delete process.env.RESEND_WEBHOOK_SECRET;
    try {
      const res = await notify(bounced('nobody@example.com'));
      expect(res.status).toBe(503);
      expect(res.body.message).toBe('Email notices aren’t set up.');
    } finally {
      process.env.RESEND_WEBHOOK_SECRET = SECRET;
    }
  });

  it('thanks Resend for notices it has no use for', async () => {
    const ann = await signUp('BounceOther');
    for (const event of [bounced(ann.email, 'Transient'), { type: 'email.delivered', data: { to: [ann.email] } }, bounced('no-account@example.com')]) {
      const res = await notify(event);
      expect(res.status).toBe(200);
      expect(res.body).toEqual({ received: true, updated: 0 });
    }
    expect((await bounceState(ann.user.id)).bouncedEmail).toBe(null);
  });
});

describe('a permanent bounce', () => {
  let ann;
  let trip;

  beforeAll(async () => {
    ann = await signUp('BounceAnn');
    const map = await defaultMapOf(ann.agent);
    trip = data(await ann.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Lisbon', startDate: '2033-04-01', endDate: '2033-04-08' })).trip;
    expect((await uploadPhoto(ann.agent, map.id, { countryCode: 'PT', takenAt: '2020-04-09T12:00:00.000Z' })).status).toBe(201);
    expect((await ann.agent.put('/api/users/email-preferences').send({ offers: true })).status).toBe(200);
  });

  const onThisDay = async () =>
    (await findOnThisDayCandidates({ month: 4, days: [9], before: new Date('2026-01-01'), sentBefore: new Date('2026-01-01') })).map((r) => r.userId);
  const welcomeHome = async () => (await findTripShareCandidates({ from: new Date('2033-04-08'), to: new Date('2033-04-08') })).map((r) => r.tripId);
  const deals = async () => (await findDealCandidates({ now: new Date(), signedUpBefore: new Date(Date.now() + 60_000), gapStart: new Date(0) })).map((r) => r.userId);

  it('holds the optional emails back and says so on the account page, until the address changes', async () => {
    expect(await onThisDay()).toContain(ann.user.id);
    expect(await welcomeHome()).toContain(trip.id);
    expect(await deals()).toContain(ann.user.id);
    expect(data(await ann.agent.get('/api/users/email-preferences')).addressBounced).toBe(false);

    // Resend writes the address as it was sent; its case doesn't matter
    const res = await notify(bounced(ann.email.toUpperCase()));
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ received: true, updated: 1 });
    const state = await bounceState(ann.user.id);
    expect(state.bouncedEmail).toBe(ann.email);
    expect(state.bouncedEmailAt).toBeInstanceOf(Date);

    expect(await onThisDay()).not.toContain(ann.user.id);
    expect(await welcomeHome()).not.toContain(trip.id);
    expect(await deals()).not.toContain(ann.user.id);
    expect(data(await ann.agent.get('/api/users/email-preferences'))).toMatchObject({ onThisDay: true, tripShare: true, offers: true, addressBounced: true });
    expect(data(await ann.agent.get('/api/users/export')).account.emails.addressBouncedAt).toBe(state.bouncedEmailAt.toISOString());

    // The same notice again (Resend retries) changes nothing more
    expect((await notify(bounced(ann.email))).status).toBe(200);

    // A new address starts clean: everything comes again
    await prisma.user.update({ where: { id: ann.user.id }, data: { email: `new-${ann.email}` } });
    expect(await onThisDay()).toContain(ann.user.id);
    expect(await welcomeHome()).toContain(trip.id);
    expect(await deals()).toContain(ann.user.id);
    expect(data(await ann.agent.get('/api/users/email-preferences')).addressBounced).toBe(false);
    expect(data(await ann.agent.get('/api/users/export')).account.emails.addressBouncedAt).toBe(null);
  });

  it('is logged with the account’s id, never the address', async () => {
    const event = await prisma.appEvent.findFirst({ where: { action: 'Email Bounced', targetId: ann.user.id } });
    expect(event).not.toBe(null);
    expect(event.message).not.toContain('@');
  });
});

describe('a spam report', () => {
  it('switches every email they can stop off, kept as "spam-report"', async () => {
    const bob = await signUp('BounceBob');
    expect((await bob.agent.put('/api/users/email-preferences').send({ offers: true })).status).toBe(200);
    const res = await notify(complained(bob.email));
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ received: true, updated: 1 });
    expect(data(await bob.agent.get('/api/users/email-preferences'))).toEqual({ onThisDay: false, tripShare: false, offers: false, addressBounced: false });
    const profile = await prisma.profile.findUnique({ where: { userId: bob.user.id }, select: { offerEmailsVia: true, offerEmailsAt: true } });
    expect(profile.offerEmailsVia).toBe('spam-report');
    expect(profile.offerEmailsAt).toBeInstanceOf(Date);
    expect(await prisma.appEvent.findFirst({ where: { action: 'Spam Reported', targetId: bob.user.id } })).not.toBe(null);
  });

  it('works for an account with no profile row yet', async () => {
    const cy = await signUp('BounceCy');
    await prisma.profile.deleteMany({ where: { userId: cy.user.id } });
    expect((await notify(complained(cy.email))).status).toBe(200);
    expect(data(await cy.agent.get('/api/users/email-preferences'))).toMatchObject({ onThisDay: false, tripShare: false, offers: false });
  });
});
