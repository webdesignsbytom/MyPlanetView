// Special offers emails (utils/offerEmails.js): a sign-up's box counts as yes only when it says true.
import { describe, expect, it } from 'vitest';
import { OFFER_EMAILS_VIA, offerEmailsIn } from '../src/utils/offerEmails.js';

describe('offerEmailsIn', () => {
  it('is yes only for a box sent as true', () => {
    expect(offerEmailsIn({ offerEmails: true })).toBe(true);
  });

  it('is no for anything else', () => {
    for (const body of [{}, { offerEmails: false }, { offerEmails: 'true' }, { offerEmails: 1 }, { offerEmails: 'on' }, null, undefined, 'offerEmails']) {
      expect(offerEmailsIn(body)).toBe(false);
    }
  });
});

describe('OFFER_EMAILS_VIA', () => {
  it('names the ways the database’s check allows', () => {
    expect(Object.values(OFFER_EMAILS_VIA).sort()).toEqual(['account', 'sign-up', 'unsubscribe']);
  });
});
