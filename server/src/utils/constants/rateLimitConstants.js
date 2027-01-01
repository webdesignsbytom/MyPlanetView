// Rate limit windows/caps
import { DAY_MS, MINUTE_MS } from '../time.js';

// IPv6 visitors are counted per /64 (one home or phone gets a whole /64, so
// counting single addresses would let one visitor rotate through billions)
export const IPV6_SUBNET = 64;

// The whole API, in memory per instance (middleware/rateLimit.js): only a coarse
// backstop. An app session (map, stats, trips, photo pages, edits) makes far more
// calls than the marketing site this template started as, so 300 was too low.
export const GLOBAL_RATE_LIMIT = {
  windowMs: 15 * MINUTE_MS,
  max: 1000, // requests per IP per window
};

// Database-backed limits (middleware/dbRateLimit.js), shared by every Vercel
// instance. Per IP unless the route keys them by user (keyByUserId).

// The public contact form: each one emails the site's inbox
export const CONTACT_FORM_RATE_LIMIT = {
  name: 'contact-form',
  windowMs: 15 * MINUTE_MS,
  max: 5,
};

// Generic uploads (avatars, contact images): presign and confirm share this count,
// so one upload uses two
export const MEDIA_UPLOAD_RATE_LIMIT = {
  name: 'media-upload',
  windowMs: 15 * MINUTE_MS,
  max: 20,
};

// Looking a share code up: opening a link (GET /api/shared/:code) always counts,
// and so does a photo request whose code matches nothing, so codes can't be
// guessed through any /shared route faster than this
export const SHARE_LOOKUP_RATE_LIMIT = {
  name: 'share-lookup',
  windowMs: 15 * MINUTE_MS,
  max: 30,
};

// A link preview's page (GET /api/previews/page) for an address that opens nothing, per IP: a
// known link never counts, as every chat app's previews come from a few addresses (29 Nov 2026)
export const LINK_PREVIEW_RATE_LIMIT = {
  name: 'link-preview-lookup',
  windowMs: 15 * MINUTE_MS,
  max: 30,
};

// Offer clicks counted per IP (GET /go/:offerId). Beyond it the click still goes through,
// it just isn't counted, so nobody can pad an offer's tally
export const OFFER_CLICK_COUNT_LIMIT = {
  name: 'offer-click',
  windowMs: 15 * MINUTE_MS,
  max: 60,
};

// Card views counted per IP (POST /api/offers/seen), each report costing the views it
// carries (26 Dec 2026, the test audit: counted per report, one address could add 300 reports
// of 50 cards seen 20 times, 300,000 views in 15 minutes). A card counts after a second
// on screen, so a busy tab sees under one a second, 900 in 15 minutes; 1,000 leaves room for
// a household behind one address. Past it the report is answered as usual and not counted.
export const OFFER_VIEW_COUNT_LIMIT = {
  name: 'offer-seen',
  windowMs: 15 * MINUTE_MS,
  max: 1000,
};

// Looking up a promo code before signing up (GET /api/promo-codes/:code)
export const PROMO_LOOKUP_RATE_LIMIT = {
  name: 'promo-lookup',
  windowMs: 15 * MINUTE_MS,
  max: 30,
};

// Browsing an open share link (its photo pages and photos): one visit makes many
export const SHARE_BROWSE_RATE_LIMIT = {
  name: 'share-browse',
  windowMs: 15 * MINUTE_MS,
  max: 300,
};

// An import's photos (docs/API.md "Importing from Polarsteps"), per user: a presign carrying an
// import key counts here instead, as an import uploads hundreds of photos in one sitting
export const IMPORT_PHOTO_PRESIGN_RATE_LIMIT = {
  name: 'import-photo-presign',
  windowMs: 15 * MINUTE_MS,
  max: 600,
};

// An import's batches of trips, per user
export const IMPORT_TRIPS_RATE_LIMIT = {
  name: 'import-trips',
  windowMs: 15 * MINUTE_MS,
  max: 60,
};

export const PHOTO_PRESIGN_RATE_LIMIT = {
  name: 'photo-presign',
  windowMs: 15 * MINUTE_MS,
  max: 120,
};

// The uploaders' check for photos already on a map (2 Jan 2027, the browser test run's finding 33),
// per user: one request a pick of photos, or one for each 500 of a scan's, so as roomy as the presigns
export const PHOTO_DUPLICATES_RATE_LIMIT = {
  name: 'photo-duplicates',
  windowMs: 15 * MINUTE_MS,
  max: 120,
};

export const MEMBER_INVITE_RATE_LIMIT = {
  name: 'member-invite',
  windowMs: 60 * MINUTE_MS,
  max: 20,
};

// Adding people, per signed-in user (keyed by user id, not IP): each one sends an
// email from our domain, and Resend's free plan allows 100 a day in all
export const MEMBER_INVITE_DAILY_USER_LIMIT = {
  name: 'member-invite-user-day',
  windowMs: DAY_MS,
  max: 25,
};

// New maps per signed-in user a day. Someone sets up a solo, a couple's and a
// family map, maybe a few more; 20 leaves plenty of room while stopping a script
// filling the database
export const MAP_CREATE_DAILY_USER_LIMIT = {
  name: 'map-create-user-day',
  windowMs: DAY_MS,
  max: 20,
};

// Requests to copy your travels from a family map, per user per day: each emails the map's
// owner (docs/API.md "Travel copies")
export const TRAVEL_COPY_DAILY_USER_LIMIT = {
  name: 'travel-copy-user-day',
  windowMs: DAY_MS,
  max: 20,
};

// Friends challenges started per user per day (keyed by user, as new maps)
export const CHALLENGE_CREATE_DAILY_USER_LIMIT = {
  name: 'challenge-create-user-day',
  windowMs: DAY_MS,
  max: 10,
};

// Opening or joining a challenge by its link, per IP: codes would be guessed here
// "Guess where I was" (docs/API.md), per IP: everything a player sends (a game of ten photos
// is about 13 requests; an unknown code counts too, so codes can't be guessed), and new plays
export const GUESS_PLAY_RATE_LIMIT = {
  name: 'guess-play',
  windowMs: 15 * MINUTE_MS,
  max: 150,
};
export const GUESS_START_RATE_LIMIT = {
  name: 'guess-start',
  windowMs: 15 * MINUTE_MS,
  max: 20,
};

// Vs mode (docs/API.md "Vs mode"): comparisons started per user a day, and its join links
// looked up per IP (codes would be guessed there)
export const VS_CREATE_DAILY_USER_LIMIT = {
  name: 'vs-create-user-day',
  windowMs: DAY_MS,
  max: 10,
};
export const VS_LOOKUP_RATE_LIMIT = {
  name: 'vs-lookup',
  windowMs: 15 * MINUTE_MS,
  max: 30,
};

export const CHALLENGE_LOOKUP_RATE_LIMIT = {
  name: 'challenge-lookup',
  windowMs: 15 * MINUTE_MS,
  max: 30,
};

// A friends challenge's proofs added per user an hour (a list's thing done or a result, each a
// photo: docs/history/HISTORY.md job 23)
export const CHALLENGE_PROOF_HOURLY_USER_LIMIT = {
  name: 'challenge-proof-user-hour',
  windowMs: 60 * MINUTE_MS,
  max: 60,
};

// The links in emails people can stop (their picture, unsubscribing), per IP (docs/API.md "Emails")
export const EMAIL_LINK_RATE_LIMIT = {
  name: 'email-link',
  windowMs: 15 * MINUTE_MS,
  max: 120,
};

// Opening or redeeming a gift by its code, per IP: codes would be guessed here (docs/API.md "Gifts")
export const GIFT_LOOKUP_RATE_LIMIT = {
  name: 'gift-lookup',
  windowMs: 15 * MINUTE_MS,
  max: 30,
};

// Billing writes per signed-in user (checkout, plan and extra-map changes, the portal):
// each one calls Stripe
export const BILLING_RATE_LIMIT = {
  name: 'billing-user',
  windowMs: 15 * MINUTE_MS,
  max: 20,
};

// "Download my data" per signed-in user: the account, each map, and each page of 500
// photos (with their signed links) is a request, so a big account makes a hundred or so
// Feedback reports sent per user per hour (docs/API.md "Feedback"), keyed by user
export const FEEDBACK_RATE_LIMIT = {
  name: 'feedback-user',
  windowMs: 60 * MINUTE_MS,
  max: 10,
};

// Postcards sent per user a day (docs/API.md "Postcards"), and their links looked up per IP
// (codes would be guessed there, as a share link's)
export const POSTCARD_CREATE_DAILY_USER_LIMIT = {
  name: 'postcard-create-user-day',
  windowMs: DAY_MS,
  max: 30,
};
export const POSTCARD_LOOKUP_RATE_LIMIT = {
  name: 'postcard-lookup',
  windowMs: 15 * MINUTE_MS,
  max: 30,
};

// The print shop (docs/API.md "The print shop"), per user: print files uploaded an hour, prices
// asked (each one a call to Printful, which allows 120 a minute for the whole store) and
// Checkouts started
export const SHOP_PRESIGN_RATE_LIMIT = {
  name: 'shop-presign-user',
  windowMs: 60 * MINUTE_MS,
  max: 30,
};
export const SHOP_QUOTE_RATE_LIMIT = {
  name: 'shop-quote-user',
  windowMs: 15 * MINUTE_MS,
  max: 40,
};
export const SHOP_CHECKOUT_RATE_LIMIT = {
  name: 'shop-checkout-user',
  windowMs: 60 * MINUTE_MS,
  max: 20,
};

export const DATA_EXPORT_RATE_LIMIT = {
  name: 'data-export',
  windowMs: 60 * MINUTE_MS,
  max: 600,
};

// better-auth's limiter (window in seconds, not ms), on the database (auth.js).
// For sign-in, sign-up, change-password and change-email its own stricter rule
// replaces this one: 3 per 10 s.
export const BETTER_AUTH_RATE_LIMIT = {
  windowSeconds: 60,
  max: 100,
};

// Email sign-ins per account, from any IP (31 Dec 2026, the user's yes to the audit's SEC-1):
// better-auth's limit is per IP, so a guesser spread over many addresses could keep trying one
// account. Past 10 tries for one address in 15 minutes its sign-in waits for the window to end;
// one that opens a session clears the count (services/system/signInLimit.js)
export const SIGN_IN_ACCOUNT_LIMIT = {
  name: 'sign-in-account',
  windowMs: 15 * MINUTE_MS,
  max: 10,
};

// The admin and developer routes, per signed-in user, all of them in one count (31 Dec 2026, the
// audit's SEC-3): far more than a person clicking through the admin pages makes, little for a
// script working through every account with a stolen one (middleware/auth.js)
export const ADMIN_RATE_LIMIT = {
  name: 'admin',
  windowMs: 15 * MINUTE_MS,
  max: 600,
};

// better-auth routes that send email (password reset, verification, sign-up, change-email):
// 5 per 15 minutes per IP
export const AUTH_EMAIL_RATE_LIMIT = {
  windowSeconds: 15 * 60,
  max: 5,
};
