// Special offers emails (docs/API.md "Emails"; 17 Dec 2026): off unless the person says yes, at
// sign-up or on the account page, each answer kept with when and where (the consent record),
// and in "Download my data".
import request from 'supertest';
import { afterAll, describe, expect, it } from 'vitest';
import app from '../../src/server.js';
import { ORIGIN, PASSWORD, anon, cleanUp, data, prisma, signUp, testEmail, trackUser } from './helpers.js';

afterAll(cleanUp);

/** A sign-up as the sign-up page sends it, with or without the box ticked. */
async function signUpWith(label, extra) {
  const email = testEmail(label);
  const agent = request.agent(app).set('Origin', ORIGIN);
  const res = await agent.post('/api/auth/sign-up/email').send({ agreedToTerms: true, email, password: PASSWORD, name: label, ...extra });
  expect(res.status).toBe(200);
  const user = await prisma.user.update({ where: { email }, data: { emailVerified: true } });
  trackUser(user.id);
  return { agent, user };
}

const answerOf = (userId) =>
  prisma.profile.findUnique({ where: { userId }, select: { offerEmails: true, offerEmailsAt: true, offerEmailsVia: true } });

describe('special offers at sign-up', () => {
  it('are on, with when and where, when the box is ticked', async () => {
    const before = Date.now();
    const { agent, user } = await signUpWith('Offers Yes', { offerEmails: true });
    const answer = await answerOf(user.id);
    expect(answer).toMatchObject({ offerEmails: true, offerEmailsVia: 'sign-up' });
    expect(answer.offerEmailsAt.getTime()).toBeGreaterThanOrEqual(before - 1000);
    expect(data(await agent.get('/api/users/email-preferences'))).toEqual({ onThisDay: true, tripShare: true, offers: true, addressBounced: false });
  });

  it('stay off, with no answer recorded, when it isn’t', async () => {
    for (const [label, extra] of [['Offers Unticked', {}], ['Offers False', { offerEmails: false }], ['Offers Text', { offerEmails: 'true' }]]) {
      const { agent, user } = await signUpWith(label, extra);
      const answer = await answerOf(user.id);
      expect(answer?.offerEmails ?? false).toBe(false);
      expect(answer?.offerEmailsAt ?? null).toBeNull();
      expect(data(await agent.get('/api/users/email-preferences')).offers).toBe(false);
    }
  });
});

describe('special offers on the account page', () => {
  it('are switched on and off, each answer kept with when and “account”', async () => {
    const { agent, user } = await signUp('Offers Switch');
    expect(data(await agent.put('/api/users/email-preferences').send({ offers: true }))).toEqual({ onThisDay: true, tripShare: true, offers: true });
    const on = await answerOf(user.id);
    expect(on).toMatchObject({ offerEmails: true, offerEmailsVia: 'account' });

    const off = data(await agent.put('/api/users/email-preferences').send({ offers: false }));
    expect(off).toEqual({ onThisDay: true, tripShare: true, offers: false });
    const later = await answerOf(user.id);
    expect(later).toMatchObject({ offerEmails: false, offerEmailsVia: 'account' });
    expect(later.offerEmailsAt.getTime()).toBeGreaterThanOrEqual(on.offerEmailsAt.getTime());
  });

  it('change nothing else, and nothing else changes them', async () => {
    const { agent, user } = await signUpWith('Offers Others', { offerEmails: true });
    const atSignUp = await answerOf(user.id);
    expect(data(await agent.put('/api/users/email-preferences').send({ onThisDay: false }))).toEqual({ onThisDay: false, tripShare: true, offers: true });
    expect(await answerOf(user.id)).toEqual(atSignUp);
  });

  it('take only true or false', async () => {
    const { agent } = await signUp('Offers Bad');
    expect((await agent.put('/api/users/email-preferences').send({ offers: 'yes' })).status).toBe(400);
    expect((await agent.put('/api/users/email-preferences').send({ offers: null })).status).toBe(400);
    expect((await anon().put('/api/users/email-preferences').send({ offers: true })).status).toBe(401);
  });
});

describe('“Download my data”', () => {
  it('carries the answer, with when and where', async () => {
    const { agent } = await signUpWith('Offers Export', { offerEmails: true });
    const emails = data(await agent.get('/api/users/export')).account.emails;
    expect(emails).toMatchObject({ onThisDay: true, tripShare: true, offers: true, offersAnsweredVia: 'sign-up' });
    expect(typeof emails.offersAnsweredAt).toBe('string');

    const { agent: quiet } = await signUp('Offers Export None');
    expect(data(await quiet.get('/api/users/export')).account.emails).toMatchObject({ offers: false, offersAnsweredAt: null, offersAnsweredVia: null });
  });
});
