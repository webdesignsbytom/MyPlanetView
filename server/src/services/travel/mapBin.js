// The bin for deleted maps (docs/API.md "Deleting a map"; utils/mapBin.js): telling the co-owners a
// map went in, and the daily clean-up that deletes maps past their days there.
import { findExpiredBinnedMapIds, findMapCoOwnerContacts, findUserContact } from '../../domain/mapBin.js';
import { MAP_BIN_DAYS, binCutoff, binPurgeAt } from '../../utils/mapBin.js';
import { cleanDisplayName } from '../../utils/displayName.js';
import { BusinessName, BusinessSiteUrl, BusinessUrl, LogoUrl, MapBinUrl } from '../../utils/constants/siteConstants.js';
import { sendUserEmail } from '../email/emailHandler.js';
import { deleteMapWithFiles } from './maps.js';
import { formatDay } from '../../utils/dates.js';
import { plural } from '../../utils/plural.js';

// "13 January 2027"
const dayWords = (date) => formatDay(date, { month: 'long' });

// The subject is fixed: names (anyone's to choose) stay in the escaped body, as in the share email
const SUBJECT = `${BusinessName}: a map you share was deleted`;

async function sendTo(contacts, context) {
  let sent = 0;
  for (const contact of contacts) {
    if (!contact?.email || contact.isActive === false || contact.emailVerified !== true) continue;
    try {
      await sendUserEmail(contact.email, SUBJECT, 'mapBinnedEmail', { title: SUBJECT, ...context });
      sent += 1;
    } catch (err) {
      console.error('[map-bin] email not sent:', err?.message);
    }
  }
  return sent;
}

const emailContext = ({ mapName, ownerName, deletedAt, isAccount }) => ({
  mapName,
  ownerName: cleanDisplayName(ownerName) || 'The owner',
  purgeDay: dayWords(binPurgeAt(deletedAt)),
  days: MAP_BIN_DAYS,
  isAccount,
  actionUrl: MapBinUrl,
  businessName: BusinessName,
  businessUrl: BusinessUrl,
  businessSiteUrl: BusinessSiteUrl,
  logoUrl: LogoUrl,
  year: new Date().getFullYear(),
});

/**
 * The owner deleted a map: each co-owner (an active account with a verified address) is told it's
 * kept MAP_BIN_DAYS, and that "Keep the map" in Your maps makes it theirs (14 Dec 2026, the user:
 * "i like your idea about emailing the co owner on deletion"). -> how many were sent
 */
export async function emailCoOwnersOfBinnedMap({ mapId, mapName, ownerName, deletedAt }) {
  return sendTo(
    (await findMapCoOwnerContacts(mapId)).map((m) => m.user),
    emailContext({ mapName, ownerName, deletedAt, isAccount: false }),
  );
}

/**
 * The owner deleted their account and asked for a co-owned map to go with it: it was handed to the
 * co-owner (`keeperId`) still in the bin, and they're told to restore it. -> how many were sent
 */
export async function emailKeeperOfBinnedMap({ keeperId, mapName, ownerName, deletedAt }) {
  return sendTo([await findUserContact(keeperId)], emailContext({ mapName, ownerName, deletedAt, isAccount: true }));
}

/**
 * The daily clean-up: delete the maps past their days in the bin, with their files
 * (deleteMapWithFiles), oldest first, until `budgetMs` is spent; the rest wait for the next run.
 * A map that fails is left for the next run, and the run then throws, so the clean-up reports it.
 * -> `{ count }`, the maps deleted
 */
export async function purgeExpiredMapBin({ now = new Date(), budgetMs = 15000 } = {}) {
  const deadline = Date.now() + budgetMs;
  let count = 0;
  let failed = 0;
  for (const mapId of await findExpiredBinnedMapIds(binCutoff(now))) {
    if (deadline - Date.now() < 1000) break;
    try {
      await deleteMapWithFiles(mapId);
      count += 1;
    } catch (err) {
      failed += 1;
      console.error('[map-bin] a deleted map could not be removed:', err?.message);
    }
  }
  if (failed) throw new Error(`${plural(failed, 'deleted map')} could not be removed (${count} were)`);
  return { count };
}
