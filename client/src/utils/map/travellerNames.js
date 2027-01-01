// Names read as a sentence: "Sarah", "Sarah and Tom", "Sarah, Tom and Lily"
export function joinNames(names) {
  if (names.length <= 1) return names[0] || '';
  return `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`;
}

// An account's name as a traveller's names (2 Jan 2027, the browser test run's finding 5: /welcome
// put the whole "Riley Morgan" in "First name"): the first word is the first name, the rest the
// last name; a one-word name is a first name only. The server's copy is
// server/src/utils/travellerNames.js (the default map's traveller at sign-up); a test compares them.

/** `"  Riley  Anne Morgan "` -> `{ firstName: 'Riley', lastName: 'Anne Morgan' }`; nothing -> both ''. */
export function splitFullName(fullName) {
  const words = typeof fullName === 'string' ? fullName.trim().split(/\s+/).filter(Boolean) : [];
  return { firstName: words[0] ?? '', lastName: words.slice(1).join(' ') };
}
