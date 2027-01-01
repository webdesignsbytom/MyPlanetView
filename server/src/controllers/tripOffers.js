// Sending a trip to someone who was there (docs/API.md "Sending a trip"; 25 Dec 2026, the user's
// wish): the trip's map's owner or a co-owner sends it to an email address; whoever signs in with
// that address, verified, saves it to a map they own or co-own. Accepting starts a travel copy,
// approved already: services/travel/travelCopies.js copies it a run at a time, and the browser
// asks for the rest (POST /api/travel-copies/:id/continue), as for any travel copy.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse, sendMessageResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { runAfterResponse } from '../utils/background.js';
import { createSharingEvent } from '../event/travelUtils.js';
import { sanitizeEmail } from '../utils/sanitize.js';
import { cleanDisplayName } from '../utils/displayName.js';
import { canManage, canView } from '../utils/access.js';
import { isEmail, isUuid } from '../utils/travelValidation.js';
import { generateInviteToken, hashInviteToken } from '../utils/shareCodes.js';
import { LOCKED_MAP_MESSAGE } from '../utils/planLimits.js';
import { TRIP_OFFER_DAYS, isOfferOpen, offerState, offerTaker, parseOfferName } from '../utils/tripOffers.js';
import {
  acceptOfferInDB,
  createTripOfferInDB,
  declineOfferInDB,
  deleteTripOfferInDB,
  findOfferByHash,
  findOfferById,
  findOpenOffersFor,
  findTripCopyContents,
  findTripOffers,
} from '../domain/tripOffers.js';
import { findCopyRequest } from '../domain/travelCopies.js';
import { loadMapPlan } from '../services/travel/plans.js';
import { runTravelCopy } from '../services/travel/travelCopies.js';
import { emailTripOffer } from '../services/travel/tripOffers.js';
import { copyView } from './travelCopies.js';
import { badRequest, conflict, forbidden, handler, loadMap, loadTrip, notFound } from './helpers/travel.js';
import { DAY_MS } from '../utils/time.js';
import { toDateOnly } from '../utils/dates.js';

const D = DOMAINS.sharing;

const isTokenShaped = (token) => typeof token === 'string' && token.length >= 20 && token.length <= 200;

// Views

/** For the sender: who it went to and where it stands (declined and run out both "not accepted"). */
const sentView = (o) => ({ id: o.id, email: o.email, name: o.name, state: offerState(o), createdAt: o.createdAt, expiresAt: o.expiresAt });

/** For the person it was sent to: the trip, who sent it, and what comes with it. */
function receivedView(o, { photos = null, moments = null, forYou = false } = {}) {
  return {
    id: o.id,
    email: o.email,
    name: o.name,
    from: cleanDisplayName(o.offeredBy?.name) || 'Someone',
    trip: {
      title: o.trip.title,
      status: o.trip.status,
      startDate: toDateOnly(o.trip.startDate),
      endDate: toDateOnly(o.trip.endDate),
      countryCodes: [...new Set(o.trip.stops.map((s) => s.countryCode))],
    },
    photos,
    moments,
    expiresAt: o.expiresAt,
    forYou,
  };
}

// The sender's side, on the trip (`/api/trips/:id/offers`)

/** Load the trip for its map's owner or a co-owner: answers 404 or 403 and returns null otherwise. */
async function loadSendableTrip(req, res) {
  const { trip, mapRole, role } = await loadTrip(req, req.params.id);
  if (!trip || !canView(role)) {
    notFound(req, res, D, EVENT_MESSAGES.tripNotFound);
    return null;
  }
  if (!canManage(mapRole)) {
    forbidden(req, res, D, EVENT_MESSAGES.onlyManagersSendTrip);
    return null;
  }
  return trip;
}

/** GET /api/trips/:id/offers: who it's been sent to, and what a copy takes. -> `{ offers, photos, moments }` */
export const getTripOffersHandler = handler(D, 'Trip offers', async (req, res) => {
  const trip = await loadSendableTrip(req, res);
  if (!trip) return undefined;
  const [offers, contents] = await Promise.all([findTripOffers(trip.id), findTripCopyContents(trip.id, trip.mapId)]);
  return sendDataResponse(res, 200, { offers: offers.map(sentView), photos: contents.photoIds.length, moments: contents.momentIds.length });
});

/**
 * POST /api/trips/:id/offers `{ email, name? }`: send it. Sending to the same address again
 * sends a new link in place of the old one. -> 201 `{ offer }`
 */
export const sendTripOfferHandler = handler(D, 'Trip offer send', async (req, res) => {
  const trip = await loadSendableTrip(req, res);
  if (!trip) return undefined;
  const body = req.body || {};
  const email = sanitizeEmail(body.email);
  if (!isEmail(email)) return badRequest(req, res, D, EVENT_MESSAGES.invalidEmail);
  if (email === String(req.user.email).toLowerCase()) return badRequest(req, res, D, EVENT_MESSAGES.cannotSendTripToYourself);
  const name = parseOfferName(body.name);
  if (!name.ok) return badRequest(req, res, D, EVENT_MESSAGES.invalidOfferName);

  const token = generateInviteToken();
  const expiresAt = new Date(Date.now() + TRIP_OFFER_DAYS * DAY_MS);
  const { full, offer } = await createTripOfferInDB({
    tripId: trip.id,
    offeredById: req.user.id,
    email,
    name: name.value,
    tokenHash: hashInviteToken(token),
    expiresAt,
  });
  if (full) return conflict(req, res, D, EVENT_MESSAGES.tripOffersFull);

  logEvent(createSharingEvent({ user: req.user, action: 'Trip Offer Send Success', id: trip.id, detail: `offer=${offer.id}`, statusCode: 201 }));
  runAfterResponse(
    findTripCopyContents(trip.id, trip.mapId)
      .then(({ photoIds, momentIds }) =>
        emailTripOffer({ to: email, sender: req.user, trip, name: name.value, token, expiresAt, photos: photoIds.length, moments: momentIds.length }),
      )
      .then((sent) => {
        if (!sent) logEvent(createSharingEvent({ user: req.user, action: 'Email Failed', detail: EVENT_MESSAGES.shareEmailFailed, statusCode: 500 }));
      }),
  );
  return sendDataResponse(res, 201, { offer: sentView(offer) });
});

/** DELETE /api/trips/:id/offers/:offerId: take one back (a waiting one stops working) or clear it from the list. */
export const deleteTripOfferHandler = handler(D, 'Trip offer delete', async (req, res) => {
  const trip = await loadSendableTrip(req, res);
  if (!trip) return undefined;
  const { offerId } = req.params;
  if (!isUuid(offerId) || !(await deleteTripOfferInDB(offerId, trip.id))) return notFound(req, res, D, EVENT_MESSAGES.tripOfferNotFound);
  logEvent(createSharingEvent({ user: req.user, action: 'Trip Offer Delete Success', id: trip.id, detail: `offer=${offerId}` }));
  return sendMessageResponse(res, 200, EVENT_MESSAGES.tripOfferTakenBack);
});

// The receiving side (`/api/trip-offers`)

/**
 * An open offer by its emailed token, or by its id for the signed-in person it's for (their
 * list, GET /api/trip-offers). -> the offer, or null (unknown, used, run out, or not theirs by id)
 */
async function findOpenOffer(req, { token, id }) {
  let offer = null;
  if (isUuid(id)) {
    if (!req.user) return null;
    offer = await findOfferById(id);
    if (offer && offerTaker(offer, req.user) !== 'ok') return null;
  } else if (isTokenShaped(token)) {
    offer = await findOfferByHash(hashInviteToken(token));
  }
  return offer && isOfferOpen(offer) ? offer : null;
}

/** GET /api/trip-offers: the trips waiting for the signed-in person's verified address. -> `{ offers }` */
export const getMyTripOffersHandler = handler(D, 'My trip offers', async (req, res) => {
  if (!req.user.emailVerified) return sendDataResponse(res, 200, { offers: [] });
  const offers = await findOpenOffersFor(String(req.user.email).toLowerCase());
  return sendDataResponse(res, 200, { offers: offers.map((o) => receivedView(o, { forYou: true })) });
});

/**
 * GET /api/trip-offers/:key: what was sent, by the emailed token (signed out too: holding the
 * token proves the inbox), or by id for the person it's for. `forYou`: whether the signed-in
 * person can save it. Unknown, used or run out -> 404.
 */
export const getTripOfferHandler = handler(D, 'Trip offer', async (req, res) => {
  const { key } = req.params;
  const offer = await findOpenOffer(req, isUuid(key) ? { id: key } : { token: key });
  if (!offer) return notFound(req, res, D, EVENT_MESSAGES.tripOfferInvalid);
  const { photoIds, momentIds } = await findTripCopyContents(offer.tripId, offer.trip.mapId);
  const forYou = Boolean(req.user) && offerTaker(offer, req.user) === 'ok';
  return sendDataResponse(res, 200, { offer: receivedView(offer, { photos: photoIds.length, moments: momentIds.length, forYou }) });
});

/** The open offer named by the body (`token` or `id`) that the signed-in person may take: answers and returns null otherwise. */
async function loadOfferToTake(req, res) {
  const body = req.body || {};
  const offer = await findOpenOffer(req, { token: body.token, id: body.id });
  if (!offer) {
    badRequest(req, res, D, EVENT_MESSAGES.tripOfferInvalid);
    return null;
  }
  if (offerTaker(offer, req.user) !== 'ok') {
    forbidden(req, res, D, EVENT_MESSAGES.tripOfferWrongEmail);
    return null;
  }
  return offer;
}

/**
 * POST /api/trip-offers/accept `{ token | id, mapId }`: save it to a map the caller owns or
 * co-owns; the copy starts at once. -> `{ copy }` (a travel copy's view: carry on with
 * POST /api/travel-copies/:id/continue until it's DONE)
 */
export const acceptTripOfferHandler = handler(D, 'Trip offer accept', async (req, res) => {
  const offer = await loadOfferToTake(req, res);
  if (!offer) return undefined;
  const { mapId } = req.body || {};
  if (!isUuid(mapId)) return badRequest(req, res, D, EVENT_MESSAGES.chooseMapForTripCopy);
  const { map, role } = await loadMap(req, mapId);
  if (!map || !canView(role)) return notFound(req, res, D, EVENT_MESSAGES.copyTargetNotFound);
  if (!canManage(role)) return forbidden(req, res, D);
  if (map.id === offer.trip.mapId) return badRequest(req, res, D, EVENT_MESSAGES.tripCopySameMap);
  const mapPlan = await loadMapPlan(map.id);
  if (mapPlan?.locked) return forbidden(req, res, D, LOCKED_MAP_MESSAGE);

  const { momentIds, photoIds } = await findTripCopyContents(offer.tripId, offer.trip.mapId);
  const copyId = await acceptOfferInDB({ offer, userId: req.user.id, toMapId: map.id, momentIds, photoIds });
  if (!copyId) return badRequest(req, res, D, EVENT_MESSAGES.tripOfferInvalid);
  logEvent(
    createSharingEvent({ user: req.user, action: 'Trip Offer Accept Success', id: offer.tripId, detail: `offer=${offer.id} copy=${copyId} toMap=${map.id}` }),
  );

  // The first run now; the browser asks for the rest, the daily cron as a backstop
  let current;
  try {
    current = await runTravelCopy(copyId);
  } catch (err) {
    console.error('[trip-offer] first run failed:', err?.message);
    current = await findCopyRequest(copyId);
  }
  return sendDataResponse(res, 200, { copy: copyView(current, req.user.id) });
});

/** POST /api/trip-offers/decline `{ token | id }`: say no; the sender only ever sees "Not accepted". */
export const declineTripOfferHandler = handler(D, 'Trip offer decline', async (req, res) => {
  const offer = await loadOfferToTake(req, res);
  if (!offer) return undefined;
  if (!(await declineOfferInDB(offer.id))) return badRequest(req, res, D, EVENT_MESSAGES.tripOfferInvalid);
  logEvent(createSharingEvent({ user: req.user, action: 'Trip Offer Decline Success', id: offer.tripId, detail: `offer=${offer.id}` }));
  return sendMessageResponse(res, 200, EVENT_MESSAGES.tripOfferDeclined);
});
