import { describe, expect, it } from 'vitest';
import { addressBounced } from '@/dev/mock/emailBounces';

// The server's rule (server/src/utils/emailBounces.js; docs/API.md "Bounces"), copied for mock mode
describe('addressBounced', () => {
  it('is true while the bounced address is still the account’s, whatever its case', () => {
    expect(addressBounced({ email: 'ann@example.com', bouncedEmail: 'ann@example.com' })).toBe(true);
    expect(addressBounced({ email: 'Ann@Example.com', bouncedEmail: 'ann@example.com ' })).toBe(true);
  });

  it('is false once the address has changed, or when nothing bounced', () => {
    expect(addressBounced({ email: 'ann@new.example.com', bouncedEmail: 'ann@example.com' })).toBe(false);
    expect(addressBounced({ email: 'ann@example.com' })).toBe(false);
    expect(addressBounced(null)).toBe(false);
  });
});
