// Mock mode's copy of the server's rule (server/src/utils/emailBounces.js addressBounced;
// docs/API.md "Bounces"): an account's address is bouncing only while the address Resend
// reported is still its own, so a new address starts clean.
import { tidyEmail } from '../../utils/functions/email.js';

export const addressBounced = (user) =>
  typeof user?.bouncedEmail === 'string' &&
  typeof user?.email === 'string' &&
  tidyEmail(user.bouncedEmail) === tidyEmail(user.email);
