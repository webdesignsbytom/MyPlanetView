import { describe, expect, it } from 'vitest';

import * as server from '../../../../../server/src/utils/email.js';
import { tidyEmail } from '@/utils/functions/email';
import { isValidEmail } from '@/utils/regex/regex';

const SAMPLES = ['  Ann@Example.COM ', 'ann@example.com', '\tBOB@MAIL.CO.UK\n', '', '   ', null, undefined, 42];

describe('tidyEmail', () => {
  it('trims an address and lower-cases it', () => {
    expect(tidyEmail('  Ann@Example.COM ')).toBe('ann@example.com');
    expect(tidyEmail('\tBOB@MAIL.CO.UK\n')).toBe('bob@mail.co.uk');
    expect(tidyEmail('ann@example.com')).toBe('ann@example.com');
  });

  it('gives an empty string for nothing, and never checks the address', () => {
    expect(tidyEmail(null)).toBe('');
    expect(tidyEmail(undefined)).toBe('');
    expect(tidyEmail('   ')).toBe('');
    expect(tidyEmail(' Not An Address ')).toBe('not an address');
  });

  it('is how isValidEmail reads what was typed', () => {
    expect(isValidEmail('  Ann@Example.COM ')).toBe(true);
    expect(isValidEmail('   ')).toBe(false);
  });

  it('matches the server’s copy', () => {
    for (const value of SAMPLES) expect(server.tidyEmail(value)).toBe(tidyEmail(value));
  });
});
