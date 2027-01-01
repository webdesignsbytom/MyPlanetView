// The sign-up form's "I'm 13 or over and agree to the terms" box (utils/termsAgreement.js; 1 Jan
// 2027): no account without the tick; with it, the profile keeps when and the terms' version,
// and "Download my data" shows them.
import request from 'supertest';
import { afterAll, describe, expect, it } from 'vitest';
import app from '../../src/server.js';
import { ORIGIN, PASSWORD, cleanUp, data, prisma, testEmail, trackUser } from './helpers.js';

afterAll(cleanUp);

const TERMS_REQUIRED = 'Please confirm you’re 13 or over and agree to the terms and conditions to continue.';

/** A sign-up as the sign-up page sends it, with `extra` in place of (or beside) the box. */
async function signUpWith(label, extra) {
  const email = testEmail(label);
  const agent = request.agent(app).set('Origin', ORIGIN);
  const res = await agent.post('/api/auth/sign-up/email').send({ email, password: PASSWORD, name: label, ...extra });
  const user = await prisma.user.findUnique({ where: { email } });
  if (user) trackUser(user.id);
  return { agent, res, user, email };
}

const recordOf = (userId) =>
  prisma.profile.findUnique({ where: { userId }, select: { termsAgreedAt: true, termsVersion: true } });

describe('the terms box at sign-up', () => {
  it('refuses a sign-up without the tick, and makes no account', async () => {
    for (const [label, extra] of [['No Box', {}], ['Box False', { agreedToTerms: false }], ['Box Text', { agreedToTerms: 'true' }]]) {
      const { res, user } = await signUpWith(label, extra);
      expect(res.status, label).toBe(400);
      expect(res.body.message, label).toBe(TERMS_REQUIRED);
      expect(user, label).toBeNull();
    }
  });

  it('keeps when it was ticked and the version of the terms the page showed', async () => {
    const before = Date.now();
    const { res, user } = await signUpWith('Terms Yes', { agreedToTerms: true, termsVersion: '1.30.0' });
    expect(res.status).toBe(200);
    const record = await recordOf(user.id);
    expect(record.termsVersion).toBe('1.30.0');
    expect(record.termsAgreedAt.getTime()).toBeGreaterThanOrEqual(before - 1000);
    expect(record.termsAgreedAt.getTime()).toBeLessThanOrEqual(Date.now() + 1000);
  });

  it('keeps the date without a version when none, or a malformed one, comes', async () => {
    const { res, user } = await signUpWith('Terms Odd', { agreedToTerms: true, termsVersion: 'latest<script>' });
    expect(res.status).toBe(200);
    const record = await recordOf(user.id);
    expect(record.termsVersion).toBeNull();
    expect(record.termsAgreedAt).toBeInstanceOf(Date);
  });

  it('shows the record in "Download my data"', async () => {
    const { agent, res } = await signUpWith('Terms Export', { agreedToTerms: true, termsVersion: '1.30.0' });
    expect(res.status).toBe(200);
    const { account } = data(await agent.get('/api/users/export'));
    expect(account.agreedToTermsVersion).toBe('1.30.0');
    expect(account.agreedToTermsAt).toMatch(/^\d{4}-\d{2}-\d{2}T/);
  });
});
