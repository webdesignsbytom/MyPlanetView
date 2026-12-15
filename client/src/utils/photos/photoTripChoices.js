// The trips a batch of photos about to be uploaded was taken on (15 Dec 2026, the user's wish:
// photos taken during a trip come with "Add to <trip>" already ticked). Each photo's date is
// read in the browser, as the upload reads it anyway (utils/photos/readPhotoMeta.js); its place
// only where two of the map's trips cover its day (the lookup loads then). The rules are
// utils/trips/photoTrips.js.
import { runWithConcurrencyLimit } from '@/utils/functions/runWithConcurrencyLimit';
import { readPhotoMeta } from './readPhotoMeta';
import { isVideoFile } from './videoFile';
import { placeAt, takenDay } from '@/utils/scan/photoScan';
import { groupByTrip, tripsCovering } from '@/utils/trips/photoTrips';

const READ_AT_ONCE = 6;

/**
 * Read `files` (photos; a video has no date to read and goes on no trip) and group them by the
 * map's own `trips` their days fall in. `readMeta` and `place` are readPhotoMeta and placeAt
 * unless a test gives its own. -> `{ groups: [{ trip, items }], none }`, `items` and `none`
 * the files.
 */
export async function photoTripChoices(files, trips, { today = null, readMeta = readPhotoMeta, place = placeAt } = {}) {
  const all = [...(files || [])];
  const read = await runWithConcurrencyLimit(READ_AT_ONCE, all, async (file) => {
    if (isVideoFile(file)) return { file, day: null, place: null };
    const meta = await readMeta(file);
    const day = takenDay(meta.takenAt);
    const covering = tripsCovering(day, trips, { today });
    // Its place only decides between trips covering the same day: the lookup isn't loaded
    // for the rest
    if (covering.length < 2 || meta.latitude == null || meta.longitude == null) return { file, day, place: null };
    const where = await place(meta.latitude, meta.longitude);
    const codes = [where.nation, where.country].filter(Boolean);
    const code = codes.find((c) => covering.some((trip) => (trip.countryCodes || []).includes(c))) ?? where.country ?? null;
    return { file, day, place: code };
  });
  const { groups, none } = groupByTrip(read, trips, { today });
  return { groups: groups.map((group) => ({ trip: group.trip, items: group.items.map((item) => item.file) })), none: none.map((item) => item.file) };
}
