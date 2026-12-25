// Mock mode's copy of the server's rule (server/src/utils/emailBounces.js addressBounced;
// docs/API.md "Bounces"): an account's address is bouncing only while the address Resend
// reported is still its own, so a new address starts clean.
export const addressBounced = (user) =>
  typeof user?.bouncedEmail === 'string' &&
  typeof user?.email === 'string' &&
  user.bouncedEmail.trim().toLowerCase() === user.email.trim().toLowerCase();
