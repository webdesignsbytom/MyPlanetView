import { describe, expect, it } from 'vitest';

import { tidyEmail } from '../src/utils/email.js';
import { addressBounced } from '../src/utils/emailBounces.js';
import { normalizeEmail } from '../src/utils/sanitize.js';

describe('tidyEmail', () => {
  it('trims an address and lower-cases it, never checking it', () => {
    expect(tidyEmail('  Ann@Example.COM ')).toBe('ann@example.com');
    expect(tidyEmail('\tBOB@MAIL.CO.UK\n')).toBe('bob@mail.co.uk');
    expect(tidyEmail(' Not An Address ')).toBe('not an address');
  });

  it('gives an empty string for nothing', () => {
    expect(tidyEmail(null)).toBe('');
    expect(tidyEmail(undefined)).toBe('');
    expect(tidyEmail('   ')).toBe('');
  });

  it('is what normalizeEmail and the bounce check compare by', () => {
    expect(normalizeEmail('  Ann@Example.COM ')).toBe('ann@example.com');
    expect(normalizeEmail(' Not An Address ')).toBeNull();
    expect(addressBounced({ email: 'ann@example.com', bouncedEmail: ' ANN@example.com ' })).toBe(true);
    expect(addressBounced({ email: 'ann@example.com', bouncedEmail: 'old@example.com' })).toBe(false);
  });
});
