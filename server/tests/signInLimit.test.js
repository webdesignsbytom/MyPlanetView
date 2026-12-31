// The per-account sign-in limit (31 Dec 2026, the user's yes to the audit's SEC-1): its key, its
// numbers, and that it counts on the shared table only with limits on. The counting itself, on
// the real database, is in tests/integration/rateLimits.test.js.
import { afterEach, describe, expect, it, vi } from 'vitest';

vi.mock('../src/middleware/dbRateLimit.js', () => ({ rateLimitShared: vi.fn(), clearSharedLimit: vi.fn() }));

const { clearSharedLimit, rateLimitShared } = await import('../src/middleware/dbRateLimit.js');
const { clearSignIns, countSignIn, signInLimitKey } = await import('../src/services/system/signInLimit.js');
const { SIGN_IN_ACCOUNT_LIMIT } = await import('../src/utils/constants/rateLimitConstants.js');

afterEach(() => {
  delete process.env.RATE_LIMITS_IN_TESTS;
  vi.clearAllMocks();
});

describe('the per-account sign-in limit', () => {
  it('is 10 tries in 15 minutes, the user’s numbers', () => {
    expect(SIGN_IN_ACCOUNT_LIMIT).toEqual({ name: 'sign-in-account', windowMs: 15 * 60 * 1000, max: 10 });
  });

  it('keys an address by its reference, any case or spacing, never the address itself', () => {
    const key = signInLimitKey('sam.carter@example.com');
    expect(key).toMatch(/^sign-in-account:email#[0-9a-f]{12}$/);
    expect(signInLimitKey('  Sam.Carter@Example.COM ')).toBe(key);
    expect(key).not.toMatch(/sam|carter|example/i);
    expect(signInLimitKey('jo@example.com')).not.toBe(key);
    for (const nothing of ['', '   ', null, undefined, 42, {}]) expect(signInLimitKey(nothing)).toBeNull();
  });

  it('counts nothing with limits off, as under test', async () => {
    expect(await countSignIn('sam@example.com')).toEqual({ ok: true, retryAfterMs: 0 });
    expect(rateLimitShared).not.toHaveBeenCalled();
  });

  it('counts each try on the shared table with limits on, and passes its answer on', async () => {
    process.env.RATE_LIMITS_IN_TESTS = 'true';
    rateLimitShared.mockResolvedValue({ ok: false, remaining: 0, resetAt: 1, retryAfterMs: 4_000 });
    expect(await countSignIn(' Sam@Example.com')).toEqual({ ok: false, retryAfterMs: 4_000 });
    expect(rateLimitShared).toHaveBeenCalledWith({ key: signInLimitKey('sam@example.com'), windowMs: 15 * 60 * 1000, max: 10 });

    rateLimitShared.mockResolvedValue({ ok: true, remaining: 9, resetAt: 1, retryAfterMs: 0 });
    expect(await countSignIn('sam@example.com')).toEqual({ ok: true, retryAfterMs: 0 });
  });

  it('leaves a sign-in with no address to better-auth (its 400)', async () => {
    process.env.RATE_LIMITS_IN_TESTS = 'true';
    expect(await countSignIn(undefined)).toEqual({ ok: true, retryAfterMs: 0 });
    expect(rateLimitShared).not.toHaveBeenCalled();
  });

  it('clears an address’s count after a sign-in that opened a session', async () => {
    await clearSignIns('Sam@Example.com');
    expect(clearSharedLimit).toHaveBeenCalledWith(signInLimitKey('sam@example.com'));
    clearSharedLimit.mockClear();
    await clearSignIns(undefined);
    expect(clearSharedLimit).not.toHaveBeenCalled();
  });
});
