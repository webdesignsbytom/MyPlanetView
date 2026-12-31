// The sign-up form's terms box (utils/termsAgreement.js): exactly true ticks it, and the terms'
// version is kept only when it's one.
import { describe, expect, it } from 'vitest';
import { TERMS_VERSION_MAX_LENGTH, agreedToTermsIn, termsVersionIn } from '../src/utils/termsAgreement.js';

describe('agreedToTermsIn', () => {
  it('is true only for agreedToTerms exactly true', () => {
    expect(agreedToTermsIn({ agreedToTerms: true })).toBe(true);
    for (const value of [false, 'true', 1, 'yes', null, undefined, {}]) {
      expect(agreedToTermsIn({ agreedToTerms: value }), String(value)).toBe(false);
    }
  });

  it('is false without a body', () => {
    expect(agreedToTermsIn(undefined)).toBe(false);
    expect(agreedToTermsIn(null)).toBe(false);
    expect(agreedToTermsIn('agreedToTerms')).toBe(false);
  });
});

describe('termsVersionIn', () => {
  it('keeps a version, trimmed', () => {
    expect(termsVersionIn({ termsVersion: '1.30.0' })).toBe('1.30.0');
    expect(termsVersionIn({ termsVersion: ' 2.0.11 ' })).toBe('2.0.11');
  });

  it('is null for anything that is not a version', () => {
    for (const value of ['', 'v1.30.0', '1.30', '1.30.0.1', 'latest', '1.30.0<script>', 130, null, undefined, ['1.30.0']]) {
      expect(termsVersionIn({ termsVersion: value }), String(value)).toBeNull();
    }
    expect(termsVersionIn(undefined)).toBeNull();
  });

  it('never keeps more than the column holds', () => {
    expect(termsVersionIn({ termsVersion: '1234.1234.1234' })?.length).toBeLessThanOrEqual(TERMS_VERSION_MAX_LENGTH);
    expect(termsVersionIn({ termsVersion: '12345.1.1' })).toBeNull();
  });
});
