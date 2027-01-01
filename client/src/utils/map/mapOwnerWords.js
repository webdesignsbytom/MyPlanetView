// Whose travels a map shows, in the words that speak of them as the reader's own (2 Jan 2027, the
// browser test run's finding 38: on Riley's map a viewer read "Your 2026 in travel is ready", and
// a share link's visitors "Play my world"). Only a visitor reads the owner's name there: a viewer on
// someone else's map, or anyone through a share link, signed in or out. The owner, co-owners and
// editors are part of the map, so it stays "your" for them (the user, 2 Jan 2027: "editors are
// part of the map so get everything only visitors get stuff hidden and text changed").
import { splitFullName } from './travellerNames';

/**
 * `whose`, for the words below: null for the map's own people (they say "your"); for a visitor
 * the owner's first name (the first word of their account's name, as splitFullName takes it), or
 * '' when the map has no owner's name (they say "this map’s").
 */
export function mapWhose({ visitor = false, ownerName = null } = {}) {
  if (!visitor) return null;
  return splitFullName(ownerName).firstName;
}

/** "Your", "Riley’s" or "This map’s"; `lower`: in the middle of a sentence ("your", "this map’s"). */
export function yoursOr(whose, { lower = false } = {}) {
  if (whose) return `${whose}’s`;
  const word = whose === null || whose === undefined ? 'Your' : 'This map’s';
  return lower ? `${word.charAt(0).toLowerCase()}${word.slice(1)}` : word;
}

/** "my", "Riley’s" or "this map’s": where the map's own people speak as themselves ("Play my world"). */
export function myOr(whose) {
  return whose === null || whose === undefined ? 'my' : yoursOr(whose, { lower: true });
}
