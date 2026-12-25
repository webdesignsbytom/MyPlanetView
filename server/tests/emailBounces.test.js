import crypto from 'node:crypto';
import { describe, expect, it } from 'vitest';
import { addressBounced, bounceAction, eventRecipients, verifyResendWebhook } from '../src/utils/emailBounces.js';

const KEY = Buffer.from('a webhook signing key, 32 bytes!');
const SECRET = `whsec_${KEY.toString('base64')}`;
const NOW = Date.UTC(2026, 11, 26, 2, 0, 0);
const T = String(NOW / 1000);
const BODY = JSON.stringify({ type: 'email.bounced', data: { to: ['ann@example.com'] } });
const sign = (id, timestamp, body, key = KEY) => crypto.createHmac('sha256', key).update(`${id}.${timestamp}.${body}`).digest('base64');
const check = (over = {}) =>
  verifyResendWebhook({ id: 'msg_1', timestamp: T, signature: `v1,${sign('msg_1', T, BODY)}`, body: BODY, secret: SECRET, now: NOW, ...over });

describe('verifyResendWebhook', () => {
  it('takes a notice signed with the secret', () => {
    expect(check()).toBe(true);
  });

  it('takes the secret without its whsec_ prefix too', () => {
    expect(check({ secret: KEY.toString('base64') })).toBe(true);
  });

  it('takes any one good signature of several (a secret being changed)', () => {
    const other = sign('msg_1', T, BODY, Buffer.from('the old key, also thirty-two by!'));
    expect(check({ signature: `v1,${other} v1,${sign('msg_1', T, BODY)}` })).toBe(true);
  });

  it('refuses a changed body, id or time', () => {
    expect(check({ body: BODY.replace('ann', 'bob') })).toBe(false);
    expect(check({ id: 'msg_2' })).toBe(false);
    expect(check({ timestamp: String(NOW / 1000 + 1) })).toBe(false);
  });

  it('refuses another secret', () => {
    expect(check({ secret: `whsec_${Buffer.from('somebody else’s key, 32 bytes!!').toString('base64')}` })).toBe(false);
  });

  it('refuses a notice more than 5 minutes old or ahead', () => {
    expect(check({ now: NOW + 301_000 })).toBe(false);
    expect(check({ now: NOW - 301_000 })).toBe(false);
    expect(check({ now: NOW + 299_000 })).toBe(true);
  });

  it('refuses anything missing or malformed', () => {
    expect(check({ id: undefined })).toBe(false);
    expect(check({ signature: undefined })).toBe(false);
    expect(check({ signature: '' })).toBe(false);
    expect(check({ signature: `v2,${sign('msg_1', T, BODY)}` })).toBe(false);
    expect(check({ signature: 'v1,' })).toBe(false);
    expect(check({ timestamp: undefined })).toBe(false);
    expect(check({ timestamp: '17x' })).toBe(false);
    expect(check({ secret: '' })).toBe(false);
    expect(check({ secret: undefined })).toBe(false);
    expect(check({ secret: 'whsec_' })).toBe(false);
  });
});

describe('eventRecipients', () => {
  it('gives the bare addresses, lower-cased, each once', () => {
    const event = { data: { to: ['Ann@Example.com', 'Bob <bob@example.com>', 'ann@example.com '] } };
    expect(eventRecipients(event)).toEqual(['ann@example.com', 'bob@example.com']);
  });

  it('takes a single address, and skips what isn’t one', () => {
    expect(eventRecipients({ data: { to: 'ann@example.com' } })).toEqual(['ann@example.com']);
    expect(eventRecipients({ data: { to: ['nobody', 7, null] } })).toEqual([]);
    expect(eventRecipients({})).toEqual([]);
    expect(eventRecipients(null)).toEqual([]);
  });
});

describe('bounceAction', () => {
  const bounce = (type) => ({ type: 'email.bounced', data: { bounce: { type } } });

  it('counts a permanent bounce only', () => {
    expect(bounceAction(bounce('Permanent'))).toBe('bounced');
    expect(bounceAction(bounce('permanent'))).toBe('bounced');
    expect(bounceAction(bounce('Transient'))).toBe(null);
    expect(bounceAction(bounce('Undetermined'))).toBe(null);
    expect(bounceAction({ type: 'email.bounced', data: {} })).toBe(null);
  });

  it('counts a spam report', () => {
    expect(bounceAction({ type: 'email.complained', data: {} })).toBe('complained');
  });

  it('ignores everything else', () => {
    expect(bounceAction({ type: 'email.delivered' })).toBe(null);
    expect(bounceAction({ type: 'email.opened' })).toBe(null);
    expect(bounceAction(null)).toBe(null);
  });
});

describe('addressBounced', () => {
  it('is true while the bounced address is still the account’s', () => {
    expect(addressBounced({ email: 'ann@example.com', bouncedEmail: 'ann@example.com' })).toBe(true);
    expect(addressBounced({ email: 'Ann@example.com', bouncedEmail: 'ann@example.com' })).toBe(true);
  });

  it('is false once the address has changed, or when nothing bounced', () => {
    expect(addressBounced({ email: 'ann@new.example.com', bouncedEmail: 'ann@example.com' })).toBe(false);
    expect(addressBounced({ email: 'ann@example.com', bouncedEmail: null })).toBe(false);
    expect(addressBounced(null)).toBe(false);
  });
});
