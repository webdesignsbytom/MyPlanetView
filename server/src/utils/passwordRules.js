// The password rules, the same as the client's (client/src/utils/regex/regex.js):
// 8 characters or more, an uppercase letter, a number and a special character, and
// none of / \ " '. better-auth also gets the lengths (auth.js), and a hooks.before
// there runs this on sign-up, reset-password and change-password.

export const PASSWORD_MIN_LENGTH = 8;
// better-auth's default maximum, set explicitly
export const PASSWORD_MAX_LENGTH = 128;

// Same pattern as the client's PASSWORD_REGEX; keep the two in step
export const PASSWORD_REGEX = /^(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s])(?!.*[\\/'"]).{8,}$/;

export const PASSWORD_RULES_MESSAGE =
  'Use 8 to 128 characters, with an uppercase letter, a number and a special character, and none of / \\ " \'.';

/** True when the password meets the rules. */
export const isValidPassword = (password) =>
  typeof password === 'string' &&
  password.length >= PASSWORD_MIN_LENGTH &&
  password.length <= PASSWORD_MAX_LENGTH &&
  PASSWORD_REGEX.test(password);

// The four characters the rule bans, and a special character it counts: not a letter, a number,
// _ or a space, nor one of those four (so "Pass/word1" is told it needs one as well)
const PASSWORD_BANNED = /[\\/'"]/;
const PASSWORD_SPECIAL = /[^\w\s\\/'"]/;
const listWords = (words) => (words.length < 2 ? words.join('') : `${words.slice(0, -1).join(', ')} and ${words.at(-1)}`);

/**
 * Which of the rules a password breaks, in PASSWORD_RULES_MESSAGE's own words, or null when it
 * meets them all: the 400 auth.js sends (2 Jan 2027, the browser test run's finding 2: one
 * message for every password mistake didn't say what to fix). The client's passwordProblem
 * (client/src/utils/regex/regex.js) is the same function and its test compares the two: keep
 * them in step. Anything the words don't cover (a line break) gets the whole rule.
 */
export function passwordProblem(password) {
  const value = typeof password === 'string' ? password : '';
  if (isValidPassword(value)) return null;
  if (!value) return `Enter a password. ${PASSWORD_RULES_MESSAGE}`;
  const lengths = `use ${PASSWORD_MIN_LENGTH} to ${PASSWORD_MAX_LENGTH} characters`;
  const needs = [
    !/[A-Z]/.test(value) && 'an uppercase letter',
    !/\d/.test(value) && 'a number',
    !PASSWORD_SPECIAL.test(value) && 'a special character',
  ].filter(Boolean);
  const faults = [
    value.length < PASSWORD_MIN_LENGTH && `is too short: ${lengths}`,
    value.length > PASSWORD_MAX_LENGTH && `is too long: ${lengths}`,
    needs.length > 0 && `needs ${listWords(needs)}`,
    PASSWORD_BANNED.test(value) && 'can’t use / \\ " or \'',
  ].filter(Boolean);
  if (!faults.length) return PASSWORD_RULES_MESSAGE;
  return faults.map((fault, i) => `${i ? 'It' : 'Your password'} ${fault}.`).join(' ');
}
