// Constants
import { CompanyName } from '@/utils/constants/constants';
// Utils
import { listNames } from '@/utils/moments/peopleMet';
import { fullName } from './travellerDetails';

// More travellers than this and the request names none of them
export const BEARERS_NAMED_MAX = 4;

/**
 * Who the bearer's request names: a lone traveller by their whole name ("Maya Lindqvist"), two
 * to four by their first names ("Alex, Charlie and Nora"), and anyone else as "everyone named
 * in this passport" (a big family, or a map with nobody on it yet).
 */
export function bearerNames(travellers = []) {
  const people = travellers.filter((traveller) => fullName(traveller));
  if (people.length === 1) return fullName(people[0]);
  if (people.length >= 2 && people.length <= BEARERS_NAMED_MAX) return listNames(people.map((traveller) => traveller.name.trim()));
  return 'everyone named in this passport';
}

/**
 * The bearer's request (17 Dec 2026, the user's pick from the ideas for the passport's empty
 * page): a real passport's formal request inside its front, in our own playful words, never a
 * government's. Every traveller on the map is a bearer, as the book is theirs together.
 * Set line by line as a printed page sets it (`{ before, names?, after }`: `names` is the
 * part written in by hand); `bearerRequest` is the whole sentence.
 */
export const bearerRequestLines = (travellers = []) => [
  { before: CompanyName },
  { before: 'requests all those' },
  { before: 'whom it may concern' },
  { before: 'to let ', names: bearerNames(travellers) },
  { before: 'wander freely,' },
  { before: 'take far too many photos' },
  { before: 'and come home with stories.' },
];

export const bearerRequest = (travellers = []) =>
  bearerRequestLines(travellers)
    .map((line) => `${line.before}${line.names ?? ''}${line.after ?? ''}`)
    .join(' ');

/**
 * The book's own made-up document number, printed by the request as a real passport numbers
 * that page: nine digits, the same for the map every time (from its id), nothing to do with
 * any real document or code.
 */
export function bookSerial(id) {
  let hash = 2166136261;
  for (const char of `book:${id}`) {
    hash ^= char.charCodeAt(0);
    hash = Math.imul(hash, 16777619) >>> 0;
  }
  return String(hash % 1000000000).padStart(9, '0');
}
