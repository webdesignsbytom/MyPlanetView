// What a link preview reads (services/previews/linkPreviews.js; docs/API.md "Link previews"): each
// kind's row by its link's code (the page) or by its id (the picture, whose address is signed),
// with only the fields a preview shows. A map or trip only while its link is on. Nothing of a map
// whose links are closed (MAP_LINKS_OPEN: in the bin, or its owner's account deactivated), nor a
// postcard whose sender's account is.
import { prisma } from '../prisma.js';
import { MAP_LINKS_OPEN } from './maps.js';

const LINK_ON = 'ANYONE_WITH_LINK';
const MAP_SELECT = { id: true, name: true, linkAccess: true };
const TRIP_SELECT = { id: true, title: true, linkAccess: true, startDate: true, endDate: true, stops: { select: { countryCode: true }, orderBy: { position: 'asc' } } };
const CHALLENGE_SELECT = { id: true, title: true, startsOn: true, endsOn: true, createdById: true };
const GROUP_SELECT = { id: true, title: true, createdById: true };
const SHOW_SELECT = { id: true, mapId: true, title: true, photoIds: true };
const POSTCARD_SELECT = { id: true, countryCode: true, fromName: true };
const GAME_SELECT = { id: true, title: true, photoIds: true, map: { select: { name: true } } };

const linkOn = (row) => (row?.linkAccess === LINK_ON ? row : null);

/** A share link's map or trip, while its link is on: `{ kind: 'map'|'trip', row }` or null. */
export async function findSharedForPreview({ code, id, kind }) {
  if (code) {
    const map = await prisma.travelMap.findUnique({ where: { shareCode: code, ...MAP_LINKS_OPEN }, select: MAP_SELECT });
    if (map) return linkOn(map) ? { kind: 'map', row: map } : null;
    const trip = await prisma.trip.findUnique({ where: { shareCode: code, map: MAP_LINKS_OPEN }, select: TRIP_SELECT });
    return linkOn(trip) ? { kind: 'trip', row: trip } : null;
  }
  if (kind === 'map') {
    const map = linkOn(await prisma.travelMap.findUnique({ where: { id, ...MAP_LINKS_OPEN }, select: MAP_SELECT }));
    return map ? { kind: 'map', row: map } : null;
  }
  const trip = linkOn(await prisma.trip.findUnique({ where: { id, map: MAP_LINKS_OPEN }, select: TRIP_SELECT }));
  return trip ? { kind: 'trip', row: trip } : null;
}

/** The places a map has been to or lived in, as its visits mark them. */
export const findVisitedPlaceCodes = async (mapId) =>
  (await prisma.countryVisit.findMany({ where: { mapId, status: { in: ['VISITED', 'LIVED'] } }, select: { countryCode: true } })).map(
    (visit) => visit.countryCode,
  );

const where = ({ code, id }, codeField) => (code ? { [codeField]: code } : { id });

export const findChallengeForPreview = (lookup) => prisma.friendChallenge.findUnique({ where: where(lookup, 'joinCode'), select: CHALLENGE_SELECT });
export const findVsGroupForPreview = (lookup) => prisma.vsGroup.findUnique({ where: where(lookup, 'joinCode'), select: GROUP_SELECT });
export const findShowForPreview = (lookup) => prisma.photoShow.findUnique({ where: { ...where(lookup, 'code'), map: MAP_LINKS_OPEN }, select: SHOW_SELECT });
export const findPostcardForPreview = (lookup) => prisma.postcard.findUnique({ where: { ...where(lookup, 'code'), sender: { isActive: true } }, select: POSTCARD_SELECT });
export const findGuessGameForPreview = (lookup) => prisma.guessGame.findUnique({ where: { ...where(lookup, 'code'), map: MAP_LINKS_OPEN }, select: GAME_SELECT });

/** A starter's name and how many are in, for a challenge or a comparison. */
export async function findEntriesForPreview(kind, groupId, starterId) {
  const [count, starter] =
    kind === 'challenge'
      ? await Promise.all([
          prisma.friendChallengeEntry.count({ where: { challengeId: groupId } }),
          starterId ? prisma.friendChallengeEntry.findUnique({ where: { challengeId_userId: { challengeId: groupId, userId: starterId } }, select: { user: { select: { name: true } } } }) : null,
        ])
      : await Promise.all([
          prisma.vsMember.count({ where: { groupId } }),
          starterId ? prisma.vsMember.findUnique({ where: { groupId_userId: { groupId, userId: starterId } }, select: { user: { select: { name: true } } } }) : null,
        ]);
  return { memberCount: count, starterName: starter?.user?.name ?? null };
}
