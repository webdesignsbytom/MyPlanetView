// Share codes could be guessed through any /api/shared/:code route, not only by
// opening a link. So a photo request whose code matches no map or trip counts
// against the same lookup limit as opening a link (routes/shared.js); a code that
// exists only uses the looser browsing limit, so a visitor isn't blocked after a
// few photos. A map in the bin, and its trips and slideshows, match nothing (LIVE_MAP).
import { prisma } from '../prisma.js';
import { LIVE_MAP } from '../domain/maps.js';
import { normaliseShareCode } from '../utils/shareCodes.js';

/** True when the code can't be a share code, or no slideshow has it (routes/photoShows.js). */
export async function showCodeMatchesNothing(rawCode) {
  const code = normaliseShareCode(rawCode);
  if (!code) return true;
  return !(await prisma.photoShow.findUnique({ where: { code, map: LIVE_MAP }, select: { id: true } }));
}

/** True when the code can't be a share code, or no map or trip has it. */
export async function shareCodeMatchesNothing(rawCode) {
  const code = normaliseShareCode(rawCode);
  if (!code) return true;
  const map = await prisma.travelMap.findUnique({ where: { shareCode: code, ...LIVE_MAP }, select: { id: true } });
  if (map) return false;
  const trip = await prisma.trip.findUnique({ where: { shareCode: code, map: LIVE_MAP }, select: { id: true } });
  return !trip;
}
