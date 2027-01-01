import 'dotenv/config';
import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import { API_CSP_DIRECTIVES, PAGE_CSP } from './utils/constants/apiCsp.js';
import { toNodeHandler } from 'better-auth/node';
import { requestLogger } from './utils/requestLog.js';

// Path
import { join } from 'path';
import * as url from 'url';

import { auth } from './auth.js';
import prisma from './prisma.js';
import eventRouter from './routes/events.js';
import userRouter from './routes/users.js';
import contactRouter from './routes/contact.js';
import mediaRouter from './routes/mediaGeneric.js';
// Travel
import placesRouter from './routes/places.js';
import communityRouter from './routes/community.js';
import mapRouter from './routes/maps.js';
import tripRouter from './routes/trips.js';
import photoRouter from './routes/photos.js';
import momentRouter from './routes/moments.js';
import travelCopyRouter from './routes/travelCopies.js';
import pinRouter from './routes/pins.js';
import goalRouter from './routes/goals.js';
import promoRouter from './routes/promoCodes.js';
import giftRouter from './routes/gifts.js';
import emailRouter from './routes/emails.js';
import { offerClickRouter, offersRouter } from './routes/offers.js';
import challengeRouter from './routes/challenges.js';
import { guessGameRouter, guessRouter } from './routes/guessGames.js';
import { photoShowRouter, showRouter } from './routes/photoShows.js';
import vsRouter from './routes/vs.js';
import flightRouter from './routes/flights.js';
import feedbackRouter from './routes/feedback.js';
import { postcardRouter, postcardsRouter } from './routes/postcards.js';
import { shopRouter } from './routes/shop.js';
import previewRouter from './routes/previews.js';
import sharedRouter from './routes/shared.js';
import inviteRouter from './routes/invites.js';
import tripOfferRouter from './routes/tripOffers.js';
// Plans and payments
import billingRouter from './routes/billing.js';
import { stripeWebhookHandler } from './controllers/billing.js';
import { streamWebhookHandler } from './controllers/videos.js';
import { resendWebhookHandler } from './controllers/emailWebhook.js';
import {
  EVENT_MESSAGES,
  RESPONSE_MESSAGES,
  sendMessageResponse,
} from './utils/responses/responses.js';
import { FRONTEND_ORIGINS } from './utils/config.js';
import { requestContextMiddleware } from './utils/requestContext.js';
import { BODY_LIMIT, LARGE_BODY_LIMIT, takesLargeBody } from './utils/bodyLimits.js';
import { createAppEvent } from './event/events.js';
import { globalRateLimiter } from './middleware/rateLimit.js';
import { originCheck } from './middleware/originCheck.js';
import { findCronCursorTimes } from './domain/cronCursors.js';
import { CRON_JOB_IDS, cronRanKey, dailyJobsHealth } from './utils/cronRuns.js';

const app = express();

// Real client IP from Vercel's proxy (rate limits are per visitor)
app.set('trust proxy', 1);

const PORT = process.env.PORT || 4000;
const HTTP_URL = process.env.HTTP_URL || 'http://localhost:';

const __dirname = url.fileURLToPath(new URL('.', import.meta.url));

// Global middleware

// Security headers. The CSP allows nothing on the API's JSON; the status and 404 pages set their
// own, and the link preview page none (utils/constants/apiCsp.js; 31 Dec 2026, the audit's SEC-6)
app.use(helmet({ contentSecurityPolicy: { useDefaults: false, directives: API_CSP_DIRECTIVES } }));

// The API (and its status page) never belongs in search results, and no reply is kept by a
// cache unless its route says so (countries and landmarks, offers set their own), so no cache
// on the way ever keeps one person's reply for another
app.use((_req, res, next) => {
  res.set('X-Robots-Tag', 'noindex, nofollow');
  res.set('Cache-Control', 'no-store');
  next();
});

// Per-request requestId (X-Request-Id)
app.use(requestContextMiddleware);

// Request logger (morgan; share codes, tokens and query values redacted)
app.use(requestLogger);

const allowedOrigins = new Set(FRONTEND_ORIGINS);

app.use(
  cors({
    origin(origin, cb) {
      // allow server-to-server tools (no Origin header)
      if (!origin) return cb(null, true);

      const ok = allowedOrigins.has(origin);
      if (!ok) {
        console.warn('[CORS] rejected origin:', origin);
      }
      return cb(null, ok);
    },
    credentials: true,
    methods: ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS'],
    allowedHeaders: ['Content-Type', 'Authorization'],
  }),
);

// CSRF: a write from a browser on another site is refused (403) before anything
// runs, better-auth included (middleware/originCheck.js)
app.use(originCheck);

// Stripe's webhook needs the exact bytes it sent to check the signature, so it gets a
// raw body here, before the JSON parser. Stripe sends no Origin and no Sec-Fetch-Site,
// so originCheck lets it through; the signature is what's checked.
app.post(
  '/api/billing/webhook',
  globalRateLimiter,
  express.raw({ type: 'application/json', limit: '1mb' }),
  stripeWebhookHandler,
);
// Mux's notices (a video converted, or failed): raw body for the signature
app.post(
  '/api/videos/stream-webhook',
  globalRateLimiter,
  express.raw({ type: 'application/json', limit: '1mb' }),
  streamWebhookHandler,
);
// Resend's notices (an email bounced for good, or was reported as spam): raw body for the
// signature (docs/API.md "Bounces")
app.post(
  '/api/emails/resend-webhook',
  globalRateLimiter,
  express.raw({ type: 'application/json', limit: '1mb' }),
  resendWebhookHandler,
);

// JSON only, and no urlencoded parser: every client sends JSON, while a plain HTML
// form can only post urlencoded, multipart or text/plain bodies, which stay unparsed.
// 100 KB, but 2 MB for the two imports (utils/bodyLimits.js).
const smallJson = express.json({ limit: BODY_LIMIT });
const largeJson = express.json({ limit: LARGE_BODY_LIMIT });
app.use(function jsonParser(req, res, next) {
  return (takesLargeBody(req.path) ? largeJson : smallJson)(req, res, next);
});

// Global rate limit
app.use(globalRateLimiter);

// Better Auth routes (mount first is fine)
app.all('/api/auth/*splat', toNodeHandler(auth));

// Routes

app.use('/api/events', eventRouter);
app.use('/api/users', userRouter);
app.use('/api/contact', contactRouter);
app.use('/api/media-services', mediaRouter);

// Travel (contract: docs/API.md)
app.use('/api', placesRouter); // /api/countries, /api/landmarks
app.use('/api/community', communityRouter); // what members have done, for the public pages
app.use('/api/maps', mapRouter);
app.use('/api/trips', tripRouter);
app.use('/api/photos', photoRouter);
app.use('/api/moments', momentRouter);
// Taking your travels with you: one request (docs/API.md "Travel copies")
app.use('/api/travel-copies', travelCopyRouter);
app.use('/api/pins', pinRouter);
app.use('/api/goals', goalRouter);
app.use('/api/promo-codes', promoRouter);
// Gifts of a year of a plan (docs/API.md "Gifts")
app.use('/api/gifts', giftRouter);
// "On this day" and the links in its emails (docs/API.md "Emails")
app.use('/api/emails', emailRouter);
app.use('/api/offers', offersRouter);
app.use('/api/challenges', challengeRouter);
// "Guess where I was": a game by its code (anyone), and deleting one (its map's editors)
app.use('/api/guess', guessRouter);
app.use('/api/guess-games', guessGameRouter);
// Slideshows of chosen photos: one by its link's code (anyone), and changing one (its map's editors)
app.use('/api/show', showRouter);
// Link previews: a share link's own title and picture for the chat apps' bots (docs/API.md)
app.use('/api/previews', previewRouter);
app.use('/api/photo-shows', photoShowRouter);
// Vs mode: friends compared on everything (docs/API.md "Vs mode")
app.use('/api/vs', vsRouter);
app.use('/api/flights', flightRouter);
// Feedback sent from the map (docs/API.md "Feedback"); the admin's are under /api/users
app.use('/api/feedback', feedbackRouter);
// Postcards: the sender's own, and one by its link's code (anyone; docs/API.md "Postcards")
app.use('/api/postcards', postcardsRouter);
app.use('/api/postcard', postcardRouter);
// The print shop: products, a price, Checkout, the buyer's orders, Printful's webhook (docs/API.md)
app.use('/api/shop', shopRouter);
// An offer card's link (docs/API.md, "Travel offers"): counts the click and redirects
app.use('/go', offerClickRouter);
app.use('/api/shared', sharedRouter);
app.use('/api/invites', inviteRouter);
app.use('/api/trip-offers', tripOfferRouter);
app.use('/api/billing', billingRouter);

app.get('/', (_req, res) => {
  res.set('Content-Security-Policy', PAGE_CSP);
  res.sendFile('index.html', { root: join(__dirname, 'views') });
});

// Uptime monitors (UptimeRobot) call this every few minutes. It runs a tiny
// query, so the check also fails when the database can't be reached, not
// only when the API itself is down. It gives up after 5 seconds, so a stuck
// database connection shows as down instead of leaving the request waiting.
// Error details go to the logs only, never to the public response.
const HEALTH_DB_TIMEOUT_MS = 5000;

/** `query()`'s answer, or an error once HEALTH_DB_TIMEOUT_MS has passed. */
async function withinHealthTimeout(query) {
  let timer;
  try {
    return await Promise.race([
      query(),
      new Promise((_resolve, reject) => {
        timer = setTimeout(
          () => reject(new Error(`timed out after ${HEALTH_DB_TIMEOUT_MS} ms`)),
          HEALTH_DB_TIMEOUT_MS,
        );
      }),
    ]);
  } finally {
    clearTimeout(timer);
  }
}

// Prisma's messages span several lines; squash to one for the logs.
const oneLine = (error) => String(error?.message ?? error).replace(/\s+/g, ' ').trim();

app.get('/health', async (_req, res) => {
  res.set('Cache-Control', 'no-store');
  try {
    await withinHealthTimeout(() => prisma.$queryRaw`SELECT 1`);
    res.json({ ok: true, db: 'ok' });
  } catch (error) {
    console.error('[HEALTH] database check failed:', oneLine(error));
    res.status(503).json({ ok: false, db: 'unreachable' });
  }
});

// A second uptime monitor calls this (1 Jan 2027, the bug hunt): it fails (503) when either
// daily job hasn't run in 26 hours, as a cron that never starts, is refused (CRON_SECRET missing
// or wrong on Vercel) or is cut off at 60 seconds tells nobody otherwise. Each run notes its time
// (services/system/cronRuns.js); this reads the two notes by their keys. Says only ok or late.
app.get('/health/daily-jobs', async (_req, res) => {
  res.set('Cache-Control', 'no-store');
  try {
    const times = await withinHealthTimeout(() => findCronCursorTimes(CRON_JOB_IDS.map(cronRanKey)));
    const health = dailyJobsHealth(Object.fromEntries(CRON_JOB_IDS.map((job) => [job, times[cronRanKey(job)]])));
    res.status(health.ok ? 200 : 503).json(health);
  } catch (error) {
    console.error('[HEALTH] daily jobs check failed:', oneLine(error));
    res.status(503).json({ ok: false, db: 'unreachable' });
  }
});

// 404. Anything under /api answers JSON: the site's requests accept */*, which counts as HTML,
// and the client shows the reply's message (audit 2, 22 Dec 2026)
app.use((req, res) => {
  res.status(404);

  if (req.path === '/api' || req.path.startsWith('/api/')) {
    sendMessageResponse(res, 404, '404 Not Found');
  } else if (req.accepts('html')) {
    res.set('Content-Security-Policy', PAGE_CSP);
    res.sendFile(join(__dirname, 'views', '404.html'));
  } else if (req.accepts('json')) {
    sendMessageResponse(res, 404, '404 Not Found');
  } else {
    res.type('txt').send('404 Not Found');
  }
});

// Global error handler (anything a controller didn't catch)
app.use((error, req, res, _next) => {
  // Body-parser errors are the client's (bad JSON, body too large): no 500, no CRITICAL event
  const clientStatus = error?.status >= 400 && error?.status < 500 ? error.status : null;
  if (clientStatus) {
    if (res.headersSent) return;
    if (clientStatus === 413) return sendMessageResponse(res, 413, 'Request body is too large.');
    return sendMessageResponse(res, 400, EVENT_MESSAGES.malformedData);
  }

  console.error('[ERROR HANDLER]', error);

  createAppEvent({
    level: 'CRITICAL',
    domain: 'system',
    action: 'uncaught-error',
    message: error?.message || 'Unhandled server error',
    statusCode: 500,
    stack: error?.stack,
    path: req.originalUrl,
    method: req.method,
  }).catch((e) =>
    console.error('[ERROR HANDLER] failed to persist AppEvent:', e)
  );

  if (res.headersSent) return;

  // Prisma errors a controller let through
  if (error.code === 'P2002') return sendMessageResponse(res, 409, RESPONSE_MESSAGES.ConflictEvent);
  if (error.code === 'P2025') return sendMessageResponse(res, 404, 'That record does not exist.');

  return sendMessageResponse(res, 500, RESPONSE_MESSAGES.ServerErrorEvent);
});

// Skip listen() under test
if (process.env.NODE_ENV !== 'test') {
  app.listen(PORT, () => {
    console.log(
      `\nServer is running on ${HTTP_URL}${PORT}\nThis no longer consumes souls\n`,
    );
  });
}

export default app;
