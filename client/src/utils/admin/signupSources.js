// The admin's sign-ups by source (docs/API.md "Where sign-ups come from"; 10 Dec 2026, job 3):
// the funnel's steps (the server's utils/signupSources.js FUNNEL_STEPS, compared by a test) and
// the words for each step and source. Every account counts, cookies or not: the server keeps
// how each account found us.

/** The funnel's steps, in order (the server's). */
export const FUNNEL_STEPS = Object.freeze(['signedUp', 'verified', 'markedCountry', 'addedPhoto', 'shared', 'trial', 'paying']);

/** Each step's heading, short enough for a table's column. */
export const STEP_WORDS = Object.freeze({
  signedUp: 'Signed up',
  verified: 'Verified',
  markedCountry: 'Marked a country',
  addedPhoto: 'Added a photo',
  shared: 'Shared',
  trial: 'Tried a plan',
  paying: 'Paying',
});

// The named sources' words; a campaign tag (`creator`, `embed`, a post's own) shows as written
const SOURCE_WORDS = Object.freeze({
  'shared-map': 'A shared map',
  'shared-trip': 'A shared trip',
  show: 'A shared slideshow',
  postcard: 'A postcard',
  guess: 'A guessing game',
  embed: 'A map on a website',
  challenge: 'A challenge’s link',
  vs: 'A Vs mode link',
  invite: 'An emailed invite',
  gift: 'A gift',
  referral: 'A member’s invite link',
  google: 'Google',
  instagram: 'Instagram',
  tiktok: 'TikTok',
  pinterest: 'Pinterest',
  reddit: 'Reddit',
  facebook: 'Facebook',
  youtube: 'YouTube',
  'other-site': 'Another website',
  direct: 'Direct (typed or a bookmark)',
  creator: 'A creator’s link (tag “creator”)',
});

/** A source in words: "A shared map", "Google", a campaign tag "Tag “spring”", none "Not noted". */
export function sourceWords(source) {
  if (!source) return 'Not noted (before 10 Dec 2026)';
  return SOURCE_WORDS[source] ?? `Tag “${source}”`;
}

/** The share of `part` in `whole` as a whole percentage ("42%"), or "–" with none. */
export function shareOf(part, whole) {
  if (!whole) return '–';
  return `${Math.round((100 * part) / whole)}%`;
}
