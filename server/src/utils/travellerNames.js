// An account's name as a traveller's names (2 Jan 2027, the browser test run's finding 5: the
// default map's traveller had the whole "Riley Morgan" as their first name, and /welcome showed it
// so): the first word is the first name, the rest the last name; a one-word name is a first name
// only. The client copies it (client/src/utils/map/travellerNames.js), and a client test compares
// the two. Pure, so tested on its own (tests/travellerNames.test.js).

/** `"  Riley  Anne Morgan "` -> `{ firstName: 'Riley', lastName: 'Anne Morgan' }`; nothing -> both ''. */
export function splitFullName(fullName) {
  const words = typeof fullName === 'string' ? fullName.trim().split(/\s+/).filter(Boolean) : [];
  return { firstName: words[0] ?? '', lastName: words.slice(1).join(' ') };
}
