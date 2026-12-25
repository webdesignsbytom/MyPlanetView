// Resend's webhook (docs/API.md "Bounces"; 26 Dec 2026): its signature, what an event means, and
// whether an account's address is the one that bounced. Pure; tests/emailBounces.test.js.
import crypto from 'node:crypto';
import { tidyEmail } from './email.js';

export const RESEND_EVENTS = Object.freeze({ bounced: 'email.bounced', complained: 'email.complained' });

/**
 * Resend signs each notice the Standard Webhooks way (through Svix): an HMAC-SHA256 of
 * `<id>.<timestamp>.<raw body>`, keyed with the secret's base64 part (after `whsec_`), sent in
 * base64 as one or more `v1,<signature>` separated by spaces (more than one while a secret is
 * being changed). A notice more than 5 minutes old or ahead is refused (a replayed one).
 * -> true or false
 */
export function verifyResendWebhook({ id, timestamp, signature, body, secret, now = Date.now(), toleranceS = 300 }) {
  if (!id || typeof signature !== 'string' || typeof secret !== 'string' || !secret) return false;
  if (!/^\d+$/.test(String(timestamp ?? ''))) return false;
  if (Math.abs(now / 1000 - Number(timestamp)) > toleranceS) return false;
  const key = Buffer.from(secret.startsWith('whsec_') ? secret.slice(6) : secret, 'base64');
  if (!key.length) return false;
  const expected = crypto.createHmac('sha256', key).update(`${id}.${timestamp}.${body}`).digest();
  return signature.split(' ').some((part) => {
    const [version, sent] = part.split(',');
    if (version !== 'v1' || !sent) return false;
    const given = Buffer.from(sent, 'base64');
    return given.length === expected.length && crypto.timingSafeEqual(given, expected);
  });
}

// "Ann <ann@example.com>" or "ann@example.com" -> "ann@example.com"
const bareAddress = (value) => tidyEmail(value.match(/<([^>]+)>/)?.[1] ?? value);

/** The addresses an event's email went to, bare and lower-cased, each once. */
export function eventRecipients(event) {
  const to = event?.data?.to;
  const list = Array.isArray(to) ? to : typeof to === 'string' ? [to] : [];
  return [...new Set(list.filter((a) => typeof a === 'string').map(bareAddress).filter((a) => a.includes('@')))];
}

/**
 * What an event asks of the site: 'bounced' (an address that will never take our email, Resend's
 * bounce type "Permanent"), 'complained' (reported as spam) or null: anything else, a full mailbox
 * or a server down for now ("Transient") among them.
 */
export function bounceAction(event) {
  if (event?.type === RESEND_EVENTS.bounced) {
    return String(event?.data?.bounce?.type ?? '').toLowerCase() === 'permanent' ? 'bounced' : null;
  }
  return event?.type === RESEND_EVENTS.complained ? 'complained' : null;
}

/** Whether the account's own address is the one that bounced: a new address starts clean. */
export const addressBounced = (user) =>
  typeof user?.bouncedEmail === 'string' &&
  typeof user?.email === 'string' &&
  tidyEmail(user.bouncedEmail) === tidyEmail(user.email);
