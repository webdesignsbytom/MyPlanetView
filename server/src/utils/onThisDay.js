// "On this day" emails (docs/API.md "Emails"; 21 Nov 2026, the user's wish, from the business
// review: "Three years ago today you were in Kyoto", with the photo, a reason to come back that
// needs nothing new). Pure, so tested on its own (tests/onThisDay.test.js).
import crypto from 'node:crypto';

const DAY_MS = 24 * 60 * 60 * 1000;
// At most one a week: a few hours' slack, so a cron that runs a little early still sends
export const ON_THIS_DAY_GAP_MS = 7 * DAY_MS - 3 * 60 * 60 * 1000;
// One run's emails, and how long it may take (Vercel stops the function at 60 s)
export const ON_THIS_DAY_MAX_EMAILS = 300;
export const ON_THIS_DAY_BUDGET_MS = 45_000;

// Both memory emails together ("Welcome home", then "On this day") in one daily run: at most
// the env setting MEMORY_EMAILS_PER_DAY, or this when it's unset. They go through the same
// Resend account as sign-up, password and share emails, so they must leave room under the
// plan's daily limit (Resend's free plan: about 100 a day) for those (the audit, 26 Nov 2026).
export const MEMORY_EMAILS_PER_DAY_DEFAULT = 60;

/** The day's memory emails from the env setting: a whole number from 0, else the default. */
export function memoryEmailsPerDay(value) {
  if (value === undefined || value === null || String(value).trim() === '') return MEMORY_EMAILS_PER_DAY_DEFAULT;
  const n = Number(value);
  return Number.isInteger(n) && n >= 0 ? n : MEMORY_EMAILS_PER_DAY_DEFAULT;
}

/** Is this Resend's answer that the account's sending quota is used up (daily_quota_exceeded, monthly_quota_exceeded)? */
export const isQuotaError = (name) => typeof name === 'string' && name.includes('quota');

const isLeap = (year) => (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;

/**
 * The calendar day a run looks for, in UTC: `{ month, days, before }`: today's month (1–12)
 * and day, plus the 29th on 28 February in a year without one (so a leap-day photo still has
 * its day), and `before`, the start of this year (only earlier years count).
 */
export function anniversaryOf(now = new Date()) {
  const month = now.getUTCMonth() + 1;
  const day = now.getUTCDate();
  const days = month === 2 && day === 28 && !isLeap(now.getUTCFullYear()) ? [28, 29] : [day];
  return { month, days, before: new Date(Date.UTC(now.getUTCFullYear(), 0, 1)) };
}

/**
 * The day a map's anniversary list looks for, from the viewer's own today ("YYYY-MM-DD"):
 * anniversaryOf for that day, or null for anything else.
 */
export function anniversaryDay(text) {
  if (typeof text !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(text)) return null;
  const date = new Date(`${text}T12:00:00Z`);
  if (Number.isNaN(date.getTime()) || date.toISOString().slice(0, 10) !== text) return null;
  return anniversaryOf(date);
}

/** Whether the account may have another (none yet, or the last a week ago). */
export const canSendAgain = (lastSentAt, now = new Date()) => !lastSentAt || now - new Date(lastSentAt) >= ON_THIS_DAY_GAP_MS;

/** A small, stable hash of a text (the day's pick, so a re-run picks the same photo). */
const hash = (text) => crypto.createHash('sha256').update(text).digest().readUInt32BE(0);

/**
 * The day's memory for one account, from its photos taken on this day in earlier years:
 * one at a landmark if there is one, else one in a country, else any; among those, the same
 * pick for the same day. -> a candidate, or null
 */
export function pickMemory(candidates, seed) {
  if (!candidates?.length) return null;
  const pool =
    [candidates.filter((c) => c.landmarkName), candidates.filter((c) => c.countryName), candidates].find((list) => list.length) ?? candidates;
  return [...pool].sort((a, b) => hash(`${seed}:${a.photoId}`) - hash(`${seed}:${b.photoId}`))[0];
}

// A moment's anniversary (21 Nov 2026, the user's wish: "anniversaries as moments") comes
// before any photo: life's days first (a wedding, a birth, a first trip), then any moment
// dated to the day
export const LIFE_MOMENT_KINDS = Object.freeze([
  'WEDDING',
  'ANNIVERSARY',
  'ENGAGEMENT',
  'MET_SOMEONE',
  'BORN',
  'FIRST_TRIP',
  'MOVED_HERE',
  'GRADUATED',
  'NEW_JOB',
]);

/** The day's moment for one account, from its moments dated to this day in earlier years. -> one, or null */
export function pickAnniversary(candidates, seed) {
  if (!candidates?.length) return null;
  const life = candidates.filter((c) => LIFE_MOMENT_KINDS.includes(c.kind));
  const pool = life.length ? life : candidates;
  return [...pool].sort((a, b) => hash(`${seed}:${a.momentId}`) - hash(`${seed}:${b.momentId}`))[0];
}

// Country names read "in the …" (the United Kingdom, the Netherlands)
const THE = /^(United |Republic of |Democratic Republic of |Czech Republic$|Dominican Republic$|Central African Republic$|Netherlands$|Philippines$|Bahamas$|Gambia$|Maldives$|Seychelles$|Comoros$|Vatican)|( Islands)$/;
export const inCountry = (name) => (THE.test(name) ? `in the ${name}` : `in ${name}`);

const ago = (years) => (years === 1 ? 'A year ago today' : `${years} years ago today`);

/**
 * The email's words: `{ subject, headline, caption }`: "3 years ago today: Fushimi Inari",
 * "3 years ago today you were in Japan", "Fushimi Inari, Japan".
 */
export function memoryWords({ years, landmarkName = null, countryName = null, mapName = null }) {
  const place = landmarkName || countryName;
  return {
    subject: place ? `${ago(years)}: ${place}` : `${ago(years)}, on your map`,
    headline: countryName ? `${ago(years)} you were ${inCountry(countryName)}` : `${ago(years)}, from “${mapName ?? 'your map'}”`,
    caption: [landmarkName, countryName].filter(Boolean).join(', '),
  };
}

/**
 * A moment's anniversary in words: "10 years ago today: Our wedding", "10 years ago today, in
 * Italy" and the moment's title.
 */
export function anniversaryWords({ years, title, countryName = null }) {
  return {
    subject: `${ago(years)}: ${title}`,
    headline: countryName ? `${ago(years)}, ${inCountry(countryName)}` : ago(years),
    caption: title,
  };
}

// Links in the emails, signed so they can't be made up: the photo and the unsubscribe link (no sign-in)
const sign = (purpose, value, secret) => crypto.createHmac('sha256', secret || 'on-this-day').update(`${purpose}:${value}`).digest('base64url').slice(0, 32);

// The photo link works for PHOTO_LINK_DAYS after the email is sent (audit 2, 22 Dec 2026, S3):
// long enough to open the email for weeks, not for as long as the photo exists, as an email can
// be forwarded or its reader taken off the map. Its expiry (`e`, whole seconds since 1970) is
// signed with the photo's id, so it can't be pushed back.
export const PHOTO_LINK_DAYS = 30;

/** The expiry of a photo link sent at `now`. */
export const photoLinkExpiry = (now = new Date(), days = PHOTO_LINK_DAYS) => Math.floor(now.getTime() / 1000) + days * 24 * 60 * 60;

export const photoLinkToken = (photoId, expires, secret) => sign('memory-photo', `${photoId}:${expires}`, secret);

/** True while a link's expiry is a whole number of seconds still to come. */
export function photoLinkLive(expires, now = new Date()) {
  const text = typeof expires === 'number' ? String(expires) : expires;
  if (typeof text !== 'string' || !/^\d{1,12}$/.test(text)) return false;
  return Number(text) * 1000 > now.getTime();
}

// The emails someone can stop, each its own unsubscribe link (`l`; none is "On this day", as
// the first emails' links say): "On this day", the "Welcome home" reminder after a trip, and
// special offers (JOBS.md job 22)
export const EMAIL_LISTS = Object.freeze({ onThisDay: 'on-this-day', tripShare: 'trips', offers: 'offers' });
export const unsubscribeToken = (userId, secret, list = EMAIL_LISTS.onThisDay) => sign(`unsubscribe:${list}`, userId, secret);

/** A token checked in constant time. */
export function tokenMatches(given, expected) {
  if (typeof given !== 'string' || given.length !== expected.length) return false;
  return crypto.timingSafeEqual(Buffer.from(given), Buffer.from(expected));
}
