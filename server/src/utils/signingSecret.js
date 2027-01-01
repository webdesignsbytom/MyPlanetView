// The key the site's own signatures use (the photo and unsubscribe links in emails, the link
// preview pictures, the video upload tickets, the email references in logs): BETTER_AUTH_SECRET,
// passed in or read here. Each used to fall back to a fixed word without it, which anyone could
// sign with; since 31 Dec 2026 (the audit's SEC-5) the live site signs nothing without it.
// better-auth already refuses to start in production without the secret, so this is a second
// lock. Outside production (tests, a local run without the setting) the caller's fixed word
// stands in, as before, so nothing signed there changes.

/** `secret` when it's set; else `fallback`, or in production an error. */
export function signingSecret(fallback, secret = process.env.BETTER_AUTH_SECRET) {
  if (secret) return secret;
  if (process.env.NODE_ENV === 'production') throw new Error('BETTER_AUTH_SECRET is not set, so nothing can be signed');
  return fallback;
}
