// The special accounts' rules (seed/data/specialAccounts.js), pure: a password for each seed
// run, and a check that each entry is written as the seed expects. Only the shape is checked:
// the accounts are seeded as written, whatever the site's own limits.
import { randomInt } from 'node:crypto';
import { isValidPassword } from '../../src/utils/passwordRules.js';
import { GRANT_MONTHS, MAX_EXTRA_MAPS, PAID_PLAN_IDS } from '../../src/utils/constants/plans.js';
import { GROUP_TYPES, parseBirthDate } from '../../src/utils/travelValidation.js';
import { ROLES } from '../../src/utils/constants/userConstants.js';

// No letters or digits that are easily confused (0 O o, 1 l I), so it can be read out or typed
const UPPER = 'ABCDEFGHJKLMNPQRSTUVWXYZ';
const LOWER = 'abcdefghijkmnpqrstuvwxyz';
const DIGITS = '23456789';
// Easy to type, none the site refuses (/ \ " '), never a hyphen (24 Dec 2026, the user's wish)
export const SEED_PASSWORD_SPECIALS = '!@#$%&*?';
export const SEED_PASSWORD_LENGTH = 8;

const pick = (chars) => chars[randomInt(chars.length)];

/**
 * A new random password the site's rules accept (utils/passwordRules.js), in the user's format
 * (24 Dec 2026): 8 characters, exactly one uppercase letter and one special character, the rest
 * lowercase letters and numbers, at least one of each, in a random order.
 */
export function seedPassword() {
  const chars = [pick(UPPER), pick(SEED_PASSWORD_SPECIALS), pick(DIGITS), pick(LOWER)];
  while (chars.length < SEED_PASSWORD_LENGTH) chars.push(pick(LOWER + DIGITS));
  for (let i = chars.length - 1; i > 0; i -= 1) {
    const j = randomInt(i + 1);
    [chars[i], chars[j]] = [chars[j], chars[i]];
  }
  const password = chars.join('');
  if (!isValidPassword(password)) throw new Error('A seed password broke the site’s password rules');
  return password;
}

/** A traveller as written: a first name, or `{ name, lastName, birthDate }`. */
export const travellerFields = (traveller) => {
  const t = typeof traveller === 'string' ? { name: traveller } : traveller;
  return { name: t.name.trim(), lastName: t.lastName?.trim() || null, birthDate: t.birthDate ? parseBirthDate(t.birthDate).value : null };
};

const isText = (value) => typeof value === 'string' && value.trim().length > 0;

function travellerProblem(traveller) {
  if (isText(traveller)) return null;
  if (!traveller || !isText(traveller.name)) return 'a traveller needs a name';
  if (traveller.lastName !== undefined && traveller.lastName !== null && typeof traveller.lastName !== 'string') return 'a last name is text';
  if (traveller.birthDate !== undefined && traveller.birthDate !== null && !parseBirthDate(traveller.birthDate).ok) {
    return `${traveller.name}'s birth date isn't a day (YYYY-MM-DD)`;
  }
  return null;
}

function membershipProblem(membership) {
  if (membership === null || membership === undefined) return null;
  const { plan, forLife, months, extraMaps = 0 } = membership;
  if (!PAID_PLAN_IDS.includes(plan)) return `the plan is ${PAID_PLAN_IDS.join(' or ')}`;
  if (forLife === true && months !== undefined) return 'a membership is for life or for some months, not both';
  if (forLife !== true && !(Number.isInteger(months) && months >= GRANT_MONTHS.min)) return 'a membership needs forLife: true or a number of months';
  if (!Number.isInteger(extraMaps) || extraMaps < 0 || extraMaps > MAX_EXTRA_MAPS) return 'extraMaps is a whole number, 0 or more';
  return null;
}

/** What's wrong with an account as written, or null. */
export function specialAccountProblem(account) {
  if (!account || !isText(account.email) || !account.email.includes('@')) return 'an account needs an email address';
  if (!isText(account.name)) return `${account.email} needs a name`;
  if (account.role !== undefined && !Object.values(ROLES).includes(account.role)) {
    return `${account.email}: the role is ${Object.values(ROLES).join(', ')}`;
  }
  const membership = membershipProblem(account.membership);
  if (membership) return `${account.email}: ${membership}`;
  // `maps` left out: just the account, with the one map every sign-up gets, left to set up
  if (account.maps === undefined) return null;
  if (!Array.isArray(account.maps) || !account.maps.length) return `${account.email} needs at least one map`;
  for (const map of account.maps) {
    if (!isText(map?.name)) return `${account.email}: every map needs a name`;
    if (!GROUP_TYPES.includes(map.groupType)) return `${account.email}: "${map.name}" is ${GROUP_TYPES.join(', ')}`;
    if (!Array.isArray(map.travellers) || !map.travellers.length) return `${account.email}: "${map.name}" needs a traveller`;
    for (const traveller of map.travellers) {
      const problem = travellerProblem(traveller);
      if (problem) return `${account.email}: "${map.name}": ${problem}`;
    }
  }
  return null;
}

/**
 * An account's maps found by the names it was set up with, in the order asked. Never by when
 * they were made: maps created one after another can share a millisecond, and then their order
 * is anyone's (the showcase seed failed that way on CI).
 * -> one map for each name; throws when a name has no map
 */
export function mapsNamed(maps, names) {
  return names.map((name) => {
    const map = maps.find((candidate) => candidate.name === name);
    if (!map) throw new Error(`No map named "${name}"`);
    return map;
  });
}
