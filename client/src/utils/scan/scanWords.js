// The photo scan's words (job 17): counts and each country's line.
import { formatDayRange } from '@/utils/functions/dates';

/** "1 photo", "2,140 photos" */
export const count = (n, one, many = `${one}s`) => `${Number(n).toLocaleString('en-GB')} ${n === 1 ? one : many}`;

/** A country found: "48 photos, 12 Mar 2015 – 2 Apr 2019" (or "no dates"). */
export const countryLine = (row) => `${count(row.count, 'photo')}, ${row.firstDay ? formatDayRange(row.firstDay, row.lastDay) : 'no dates'}`;

/** "Colour in 12 countries" */
export const colourInLabel = (n) => `Colour in ${count(n, 'country', 'countries')}`;

/** What colouring in did: "12 countries coloured in, 3 given an earlier first visit." */
export function savedWords({ added, dated }) {
  const parts = [added ? `${count(added, 'country', 'countries')} coloured in` : 'They were all on your map already'];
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
