import { describe, it, expect } from 'vitest';
import {
  CREATOR_TRIAL_DAYS,
  FOR_LIFE_ENDS_AT,
  FRIEND_TRIAL_DAYS,
  codeTrialDays,
  isForLife,
  normalisePromoCode,
  parsePromoCodeInput,
  promoCodeUsable,
  promoTrialDays,
} from '../src/utils/promoCodes.js';

describe('promo codes', () => {
  it('are stored upper case, without spaces or dashes', () => {
    expect(normalisePromoCode(' sam-travels ')).toBe('SAMTRAVELS');
    expect(normalisePromoCode('Sam Travels 2027')).toBe('SAMTRAVELS2027');
    for (const bad of ['', 'ab', 'x'.repeat(25), 'SAM_TRAVELS', 'Café', null, 42]) expect(normalisePromoCode(bad)).toBeNull();
  });

  it('can be used while active, before they end, and under their limit', () => {
    const now = new Date('2027-01-01T00:00:00Z');
    const promo = { active: true, endsAt: null, maxUses: 2 };
    expect(promoCodeUsable(promo, { uses: 1, now })).toBe(true);
    expect(promoCodeUsable(promo, { uses: 2, now })).toBe(false);
    expect(promoCodeUsable({ ...promo, active: false }, { uses: 0, now })).toBe(false);
    expect(promoCodeUsable({ ...promo, endsAt: new Date('2026-12-31') }, { uses: 0, now })).toBe(false);
    expect(promoCodeUsable(null, { uses: 0, now })).toBe(false);
  });

  it('give a creator’s followers two free months on the first paid Checkout, once', () => {
    const fresh = { promoCode: { code: 'SAMTRAVELS', ownerId: null }, promoTrialUsedAt: null };
    expect(CREATOR_TRIAL_DAYS).toBe(60);
    expect(promoTrialDays(fresh, 'REGULAR')).toBe(60);
    expect(promoTrialDays(fresh, 'PREMIUM')).toBe(60);
    // Extra maps alone, a used month, or no code: nothing
    expect(promoTrialDays(fresh, 'FREE')).toBe(0);
    expect(promoTrialDays({ ...fresh, promoTrialUsedAt: new Date() }, 'REGULAR')).toBe(0);
    expect(promoTrialDays({ promoCode: null, promoTrialUsedAt: null }, 'REGULAR')).toBe(0);
    expect(promoTrialDays(null, 'REGULAR')).toBe(0);
    // A code that gives a plan for life gives no free month on top
    expect(promoTrialDays({ promoCode: { code: 'FRIENDS', freePlan: 'PREMIUM' }, promoTrialUsedAt: null }, 'PREMIUM')).toBe(0);
  });

  // 9 Dec 2026, the user's decision: a creator's code 60 days, a member's invite code still 30
  it('give a member’s invite code’s friend the first month free', () => {
    expect(FRIEND_TRIAL_DAYS).toBe(30);
    const friend = { promoCode: { code: 'SAMX7KQ2', ownerId: 'member-1' }, promoTrialUsedAt: null };
    expect(promoTrialDays(friend, 'REGULAR')).toBe(30);
    expect(promoTrialDays({ ...friend, promoTrialUsedAt: new Date() }, 'REGULAR')).toBe(0);
  });

  it('say what each code gives on its own', () => {
    expect(codeTrialDays({ code: 'SAMTRAVELS', ownerId: null, freePlan: null })).toBe(60);
    expect(codeTrialDays({ code: 'SAMTRAVELS' })).toBe(60);
    expect(codeTrialDays({ code: 'SAMX7KQ2', ownerId: 'member-1' })).toBe(30);
    expect(codeTrialDays({ code: 'FRIENDS', freePlan: 'PREMIUM' })).toBe(0);
    expect(codeTrialDays(null)).toBe(0);
  });

  it('can give a paid plan for life, chosen when the code is made and never changed', () => {
    expect(parsePromoCodeInput({ code: 'friends', label: 'Friends', freePlan: 'PREMIUM' })).toEqual({
      ok: true,
      data: { code: 'FRIENDS', label: 'Friends', freePlan: 'PREMIUM' },
    });
    expect(parsePromoCodeInput({ code: 'FAMILY', label: 'Family', freePlan: 'REGULAR' }).data.freePlan).toBe('REGULAR');
    // null: the usual free month
    expect(parsePromoCodeInput({ code: 'FAMILY', label: 'Family', freePlan: null }).data).not.toHaveProperty('freePlan');
    for (const bad of ['FREE', 'GOLD', 1]) expect(parsePromoCodeInput({ code: 'FAMILY', label: 'Family', freePlan: bad }).ok).toBe(false);
    expect(parsePromoCodeInput({ freePlan: 'PREMIUM' }, { existing: { code: 'FAMILY' } }).ok).toBe(false);
    // "For life" is a membership ending in 9999
    expect(isForLife(FOR_LIFE_ENDS_AT)).toBe(true);
    expect(isForLife('9999-12-31T00:00:00.000Z')).toBe(true);
    expect(isForLife(new Date('2028-01-01'))).toBe(false);
    expect(isForLife(null)).toBe(false);
  });

  it('check what an admin sets', () => {
    expect(parsePromoCodeInput({ code: 'samtravels', label: 'Sam (YouTube)', maxUses: 500 })).toEqual({
      ok: true,
      data: { code: 'SAMTRAVELS', label: 'Sam (YouTube)', maxUses: 500 },
    });
    expect(parsePromoCodeInput({ code: 'x', label: 'Sam' })).toEqual({ ok: false, message: 'promoCodeFormat' });
    expect(parsePromoCodeInput({ code: 'SAMTRAVELS' }).ok).toBe(false);
    expect(parsePromoCodeInput({ code: 'SAMTRAVELS', label: 'Sam', maxUses: 0 }).ok).toBe(false);
    // The offer is the same for every code: a code's own plan and days are ignored
    expect(parsePromoCodeInput({ code: 'SAMTRAVELS', label: 'Sam', offerPlan: 'PREMIUM', offerDays: 300 })).toEqual({
      ok: true,
      data: { code: 'SAMTRAVELS', label: 'Sam' },
    });
    // A change never renames the code
    expect(parsePromoCodeInput({ code: 'OTHER' }, { existing: { code: 'SAMTRAVELS' } }).ok).toBe(false);
    expect(parsePromoCodeInput({ active: false, maxUses: null }, { existing: { code: 'SAMTRAVELS' } })).toEqual({
      ok: true,
      data: { active: false, maxUses: null },
    });
  });

  it('take the creator’s own account by its address, or clear it, never on a code for life', () => {
    expect(parsePromoCodeInput({ code: 'samtravels', label: 'Sam', creatorEmail: ' Sam@Example.COM ' }).data.creatorEmail).toBe('sam@example.com');
    expect(parsePromoCodeInput({ creatorEmail: 'sam@example.com' }, { existing: { code: 'SAMTRAVELS', freePlan: null } })).toEqual({
      ok: true,
      data: { creatorEmail: 'sam@example.com' },
    });
    // Cleared with null or an empty field
    for (const empty of [null, '']) {
      expect(parsePromoCodeInput({ creatorEmail: empty }, { existing: { code: 'SAMTRAVELS', freePlan: null } }).data).toEqual({ creatorEmail: null });
    }
    // Not an address
    expect(parsePromoCodeInput({ creatorEmail: 'sam' }, { existing: { code: 'SAMTRAVELS' } })).toEqual({ ok: false, message: 'promoCodeCreatorEmail' });
    expect(parsePromoCodeInput({ creatorEmail: 42 }, { existing: { code: 'SAMTRAVELS' } }).ok).toBe(false);
    // A code for life earns no bounties, so it has no creator
    expect(parsePromoCodeInput({ code: 'FAMILY', label: 'Family', freePlan: 'PREMIUM', creatorEmail: 'a@b.co' }).ok).toBe(false);
    expect(parsePromoCodeInput({ creatorEmail: 'a@b.co' }, { existing: { code: 'FAMILY', freePlan: 'PREMIUM' } }).ok).toBe(false);
  });
});
