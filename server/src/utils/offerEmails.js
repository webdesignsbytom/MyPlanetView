// Special offers emails (17 Dec 2026, the user's wish; docs/API.md "Emails"): now and then a
// deal on a paid plan. Off unless the person says yes, and each answer is kept with when and
// where it was given, as a record of their consent (Profile.offerEmailsAt, offerEmailsVia;
// CHECK `profile_offer_emails_answer` lists the same ways). The offers and their emails are
// docs/API.md "Special offers" (services/billing/dealOffers.js).

/** Where an answer was given: the sign-up form's box, the account page's switch, an email's
 * unsubscribe link, or a spam report from their mail program (Resend's webhook, docs/API.md
 * "Bounces"; 26 Dec 2026). */
export const OFFER_EMAILS_VIA = Object.freeze({
  signUp: 'sign-up',
  account: 'account',
  unsubscribe: 'unsubscribe',
  spamReport: 'spam-report',
});

/** A sign-up's box (better-auth ignores fields it doesn't know): a yes only when it says
 * exactly true, so anything else, missing or not, is left as no. */
export const offerEmailsIn = (body) => Boolean(body && typeof body === 'object' && body.offerEmails === true);
