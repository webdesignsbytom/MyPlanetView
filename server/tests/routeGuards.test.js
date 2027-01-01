// Every route's guards, read off the app itself (26 Dec 2026, the test audit): a route that
// needs no sign-in, or a write that needs no verified email, is on one of the lists below with
// its reason. A new route that forgets `validateAuthentication` or `requireVerifiedEmail` fails
// here until it is given them, or put on a list on purpose. (App under test: BETTER_AUTH_SECRET,
// BETTER_AUTH_URL, FRONTEND_ORIGIN and DATABASE_URL placeholders on the command line.)
import { describe, expect, it } from 'vitest';

const { default: app } = await import('../src/server.js');
const { routesOf } = await import('./routeList.js');

const WRITES = new Set(['POST', 'PUT', 'PATCH', 'DELETE']);
const SIGNED_IN = 'validateAuthentication';
const VERIFIED = 'requireVerifiedEmail';
const STAFF = ['validateAdminRole', 'validateDeveloperRole'];

const { routes, problems } = routesOf(app);
const isStaff = (route) => STAFF.some((name) => route.guards.includes(name));
const isSharedLink = (route) => route.path.startsWith('/api/shared/:code');

// Open to anyone, each with its own guard: a webhook's signature, a cron's secret, a code's
// rate limit, or nothing to guard (public pages)
const PUBLIC = new Set([
  // better-auth: sign-up, sign-in, password resets (its own rate limits, src/auth.js)
  'ALL /api/auth/*splat',
  // Webhooks: each checks its signature
  'POST /api/billing/webhook',
  'POST /api/videos/stream-webhook',
  'POST /api/emails/resend-webhook',
  'POST /api/shop/printful-webhook',
  // Vercel's crons: each checks the cron secret
  'GET /api/media-services/cron/cleanup-orphans',
  'GET /api/emails/on-this-day/cron',
  // Is it up
  'GET /',
  'GET /health',
  // The second uptime monitor's: whether the daily jobs have run (ok or late, no times)
  'GET /health/daily-jobs',
  'GET /api/media-services/ping',
  // The contact form, open to visitors, with its image
  'POST /api/contact/create-new-contact-form',
  'POST /api/media-services/presign-url',
  'POST /api/media-services/confirm-upload',
  // The public pages' data
  'GET /api/countries',
  'GET /api/landmarks',
  'GET /api/community',
  'GET /api/billing/founding',
  'GET /api/shop/products',
  'GET /api/offers',
  'POST /api/offers/seen',
  'GET /go/:offerId',
  // A code looked up before signing up, rate limited
  'GET /api/promo-codes/:code',
  'GET /api/gifts/:code',
  'GET /api/invites/:token',
  'GET /api/trip-offers/:key',
  'GET /api/challenges/join/:code',
  'GET /api/vs/join/:code',
  // An email's links
  'POST /api/emails/unsubscribe',
  'GET /api/emails/photos/:photoId',
  // Anyone with a game's link plays it
  'GET /api/guess/:code',
  'POST /api/guess/:code/plays',
  'POST /api/guess/:code/plays/:playId/guesses',
  'PATCH /api/guess/:code/plays/:playId',
  // A slideshow's and a postcard's links
  'GET /api/show/:code',
  'GET /api/show/:code/photos',
  'GET /api/postcard/:code',
  // Link previews for chat apps (the picture's address is signed)
  'GET /api/previews/page',
  'GET /api/previews/image/:kind/:file',
]);

// Writes by a signed-in account whose email may not be verified yet (CLAUDE.md "Access and
// sharing"): adding or changing content needs it, these don't
const UNVERIFIED_WRITES = new Set([
  // The account's own settings
  'PUT /api/users/email-preferences',
  'PUT /api/users/map-settings',
  'PUT /api/users/leaving-plan',
  'DELETE /api/users/user/remove-avatar',
  'DELETE /api/media-services/delete-object',
  // Setting up a map, as the welcome page does
  'PATCH /api/maps/:mapId',
  'PATCH /api/maps/:mapId/design',
  'DELETE /api/maps/:mapId/design/picture',
  'POST /api/maps/:mapId/travellers',
  'PATCH /api/maps/:mapId/travellers/:travellerId',
  'DELETE /api/maps/:mapId/travellers/:travellerId',
  'POST /api/maps/:mapId/visits/quick-fill',
  // Paying, and whoever paid can always cancel (26 Dec 2026: changing plan, extra maps and a map
  // put on the plan too)
  'PUT /api/billing/currency',
  'POST /api/billing/trials',
  'POST /api/billing/checkout',
  'POST /api/billing/change-plan',
  'POST /api/billing/extra-maps',
  'POST /api/billing/portal',
  // "Cancel and refund" in the 14 days after the first payment (28 Dec 2026): whoever paid can
  // always have it back, as CLAUDE.md lists
  'POST /api/billing/refund',
  // Back from Checkout: what was paid for, recorded (27 Dec 2026)
  'POST /api/billing/sync',
  'POST /api/maps/:mapId/upgrade',
  'DELETE /api/maps/:mapId/upgrade',
  // Leaving something, or marking it seen
  'DELETE /api/challenges/:challengeId/me',
  'POST /api/challenges/:challengeId/seen',
  'DELETE /api/vs/:groupId/me',
  // Telling us about a problem
  'POST /api/feedback/screenshot/presign',
  'POST /api/feedback',
  // Answering an invite (its link came by email)
  'POST /api/invites/accept',
  'POST /api/trip-offers/accept',
  'POST /api/trip-offers/decline',
]);

describe('every route’s guards', () => {
  it('reads every router the app mounts, where server.js mounts it', () => {
    expect(problems).toEqual([]);
    expect(routes.length).toBeGreaterThan(300);
    expect(new Set(routes.map((r) => r.key)).size).toBe(routes.length);
  });

  it('needs a signed-in account, except the routes open to anyone and share links', () => {
    const open = routes.filter((r) => !r.guards.includes(SIGNED_IN) && !PUBLIC.has(r.key) && !isSharedLink(r));
    expect(open.map((r) => r.key)).toEqual([]);
  });

  it('a share link only ever reads', () => {
    const shared = routes.filter(isSharedLink);
    expect(shared.length).toBeGreaterThan(10);
    expect(shared.filter((r) => r.method !== 'GET').map((r) => r.key)).toEqual([]);
  });

  it('rate limits every open route with a code or token in its address, so codes can’t be guessed', () => {
    const codeInPath = routes.filter((r) => !r.guards.includes(SIGNED_IN) && /:(code|token|key)\b/.test(r.path));
    expect(codeInPath.length).toBeGreaterThan(10);
    expect(codeInPath.filter((r) => !r.guards.includes('dbRateLimiter')).map((r) => r.key)).toEqual([]);
  });

  it('needs a verified email for every write to content, after the sign-in check', () => {
    const writes = routes.filter((r) => WRITES.has(r.method) && r.guards.includes(SIGNED_IN) && !isStaff(r));
    const unverified = writes.filter((r) => !r.guards.includes(VERIFIED) && !UNVERIFIED_WRITES.has(r.key));
    expect(unverified.map((r) => r.key)).toEqual([]);
    const outOfOrder = writes.filter((r) => r.guards.includes(VERIFIED) && r.guards.indexOf(VERIFIED) < r.guards.indexOf(SIGNED_IN));
    expect(outOfOrder.map((r) => r.key)).toEqual([]);
  });

  it('keeps every admin and developer route for staff, signed in first', () => {
    const staffOnly = routes.filter((r) => r.path.includes('/admin/') || r.path.startsWith('/api/events/'));
    expect(staffOnly.length).toBeGreaterThan(20);
    expect(staffOnly.filter((r) => !isStaff(r)).map((r) => r.key)).toEqual([]);
    const outOfOrder = routes.filter((r) => isStaff(r) && Math.min(...STAFF.map((n) => r.guards.indexOf(n)).filter((i) => i >= 0)) < r.guards.indexOf(SIGNED_IN));
    expect(outOfOrder.map((r) => r.key)).toEqual([]);
  });

  it('lists only routes that exist, so the lists can’t keep a door open for a route gone', () => {
    const keys = new Set(routes.map((r) => r.key));
    expect([...PUBLIC, ...UNVERIFIED_WRITES].filter((key) => !keys.has(key))).toEqual([]);
  });
});
