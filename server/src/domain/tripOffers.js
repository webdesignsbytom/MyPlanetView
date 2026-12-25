// Sending a trip to someone who was there (docs/API.md "Sending a trip"): the queries. Accepting
// an offer starts a travel copy, approved already (services/travel/travelCopies.js copies it).
import { prisma } from '../prisma.js';
import { findPhotosToCopy } from './travelCopies.js';
import { TRIP_OFFERS_PENDING_MAX } from '../utils/tripOffers.js';
import { DAY_MS } from '../utils/time.js';

// What the sender's list shows
const LIST_SELECT = { id: true, email: true, name: true, status: true, expiresAt: true, createdAt: true, decidedAt: true };
const LIST_LIMIT = 50;

// What the offer's page shows, and what accepting needs
const OFFER_SELECT = {
  id: true,
  tripId: true,
  email: true,
  name: true,
  status: true,
  expiresAt: true,
  offeredById: true,
  copyId: true,
  offeredBy: { select: { name: true } },
  trip: {
    select: {
      id: true,
      title: true,
      status: true,
      startDate: true,
      endDate: true,
      mapId: true,
      stops: { select: { countryCode: true }, orderBy: { position: 'asc' } },
    },
  },
};

/** A trip's offers, newest first. */
export const findTripOffers = (tripId) =>
  prisma.tripOffer.findMany({ where: { tripId }, select: LIST_SELECT, orderBy: { createdAt: 'desc' }, take: LIST_LIMIT });

/**
 * Send it: with the trip's row locked, the offers waiting are counted (an open one to the same
 * address is replaced: sending again sends a new link). -> `{ offer }`, or `{ full: true }`.
 */
export const createTripOfferInDB = ({ tripId, offeredById, email, name, tokenHash, expiresAt }, now = new Date()) =>
  prisma.$transaction(async (tx) => {
    await tx.$queryRaw`SELECT 1 FROM "trip" WHERE "id" = ${tripId} FOR UPDATE`;
    await tx.tripOffer.deleteMany({ where: { tripId, email, status: 'PENDING' } });
    const waiting = await tx.tripOffer.count({ where: { tripId, status: 'PENDING', expiresAt: { gt: now } } });
    if (waiting >= TRIP_OFFERS_PENDING_MAX) return { full: true };
    const offer = await tx.tripOffer.create({ data: { tripId, offeredById, email, name, tokenHash, expiresAt }, select: LIST_SELECT });
    return { offer };
  });

export const findOfferByHash = (tokenHash) => prisma.tripOffer.findUnique({ where: { tokenHash }, select: OFFER_SELECT });

export const findOfferById = (id) => prisma.tripOffer.findUnique({ where: { id }, select: OFFER_SELECT });

/** The offers waiting for an address, newest first. */
export const findOpenOffersFor = (email, now = new Date()) =>
  prisma.tripOffer.findMany({
    where: { email, status: 'PENDING', expiresAt: { gt: now } },
    select: OFFER_SELECT,
    orderBy: { createdAt: 'desc' },
    take: TRIP_OFFERS_PENDING_MAX,
  });

/**
 * What goes with a trip on map `mapId`: its moments that aren't hidden, and the photos of the trip
 * and of those moments (never hidden ones or videos), in the order they were taken.
 * -> `{ momentIds, photoIds }`
 */
export async function findTripCopyContents(tripId, mapId) {
  const moments = await prisma.moment.findMany({ where: { tripId, mapId, hidden: false }, select: { id: true } });
  const momentIds = moments.map((m) => m.id);
  const photos = await findPhotosToCopy(mapId, { tripIds: [tripId], momentIds });
  return { momentIds, photoIds: photos.map((p) => p.id) };
}

/**
 * Accept it: the offer taken (still waiting and in date) and its copy made, approved by the
 * sender, in one transaction. -> the copy's id, or null when it was taken or ran out meanwhile.
 */
export const acceptOfferInDB = ({ offer, userId, toMapId, momentIds, photoIds }, now = new Date()) =>
  prisma.$transaction(async (tx) => {
    const taken = await tx.tripOffer.updateMany({
      where: { id: offer.id, status: 'PENDING', expiresAt: { gt: now } },
      data: { status: 'ACCEPTED', acceptedById: userId, decidedAt: now },
    });
    if (taken.count !== 1) return null;
    const copy = await tx.travelCopyRequest.create({
      data: {
        fromMapId: offer.trip.mapId,
        toMapId,
        travellerId: null,
        requestedById: userId,
        decidedById: offer.offeredById,
        status: 'APPROVED',
        decidedAt: now,
        tripIds: [offer.tripId],
        momentIds,
        photoIds,
      },
      select: { id: true },
    });
    await tx.tripOffer.update({ where: { id: offer.id }, data: { copyId: copy.id } });
    return copy.id;
  });

/** Say no to it while it's open. -> whether it was. */
export const declineOfferInDB = async (id, now = new Date()) =>
  (
    await prisma.tripOffer.updateMany({
      where: { id, status: 'PENDING', expiresAt: { gt: now } },
      data: { status: 'DECLINED', decidedAt: now },
    })
  ).count === 1;

/** The sender takes one off the trip's list (a waiting one can no longer be accepted). -> whether it was there. */
export const deleteTripOfferInDB = async (id, tripId) => (await prisma.tripOffer.deleteMany({ where: { id, tripId } })).count === 1;

/**
 * Retention, for the daily cron: offers accepted, declined or run out more than `olderThanDays`
 * ago (the addresses they were sent to go with them). -> `{ count }`
 */
export const deleteOldTripOffers = ({ olderThanDays = 30 } = {}, now = new Date()) => {
  const before = new Date(now.getTime() - olderThanDays * DAY_MS);
  return prisma.tripOffer.deleteMany({ where: { OR: [{ decidedAt: { lt: before } }, { expiresAt: { lt: before } }] } });
};
