// The photo scan's words (job 17): counts and each country's line.
import { formatDay, formatDayRange } from '@/utils/functions/dates';

/** "1 photo", "2,140 photos" */
export const count = (n, one, many = `${one}s`) => `${Number(n).toLocaleString('en-GB')} ${n === 1 ? one : many}`;

/** A country found: "48 photos, 12 Mar 2015 – 2 Apr 2019" (or "no dates"). */
export const countryLine = (row) => `${count(row.count, 'photo')}, ${row.firstDay ? formatDayRange(row.firstDay, row.lastDay) : 'no dates'}`;

/** Names in a sentence: "Italy", "Italy and Peru", "Portugal, Italy and Peru". */
export function andList(names) {
  if (names.length <= 1) return names[0] ?? '';
  return `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`;
}

/** Step 2 with nothing new: "Italy is on your map already." / "Portugal, United States and Italy are all on your map already." */
export const allOnMapWords = (rows) =>
  rows.length === 1 ? `${rows[0].name} is on your map already.` : `${andList(rows.map((row) => row.name))} are all on your map already.`;

/** The countries on the map whose photos are older than its first visit, and the button that moves it back. */
export function earlierWords(rows) {
  if (rows.length === 1) {
    const [row] = rows;
    return {
      text: `Your photos show you were in ${row.name} on ${formatDay(row.firstDay)}, earlier than the first visit your map has.`,
      button: `Make ${formatDay(row.firstDay)} its first visit`,
    };
  }
  return {
    text: `Your photos show you were in ${andList(rows.map((row) => row.name))} earlier than the first visits your map has.`,
    button: 'Use the dates from your photos',
  };
}

/** A country's photos uploaded, for the preview: "3 photos uploaded" */
export const sentLine = (n) => `${count(n, 'photo')} uploaded`;

/** "Your photos" done, on its header: "12 photos read: 8 with a place, 4 with no location" */
export function scanSummary(result) {
  const parts = [`${count(result.found.length, 'photo')} with a place`];
  if (result.noLocation) parts.push(`${result.noLocation.toLocaleString('en-GB')} with no location`);
  return `${count(result.total, 'photo')} read: ${parts.join(', ')}`;
}

/** "Photos with no location" done: "2 of 4 photos given a country" */
export const unplacedSummary = (given, total) => (given ? `${given.toLocaleString('en-GB')} of ${count(total, 'photo')} given a country` : 'None given a country');

/** "Upload their photos" done: "9 photos uploaded", "1 photo uploaded, 3 left out" */
export function uploadSummary(progress) {
  const parts = [sentLine(progress.sent)];
  if (progress.full) parts.push(`${progress.full.toLocaleString('en-GB')} left out`);
  if (progress.failed) parts.push(`${progress.failed.toLocaleString('en-GB')} couldn’t be uploaded`);
  return parts.join(', ');
}

/** A folder of photos with no location: its path ("travel/bali"), or the photos chosen one by one. */
export const folderName = (folder) => folder || 'The photos you chose';

/** "Add 12 countries to my map" (21 Dec 2026, the user's wish: it was "Colour in 12 countries") */
export const addCountriesLabel = (n) => `Add ${count(n, 'country', 'countries')} to my map`;

/** What adding them did: "12 countries added to your map, 3 given their first visit from your photos." */
export function savedWords({ added, dated }) {
  const parts = [added ? `${count(added, 'country', 'countries')} added to your map` : 'They were all on your map already'];
  if (dated) parts.push(`${count(dated, 'country', 'countries')} given ${dated === 1 ? 'its' : 'their'} first visit from your photos`);
  return `${parts.join(', ')}.`;
}

/**
 * What uploading a country's photos would do: "30 to upload, 12 on the map already, 6 HEIC
 * (save them as JPEGs first), 18 over the plan's 30 a country".
 */
export function planLine(row) {
  const parts = [row.send.length ? `${count(row.send.length, 'photo')} to upload` : 'nothing to upload'];
  if (row.already) parts.push(`${row.already.toLocaleString('en-GB')} on the map already`);
  if (row.notUploadable) parts.push(`${row.notUploadable.toLocaleString('en-GB')} HEIC (save ${row.notUploadable === 1 ? 'it as a JPEG' : 'them as JPEGs'} first)`);
  if (row.overCap) parts.push(`${row.overCap.toLocaleString('en-GB')} over the plan’s ${row.cap.toLocaleString('en-GB')} a country`);
  return parts.join(', ');
}
