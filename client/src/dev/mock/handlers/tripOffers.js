// Mock mode only: sending a trip to someone who was there (docs/API.md "Sending a trip"). The
// trip's map's owner or a co-owner sends it to an address; whoever is signed in with that
// address, verified, saves it to a map they own or co-own, and a travel copy, approved already,
// copies it (the mock copies it all at once: ../travelCopies.js). Tokens are kept as they are
// (the server keeps their hashes); the seed's is `demo-sent-trip-0000001` for the test user.
import { fail, ok, raw, route } from '../mockAdapter';
import { getDb, me, newId, session } from '../store';
import { atLeast, mapRole, tripRole } from '../views';
import { LOCKED_MAP_MESSAGE, isMapLocked } from '../plans';
import { copyView, findPhotosToCopy, isCopyable, runTravelCopy } from '../travelCopies';
import { TRIP_OFFER_DAYS, TRIP_OFFERS_PENDING_MAX, offerState, offerKeyBody } from '@/utils/trips/tripOffers';
import { DAY_MS } from '@/utils/functions/time';
import { tidyEmail } from '@/utils/functions/email';

const M = {
  tripNotFound: `That trip doesn't exist, or it hasn't been shared with you.`,
  onlyManagers: `Only the map's owner and its co-owners can send a copy of a trip.`,
  invalidEmail: 'Please enter a valid email address.',
  yourself: `That's your own address: send it to someone who was there.`,
  badName: 'Write the name they went by, or leave it out.',
  full: `This trip already has ${TRIP_OFFERS_PENDING_MAX} copies waiting to be accepted. Wait for some, or take one back first.`,
  notFound: `That sent trip doesn't exist.`,
  invalid: 'This link to a trip is invalid, has been used or has expired.',
  wrongEmail: 'This trip was sent to a different email address. Sign in with that address, and verify it, to save it.',
  chooseMap: 'Choose one of your maps to save the trip to.',
  targetNotFound: `That map doesn't exist.`,
  sameMap: `That's the map the trip is on already. Choose another of your maps.`,
  takenBack: 'Taken back.',
  declined: 'No problem: nothing was saved.',
};
const NO_PERMISSION = 'You do not have permission to do that.';
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

const offers = () => {
  const db = getDb();
  if (!Array.isArray(db.tripOffers)) db.tripOffers = [];
  return db.tripOffers;
};
const isOpen = (o) => offerState(o) === 'WAITING';
const myEmail = () => String(me().email || '').toLowerCase();
const isMine = (o) => session.signedIn && me().emailVerified === true && myEmail() === o.email;
const cleanName = (value) => (typeof value === 'string' ? value.replace(/\s+/g, ' ').trim().slice(0, 60) || null : null);

const sentView = (o) => ({ id: o.id, email: o.email, name: o.name, state: offerState(o), createdAt: o.createdAt, expiresAt: o.expiresAt });

/** What goes with a trip: its moments that aren't hidden, and the photos of the trip and of those moments. */
function contentsOf(db, trip) {
  const momentIds = db.moments.filter((m) => m.tripId === trip.id && m.mapId === trip.mapId && !m.hidden).map((m) => m.id);
  const photoIds = findPhotosToCopy(db, trip.mapId, { tripIds: [trip.id], momentIds })
    .filter(isCopyable)
    .map((p) => p.id);
  return { momentIds, photoIds };
}

function receivedView(db, o, { counts = false } = {}) {
  const trip = db.trips.find((t) => t.id === o.tripId);
  const sender = db.users.find((u) => u.id === o.offeredById);
  const stops = db.stops.filter((s) => s.tripId === o.tripId).sort((a, b) => a.position - b.position);
  const contents = counts ? contentsOf(db, trip) : null;
  return {
    id: o.id,
    email: o.email,
    name: o.name,
    from: sender?.name || 'Someone',
    trip: {
      title: trip.title,
      status: trip.status,
      startDate: trip.startDate ?? null,
      endDate: trip.endDate ?? null,
      countryCodes: [...new Set(stops.map((s) => s.countryCode))],
    },
    photos: contents ? contents.photoIds.length : null,
    moments: contents ? contents.momentIds.length : null,
    expiresAt: o.expiresAt,
    forYou: isMine(o),
  };
}

/** The trip, for its map's owner or a co-owner. -> `{ trip }` or `{ error }` */
function sendable(tripId) {
  const trip = getDb().trips.find((t) => t.id === tripId);
  if (!trip || !atLeast(tripRole(trip), 'VIEWER')) return { error: fail(404, M.tripNotFound) };
  const map = getDb().maps.find((m) => m.id === trip.mapId);
  if (!atLeast(mapRole(map), 'CO_OWNER')) return { error: fail(403, M.onlyManagers) };
  return { trip };
}

/** An open offer by token or id (the id only for its own address), its trip still there. */
function findOpen({ token, id }) {
  const db = getDb();
  const found = id ? offers().find((o) => o.id === id && isMine(o)) : offers().find((o) => o.token === token);
  return found && isOpen(found) && db.trips.some((t) => t.id === found.tripId) ? found : null;
}

export function registerTripOfferRoutes() {
  route('GET', '/api/trips/:id/offers', ({ params }) => {
    const { trip, error } = sendable(params.id);
    if (error) return error;
    const { photoIds, momentIds } = contentsOf(getDb(), trip);
    const list = offers()
      .filter((o) => o.tripId === trip.id)
      .sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)));
    return ok({ offers: list.map(sentView), photos: photoIds.length, moments: momentIds.length });
  });

  route('POST', '/api/trips/:id/offers', ({ params, body }) => {
    const { trip, error } = sendable(params.id);
    if (error) return error;
    const email = typeof body?.email === 'string' ? tidyEmail(body.email) : '';
    if (!EMAIL.test(email)) return fail(400, M.invalidEmail);
    if (email === myEmail()) return fail(400, M.yourself);
    if (body?.name !== undefined && body?.name !== null && typeof body.name !== 'string') return fail(400, M.badName);
    const db = getDb();
    db.tripOffers = offers().filter((o) => !(o.tripId === trip.id && o.email === email && o.status === 'PENDING'));
    if (db.tripOffers.filter((o) => o.tripId === trip.id && isOpen(o)).length >= TRIP_OFFERS_PENDING_MAX) return fail(409, M.full);
    const now = new Date();
    const offer = {
      id: newId(),
      tripId: trip.id,
      offeredById: me().id,
      email,
      name: cleanName(body?.name),
      token: `mock-sent-trip-${newId()}`,
      status: 'PENDING',
      expiresAt: new Date(now.getTime() + TRIP_OFFER_DAYS * DAY_MS).toISOString(),
      createdAt: now.toISOString(),
      decidedAt: null,
      acceptedById: null,
      copyId: null,
    };
    db.tripOffers.push(offer);
    return ok({ offer: sentView(offer) }, 201);
  });

  route('DELETE', '/api/trips/:id/offers/:offerId', ({ params }) => {
    const { trip, error } = sendable(params.id);
    if (error) return error;
    const db = getDb();
    const before = offers().length;
    db.tripOffers = offers().filter((o) => !(o.id === params.offerId && o.tripId === trip.id));
    if (db.tripOffers.length === before) return fail(404, M.notFound);
    return raw({ status: 'success', message: M.takenBack });
  });

  route('GET', '/api/trip-offers', () => {
    if (!session.signedIn) return fail(401, 'No valid session. Please sign in.');
    const db = getDb();
    const mine = offers()
      .filter((o) => isMine(o) && isOpen(o) && db.trips.some((t) => t.id === o.tripId))
      .sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)));
    return ok({ offers: mine.map((o) => receivedView(db, o)) });
  });

  route('GET', '/api/trip-offers/:key', ({ params }) => {
    const offer = findOpen(offerKeyBody(params.key));
    if (!offer) return fail(404, M.invalid);
    return ok({ offer: receivedView(getDb(), offer, { counts: true }) });
  });

  /** The open offer the body names that the signed-in person may take. -> `{ offer }` or `{ error }` */
  const toTake = (body) => {
    if (!session.signedIn) return { error: fail(401, 'No valid session. Please sign in.') };
    const offer = findOpen({ token: body?.token, id: body?.id });
    if (!offer) return { error: fail(400, M.invalid) };
    if (!isMine(offer)) return { error: fail(403, M.wrongEmail) };
    return { offer };
  };

  route('POST', '/api/trip-offers/accept', ({ body }) => {
    const { offer, error } = toTake(body);
    if (error) return error;
    const db = getDb();
    const trip = db.trips.find((t) => t.id === offer.tripId);
    if (typeof body?.mapId !== 'string' || !body.mapId) return fail(400, M.chooseMap);
    const toMap = db.maps.find((m) => m.id === body.mapId && !m.deletedAt);
    const role = mapRole(toMap);
    if (!atLeast(role, 'VIEWER')) return fail(404, M.targetNotFound);
    if (!atLeast(role, 'CO_OWNER')) return fail(403, NO_PERMISSION);
    if (toMap.id === trip.mapId) return fail(400, M.sameMap);
    if (isMapLocked(toMap)) return fail(403, LOCKED_MAP_MESSAGE);
    const { momentIds, photoIds } = contentsOf(db, trip);
    const now = new Date().toISOString();
    const request = {
      id: newId(),
      fromMapId: trip.mapId,
      toMapId: toMap.id,
      travellerId: null,
      requestedById: me().id,
      decidedById: offer.offeredById,
      status: 'APPROVED',
      tripIds: [trip.id],
      momentIds,
      photoIds,
      photoCursor: 0,
      copiedPhotos: 0,
      skippedPhotos: 0,
      createdAt: now,
      decidedAt: now,
      finishedAt: null,
    };
    if (!Array.isArray(db.travelCopyRequests)) db.travelCopyRequests = [];
    db.travelCopyRequests.push(request);
    Object.assign(offer, { status: 'ACCEPTED', acceptedById: me().id, decidedAt: now, copyId: request.id });
    runTravelCopy(request);
    return ok({ copy: copyView(request) });
  });

  route('POST', '/api/trip-offers/decline', ({ body }) => {
    const { offer, error } = toTake(body);
    if (error) return error;
    Object.assign(offer, { status: 'DECLINED', decidedAt: new Date().toISOString() });
    return raw({ status: 'success', message: M.declined });
  });
}
