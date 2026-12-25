// Travel offers (docs/API.md, "Travel offers"): the public list the client picks cards
// from, the click that counts and redirects, and the admin's list, changes and import.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse, sendMessageResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createOfferEvent } from '../event/travelUtils.js';
import { isUuid } from '../utils/travelValidation.js';
import { OFFER_PLACEMENTS, clickContext, fillOfferUrl, offerIsLive, parseOfferInput } from '../utils/offers.js';
import { buildOfferResults, isRobotAgent, parseResultsRange, parseSeenOffers } from '../utils/offerResults.js';
import { OFFER_CLICK_COUNT_LIMIT, OFFER_VIEW_COUNT_LIMIT } from '../utils/constants/rateLimitConstants.js';
import { clientIpKey, rateLimitShared } from '../middleware/dbRateLimit.js';
import {
  countOfferClick,
  countOfferViews,
  createOfferInDB,
  deleteOfferInDB,
  findLiveOffers,
  findOfferById,
  findOfferForClick,
  findOfferKeys,
  findOfferResults,
  findOffersForViews,
  findOffersWithClicks,
  updateOfferInDB,
} from '../domain/offers.js';
import { importOffers } from '../services/offers.js';
import { continentsByCode } from './helpers/countries.js';
import { badRequest, conflict, handler, notFound } from './helpers/travel.js';
import { DAY_MS } from '../utils/time.js';
import { toDateOnly } from '../utils/dates.js';
import { namesAnyField } from '../utils/changeBody.js';

// Every field this change reads: a change naming none of them is refused (utils/changeBody.js)
const OFFER_CHANGE_FIELDS = ['key', 'partner', 'title', 'blurb', 'kind', 'countryCode', 'placements', 'url', 'imageKey', 'weight', 'active', 'startsAt', 'endsAt'];

const D = DOMAINS.offers;
export const CLICK_STATS_DAYS = 30;

// The same for everyone, and changed rarely: browsers and Vercel's CDN keep it 5 minutes
// (one copy per Origin, as for the reference data)
export const OFFERS_CACHE_CONTROL = 'public, max-age=300, s-maxage=300, stale-while-revalidate=3600';

export const listOffersHandler = handler(D, 'List offers', async (req, res) => {
  const offers = await findLiveOffers();
  res.set('Cache-Control', OFFERS_CACHE_CONTROL);
  res.vary('Origin');
  return sendDataResponse(res, 200, { offers });
});

// GET /go/:offerId?p=GALLERY&dest=&country=&from=&to=: one more in today's tally for that
// placement (per IP, at most OFFER_CLICK_COUNT_LIMIT counted; the click still goes
// through), then a 302 to the partner's link with its placeholders filled. Nothing about
// the person is kept.
export const offerClickHandler = handler(D, 'Offer click', async (req, res) => {
  const offer = isUuid(req.params.offerId) ? await findOfferForClick(req.params.offerId) : null;
  if (!offer) return notFound(req, res, D, EVENT_MESSAGES.offerNotFound);
  if (!offerIsLive(offer)) return notFound(req, res, D, EVENT_MESSAGES.offerEnded);

  const placement = (req.query || {}).p;
  // A robot's click isn't counted, as its card views aren't (19 Dec 2026, the SEO review: Google
  // renders the guides, whose cards every visitor sees); it's still sent on
  if (OFFER_PLACEMENTS.includes(placement) && !isRobotAgent(req.get('user-agent'))) {
    const allowed = await rateLimitShared({ ...OFFER_CLICK_COUNT_LIMIT, key: `${OFFER_CLICK_COUNT_LIMIT.name}:${clientIpKey(req.ip)}` });
    if (allowed.ok) await countOfferClick(offer.id, placement).catch((err) => console.error('[offers] click not counted:', err.message));
  }
  res.set('Cache-Control', 'no-store');
  // The partner learns nothing from where the click came from
  res.set('Referrer-Policy', 'no-referrer');
  return res.redirect(302, fillOfferUrl(offer.url, clickContext(req.query || {})));
});

// POST /api/offers/seen `{ seen: [{ offerId, placement, count? }] }`: the cards a browser
// showed (at least half of each on screen for a second), added to today's tallies, by offer
// and placement only. Counted only for live offers in a placement they show in, never for a
// robot, and per IP at most OFFER_VIEW_COUNT_LIMIT views, each report costing every view it
// carries (before the offers are checked, so a padded report uses up its sender's budget too);
// past that, or if counting fails, the answer is the same 204, so a browser never sends a
// report twice. A wrong body is a 400 with no event logged (anyone may call it).
export const offersSeenHandler = handler(D, 'Offers seen', async (req, res) => {
  const parsed = parseSeenOffers(req.body);
  if (!parsed.ok) return sendMessageResponse(res, 400, EVENT_MESSAGES.offerViewsInvalid);
  res.set('Cache-Control', 'no-store');
  if (isRobotAgent(req.get('user-agent'))) return res.status(204).end();

  const views = parsed.rows.reduce((sum, row) => sum + row.count, 0);
  const allowed = await rateLimitShared({ ...OFFER_VIEW_COUNT_LIMIT, key: `${OFFER_VIEW_COUNT_LIMIT.name}:${clientIpKey(req.ip)}`, cost: views });
  if (allowed.ok) {
    const now = new Date();
    const offers = new Map((await findOffersForViews([...new Set(parsed.rows.map((r) => r.offerId))])).map((o) => [o.id, o]));
    const rows = parsed.rows.filter((r) => {
      const offer = offers.get(r.offerId);
      return offer && offerIsLive(offer, now) && offer.placements.includes(r.placement);
    });
    await countOfferViews(rows, now).catch((err) => console.error('[offers] views not counted:', err.message));
  }
  return res.status(204).end();
});

// Admin (ADMIN or DEVELOPER)

// GET /api/users/admin/offer-results?from=&to=: every offer's views and clicks from `from`
// to `to` (UTC days, both counted; the last 30 days by default), in all, per placement and
// per day (utils/offerResults.js buildOfferResults)
export const offerResultsHandler = handler(D, 'Offer results', async (req, res) => {
  const range = parseResultsRange(req.query || {});
  if (!range.ok) return badRequest(req, res, D, EVENT_MESSAGES.offerResultsRangeInvalid);
  const tallies = await findOfferResults(range.from, range.to);
  return sendDataResponse(res, 200, buildOfferResults({ ...tallies, from: range.from, to: range.to }));
});

const knownCountry = async () => {
  const codes = await continentsByCode();
  return (code) => codes.has(code);
};

export const listAdminOffersHandler = handler(D, 'List offers (admin)', async (req, res) => {
  const since = new Date(Date.now() - (CLICK_STATS_DAYS - 1) * DAY_MS);
  since.setUTCHours(0, 0, 0, 0);
  const offers = await findOffersWithClicks(since);
  return sendDataResponse(res, 200, { offers, clicksSince: toDateOnly(since) });
});

export const createOfferHandler = handler(D, 'Create offer', async (req, res) => {
  const parsed = parseOfferInput(req.body, { isKnownCountry: await knownCountry() });
  if (!parsed.ok) return badRequest(req, res, D, `${EVENT_MESSAGES.offerInvalid} (${parsed.field})`);
  if ((await findOfferKeys([parsed.data.key])).size) return conflict(req, res, D, EVENT_MESSAGES.offerKeyTaken);
  const offer = await createOfferInDB(parsed.data);
  logEvent(createOfferEvent({ user: req.user, action: 'Create Success', id: offer.id, detail: `key=${offer.key}`, statusCode: 201 }));
  return sendDataResponse(res, 201, { offer });
});

export const updateOfferHandler = handler(D, 'Update offer', async (req, res) => {
  const existing = isUuid(req.params.offerId) ? await findOfferById(req.params.offerId) : null;
  if (!existing) return notFound(req, res, D, EVENT_MESSAGES.offerNotFound);
  if (!namesAnyField(req.body, OFFER_CHANGE_FIELDS)) return badRequest(req, res, D, EVENT_MESSAGES.nothingToChange);
  const parsed = parseOfferInput(req.body, { existing, isKnownCountry: await knownCountry() });
  if (!parsed.ok) return badRequest(req, res, D, `${EVENT_MESSAGES.offerInvalid} (${parsed.field})`);
  const offer = Object.keys(parsed.data).length ? await updateOfferInDB(existing.id, parsed.data) : existing;
  logEvent(createOfferEvent({ user: req.user, action: 'Update Success', id: offer.id, detail: Object.keys(parsed.data).join(',') }));
  return sendDataResponse(res, 200, { offer });
});

// Deleting an offer deletes its click tallies too; turning it off (active: false) keeps them
export const deleteOfferHandler = handler(D, 'Delete offer', async (req, res) => {
  const existing = isUuid(req.params.offerId) ? await findOfferById(req.params.offerId) : null;
  if (!existing) return notFound(req, res, D, EVENT_MESSAGES.offerNotFound);
  await deleteOfferInDB(existing.id);
  logEvent(createOfferEvent({ user: req.user, action: 'Delete Success', id: existing.id, detail: `key=${existing.key}` }));
  return sendDataResponse(res, 200, { message: 'Offer deleted.' });
});

// `{ offers: [...] }` (the import file's shape): created or updated by key, all or none
export const importOffersHandler = handler(D, 'Import offers', async (req, res) => {
  const result = await importOffers(req.body);
  if (!result.ok) {
    return res.status(400).json({ status: 'fail', message: EVENT_MESSAGES.offersImportInvalid, data: { problems: result.problems } });
  }
  logEvent(createOfferEvent({ user: req.user, action: 'Import Success', detail: `created=${result.created} updated=${result.updated}` }));
  return sendDataResponse(res, 200, { created: result.created, updated: result.updated, keys: result.keys });
});
