// The sign-up form's box (1 Jan 2027, the user's wish): "I'm 13 or over (with a parent's or
// guardian's permission if I'm under 18), and I agree to the terms and conditions". The form
// sends `agreedToTerms: true` and `termsVersion`, the version of the terms its page showed (the
// client's LEGAL_VERSION.version, e.g. "1.30.0"). A sign-up without the tick is refused
// (auth.js beforeHook); with it, the account's Profile keeps when (`termsAgreedAt`) and which
// version (`termsVersion`, null if none came or it wasn't one). Pure.

/** The longest version kept (Profile.termsVersion is VARCHAR(20)). */
export const TERMS_VERSION_MAX_LENGTH = 20;

const VERSION_PATTERN = /^\d{1,4}\.\d{1,4}\.\d{1,4}$/;

/** Whether a sign-up's body says the box was ticked: `agreedToTerms` exactly true. */
export const agreedToTermsIn = (body) => Boolean(body) && typeof body === 'object' && body.agreedToTerms === true;

/** The terms' version a sign-up's body names, as "1.30.0", or null when it names none (or a malformed one). */
export function termsVersionIn(body) {
  const version = body && typeof body === 'object' ? body.termsVersion : null;
  if (typeof version !== 'string') return null;
  const trimmed = version.trim();
  return trimmed.length <= TERMS_VERSION_MAX_LENGTH && VERSION_PATTERN.test(trimmed) ? trimmed : null;
}
