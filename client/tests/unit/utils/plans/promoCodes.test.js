import { describe, expect, it } from 'vitest';
import {
  FREE_PLAN_IDS,
  PROMO_CODE_INVALID,
  PROMO_CODE_PATTERN,
  PROMO_LABEL_MAX,
  PROMO_MAX_USES_MAX,
  PROMO_OFFER_CHOICES,
  PROMO_OFFER_WORDS,
  CREATOR_PLATFORMS,
  CREATOR_TRIAL_DAYS,
  FRIEND_TRIAL_DAYS,
  codeTrialDays,
  creatorLink,
  creatorLinks,
  firstFreeWords,
  freeTimeWords,
  forgetPromoCode,
  inviteLinkFor,
  FOR_LIFE_ENDS_AT,
  isForLife,
  normalisePromoCode,
  promoCodeInSearch,
  promoOfferText,
  promoOfferWords,
  promoSignUpLink,
  promoTrialText,
  rememberPromoCode,
  rememberedPromoCode,
} from '@/utils/plans/promoCodes';
import { emptyPromoForm, promoBodyFrom, promoFormFrom, promoState } from '@/utils/plans/promoCodeForm';
import { redactUrl } from '@/utils/analytics/privacy';
import * as server from '../../../../../server/src/utils/promoCodes.js';

describe('the format', () => {
  it('is the server’s', () => {
    expect(PROMO_CODE_PATTERN.source).toBe(server.PROMO_CODE_PATTERN.source);
    expect(PROMO_LABEL_MAX).toBe(server.PROMO_LABEL_MAX);
    expect(PROMO_MAX_USES_MAX).toBe(server.PROMO_MAX_USES_MAX);
    expect(CREATOR_TRIAL_DAYS).toBe(server.CREATOR_TRIAL_DAYS);
    expect(FRIEND_TRIAL_DAYS).toBe(server.FRIEND_TRIAL_DAYS);
    expect(FREE_PLAN_IDS).toEqual(server.FREE_PLAN_IDS);
  });

  it('normalises what someone typed as the server does', () => {
    const typed = ['sam-travels ', 'SamTravels', ' sam travels', 'AB', 'a'.repeat(25), 'TRAVEL-TALK-2026', 'café', '', null, 42, '--', 'X Y Z'];
    for (const value of typed) expect(normalisePromoCode(value)).toBe(server.normalisePromoCode(value));
    expect(normalisePromoCode('sam-travels ')).toBe('SAMTRAVELS');
    expect(normalisePromoCode('AB')).toBeNull();
  });

  // 9 Dec 2026, the user's decision: a creator's code 60 days, a member's invite code 30
  it('gives each code its free days as the server does', () => {
    const codes = [{ code: 'SAMTRAVELS' }, { code: 'SAMTRAVELS', ownerId: null }, { code: 'SAMX7KQ2', ownerId: 'member-1' }, { code: 'MINE', freePlan: 'PREMIUM' }, null];
    for (const promo of codes) expect(codeTrialDays(promo)).toBe(server.codeTrialDays(promo));
    expect(codeTrialDays({ code: 'SAMTRAVELS' })).toBe(60);
    expect(codeTrialDays({ code: 'SAMX7KQ2', ownerId: 'member-1' })).toBe(30);
  });

  it('knows a membership for life as the server does', () => {
    const ends = [server.FOR_LIFE_ENDS_AT.toISOString(), '9999-12-31', '9999-01-01T00:00:00.000Z', '9998-12-31T23:59:59.000Z', '2027-01-01', null];
    for (const endsAt of ends) expect(isForLife(endsAt)).toBe(server.isForLife(endsAt));
    expect(FOR_LIFE_ENDS_AT.toISOString()).toBe(server.FOR_LIFE_ENDS_AT.toISOString());
    // Only the server's own end date is for life, not any day in 9999
    expect(isForLife('9999-01-01T00:00:00.000Z')).toBe(false);
    expect(isForLife('2027-01-01')).toBe(false);
  });
});

describe('the offer’s words', () => {
  it('offers two free months or a paid plan for life when a code is made', () => {
    expect(PROMO_OFFER_CHOICES).toEqual([
      { value: '', label: 'The first two months free (the usual offer)' },
      { value: 'REGULAR', label: 'Business, free for life' },
      { value: 'PREMIUM', label: 'First Class, free for life' },
    ]);
    expect(PROMO_CODE_INVALID).toBe("That code isn't valid. Check it, or sign up without one.");
  });

  it('says what a code gives on the admin page', () => {
    expect(PROMO_OFFER_WORDS).toBe('First two months free on Business or First Class (60 days, with a card)');
    expect(promoOfferWords({ freePlan: 'PREMIUM' })).toBe('First Class, free for life, once their email is verified');
    expect(promoOfferWords({ freePlan: null })).toBe(PROMO_OFFER_WORDS);
    expect(promoOfferWords(null)).toBe(PROMO_OFFER_WORDS);
  });

  it('says what a code gives on the sign-up form', () => {
    expect(promoOfferText({ code: 'SAMTRAVELS', trialDays: 60 })).toBe(
      'SAMTRAVELS: your first two months of Business or First Class are free. Choose one on your account page once your email is verified. Stripe asks for a card, and nothing is charged for 60 days.',
    );
    // Without the check's days, a creator's code is 60 and a friend's 30
    expect(promoOfferText({ code: 'SAMTRAVELS' })).toBe(promoOfferText({ code: 'SAMTRAVELS', trialDays: 60 }));
    expect(promoOfferText({ code: 'FRIEND1', fromFriend: 'Alex', trialDays: 30 })).toBe(
      'Alex invited you: your first month of Business or First Class is free. Choose one on your account page once your email is verified. Stripe asks for a card, and nothing is charged for 30 days.',
    );
    expect(promoOfferText({ code: 'FRIEND1', fromFriend: 'Alex' })).toMatch(/^Alex invited you: your first month of .* is free\..* 30 days\.$/);
    expect(promoOfferText({ code: 'MINE', freePlan: 'REGULAR' })).toBe(
      'MINE: Business is yours, free for life. It starts once you’ve verified your email address.',
    );
  });

  it('words the account page’s free days', () => {
    expect(promoTrialText({ code: 'SAMTRAVELS', days: 60 })).toBe(
      'Your code SAMTRAVELS makes your first two months free on Business or First Class. Checkout asks for a card; nothing is charged for 60 days, and if you cancel before then you pay nothing.',
    );
    expect(promoTrialText({ code: 'SAMX7KQ2', days: 30 })).toBe(
      'Your code SAMX7KQ2 makes your first month free on Business or First Class. Checkout asks for a card; nothing is charged for 30 days, and if you cancel before then you pay nothing.',
    );
  });

  it('says a code’s free time in words', () => {
    expect([30, 60, 45].map(firstFreeWords)).toEqual(['first month', 'first two months', 'first 45 days']);
    expect([30, 60, 45].map(freeTimeWords)).toEqual(['a free month', 'two free months', '45 free days']);
  });

  it('makes the links people share', () => {
    expect(inviteLinkFor('ALEX 1', 'https://site.example')).toBe('https://site.example/sign-up?code=ALEX%201');
    expect(promoSignUpLink('SAMTRAVELS')).toBe('https://myplanetview.com/sign-up?code=SAMTRAVELS');
  });

  it('tags a creator’s link with the platform it’s for, on the sign-up page', () => {
    expect(creatorLink('SAMTRAVELS', 'tiktok')).toBe('https://myplanetview.com/sign-up?code=SAMTRAVELS&utm_source=creator&utm_medium=tiktok');
    expect(CREATOR_PLATFORMS.map((p) => p.id)).toEqual(['tiktok', 'instagram', 'youtube', 'other']);
    expect(creatorLinks('SAMTRAVELS')).toEqual([
      { id: 'tiktok', name: 'TikTok', place: 'TikTok', url: creatorLink('SAMTRAVELS', 'tiktok') },
      { id: 'instagram', name: 'Instagram', place: 'Instagram', url: creatorLink('SAMTRAVELS', 'instagram') },
      { id: 'youtube', name: 'YouTube', place: 'YouTube', url: creatorLink('SAMTRAVELS', 'youtube') },
      { id: 'other', name: 'Anywhere else', place: 'anywhere else', url: creatorLink('SAMTRAVELS', 'other') },
    ]);
    // The sign-up form still reads its code
    for (const { url } of creatorLinks('SAMTRAVELS')) expect(promoCodeInSearch(new URL(url).search)).toBe('SAMTRAVELS');
  });

  it('gives analytics the platform from a creator’s link, never the code', () => {
    const reported = redactUrl(creatorLink('SAMTRAVELS', 'youtube'), 'https://myplanetview.com');
    expect(reported).toBe('https://myplanetview.com/sign-up?utm_source=creator&utm_medium=youtube');
    expect(reported).not.toContain('SAMTRAVELS');
  });
});

describe('the code kept for the visit', () => {
  it('reads ?code= from an address', () => {
    expect(promoCodeInSearch('?code=%20SamTravels%20&x=1')).toBe('SamTravels');
    expect(promoCodeInSearch('?code=')).toBeNull();
    expect(promoCodeInSearch('?code=%20%20')).toBeNull();
    expect(promoCodeInSearch('')).toBeNull();
    expect(promoCodeInSearch(undefined)).toBeNull();
    expect(promoCodeInSearch(`?code=${'A'.repeat(100)}`)).toHaveLength(64);
  });

  it('keeps it in this tab’s session storage until forgotten', () => {
    expect(rememberedPromoCode()).toBeNull();
    rememberPromoCode('SAMTRAVELS');
    expect(sessionStorage.getItem('mpv:promoCode')).toBe('SAMTRAVELS');
    expect(rememberedPromoCode()).toBe('SAMTRAVELS');
    forgetPromoCode();
    expect(rememberedPromoCode()).toBeNull();
  });
});

describe('the admin’s promo code form', () => {
  it('starts empty and fills from a stored code', () => {
    expect(emptyPromoForm()).toEqual({ code: '', freePlan: '', label: '', maxUses: '', lastDay: '', creatorEmail: '' });
    expect(promoFormFrom({ code: 'SAM', label: null, maxUses: 500, endsAt: '2027-01-31T23:59:59.999Z' })).toEqual({
      code: 'SAM',
      label: '',
      maxUses: '500',
      lastDay: '2027-01-31',
      creatorEmail: '',
    });
    expect(promoFormFrom({ code: 'SAM', creator: { name: 'Sam', email: 'sam@example.test' } }).creatorEmail).toBe('sam@example.test');
    expect(promoFormFrom({ code: 'SAM', label: 'Sam', maxUses: null, endsAt: null })).toMatchObject({ maxUses: '', lastDay: '' });
  });

  it('makes a new code’s body, as the server takes it', () => {
    const result = promoBodyFrom({ code: ' sam-travels ', freePlan: 'PREMIUM', label: ' Sam <b>2026</b> ', maxUses: ' 500 ', lastDay: '2027-01-31' });
    expect(result).toEqual({
      ok: true,
      body: { code: 'SAMTRAVELS', freePlan: 'PREMIUM', label: 'Sam 2026', maxUses: 500, endsAt: '2027-01-31T23:59:59.999Z' },
    });
    expect(server.parsePromoCodeInput(result.body)).toMatchObject({ ok: true, data: { code: 'SAMTRAVELS', label: 'Sam 2026', maxUses: 500 } });
  });

  it('leaves out a free plan that isn’t one, and sends no limit or end as null', () => {
    expect(promoBodyFrom({ ...emptyPromoForm(), code: 'ABC', freePlan: 'FREE', label: 'x' })).toEqual({
      ok: true,
      body: { code: 'ABC', label: 'x', maxUses: null, endsAt: null },
    });
  });

  it('says what’s wrong with each field', () => {
    expect(promoBodyFrom({ code: 'a', freePlan: '', label: '  ', maxUses: '0', lastDay: 'soon' })).toEqual({
      ok: false,
      errors: {
        code: 'A code is 3 to 24 letters and numbers.',
        label: 'Give it a label: who it’s for, and when.',
        maxUses: 'A whole number of sign-ups, or leave it empty for no limit.',
        lastDay: 'Pick a day, or leave it empty for no end date.',
      },
    });
    expect(promoBodyFrom({ ...emptyPromoForm(), code: 'ABC', label: 'x', maxUses: '1.5' }).errors).toEqual({
      maxUses: 'A whole number of sign-ups, or leave it empty for no limit.',
    });
    expect(promoBodyFrom({ ...emptyPromoForm(), code: 'ABC', label: 'x', maxUses: String(PROMO_MAX_USES_MAX + 1) }).ok).toBe(false);
  });

  it('never sends the code or its offer on a change, and the day only when it changed', () => {
    const existing = { code: 'SAM', endsAt: '2027-01-31T23:59:59.999Z' };
    expect(promoBodyFrom({ code: 'OTHER', freePlan: 'PREMIUM', label: 'Sam', maxUses: '', lastDay: '2027-01-31' }, { existing })).toEqual({
      ok: true,
      body: { label: 'Sam', maxUses: null },
    });
    expect(promoBodyFrom({ code: '', freePlan: '', label: 'Sam', maxUses: '', lastDay: '' }, { existing }).body.endsAt).toBeNull();
  });

  it('sends the creator’s address on a creator’s code as the server takes it, and on a change only when it changed', () => {
    const made = promoBodyFrom({ ...emptyPromoForm(), code: 'SAM', label: 'Sam', creatorEmail: ' Sam@Example.test ' });
    expect(made.body.creatorEmail).toBe('sam@example.test');
    expect(server.parsePromoCodeInput(made.body)).toMatchObject({ ok: true, data: { creatorEmail: 'sam@example.test' } });
    expect('creatorEmail' in promoBodyFrom({ ...emptyPromoForm(), code: 'SAM', label: 'Sam' }).body).toBe(false);
    // Never on a code for life
    expect('creatorEmail' in promoBodyFrom({ ...emptyPromoForm(), code: 'MINE', freePlan: 'PREMIUM', label: 'Mine', creatorEmail: 'x@example.test' }).body).toBe(false);
    expect(promoBodyFrom({ ...emptyPromoForm(), code: 'SAM', label: 'Sam', creatorEmail: 'not an address' }).errors).toEqual({
      creatorEmail: 'Enter the creator’s email address, or leave it empty.',
    });

    const existing = { code: 'SAM', endsAt: null, creator: { name: 'Sam', email: 'sam@example.test' } };
    const form = { ...promoFormFrom(existing), label: 'Sam' };
    expect('creatorEmail' in promoBodyFrom({ ...form, creatorEmail: 'SAM@example.test' }, { existing }).body).toBe(false);
    expect(promoBodyFrom({ ...form, creatorEmail: '' }, { existing }).body.creatorEmail).toBeNull();
    expect(promoBodyFrom({ ...form, creatorEmail: 'jo@example.test' }, { existing }).body.creatorEmail).toBe('jo@example.test');
    expect('creatorEmail' in promoBodyFrom({ ...form, creatorEmail: 'jo@example.test' }, { existing: { ...existing, freePlan: 'REGULAR' } }).body).toBe(false);
  });

  it('says where a code stands', () => {
    const now = Date.parse('2027-01-01T00:00:00Z');
    expect(promoState({ active: false }, now)).toEqual({ key: 'off', label: 'Off' });
    expect(promoState({ active: true, endsAt: '2027-01-01T00:00:00Z' }, now)).toEqual({ key: 'ended', label: 'Ended' });
    expect(promoState({ active: true, maxUses: 2, signUps: 2 }, now)).toEqual({ key: 'used', label: 'Used up' });
    expect(promoState({ active: true, maxUses: 2 }, now)).toEqual({ key: 'on', label: 'On' });
    expect(promoState({ active: true, maxUses: null, signUps: 900 }, now)).toEqual({ key: 'on', label: 'On' });
  });
});
