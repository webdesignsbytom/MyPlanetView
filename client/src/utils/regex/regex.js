// Password policy, the same as the server's (sign-up, reset and change password): 8 to 128
// characters, with an uppercase letter, a number and a special character, and none of
// / \ " '. PASSWORD_RULE is the one wording of it, for hints; passwordProblem (below) says
// which part of it a password breaks, in the same words, as the server's 400 does.
import { tidyEmail } from '../functions/email.js';

export const PASSWORD_REGEX = /^(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s])(?!.*[\\/'"]).{8,128}$/;
export const PASSWORD_MIN_LENGTH = 8;
export const PASSWORD_MAX_LENGTH = 128;
export const PASSWORD_RULE =
  'Use 8 to 128 characters, with an uppercase letter, a number and a special character, and none of / \\ " \'.';

// The four characters the rule bans, and a special character it counts: not a letter, a number,
// _ or a space, nor one of those four (so "Pass/word1" is told it needs one as well)
const PASSWORD_BANNED = /[\\/'"]/;
const PASSWORD_SPECIAL = /[^\w\s\\/'"]/;
const listWords = (words) => (words.length < 2 ? words.join('') : `${words.slice(0, -1).join(', ')} and ${words.at(-1)}`);

/**
 * Which of the rules a password breaks, in PASSWORD_RULE's own words, or null when it meets them
 * all (2 Jan 2027, the browser test run's finding 2: one message for every password mistake
 * didn't say what to fix). The server's 400 says the same (server/src/utils/passwordRules.js
 * passwordProblem, the same function): keep the two in step (tests/unit/utils/regex/regex.test.js
 * compares them). Anything the words don't cover (a line break) gets the whole rule.
 */
export function passwordProblem(password) {
  const value = typeof password === 'string' ? password : '';
  if (value.length >= PASSWORD_MIN_LENGTH && value.length <= PASSWORD_MAX_LENGTH && PASSWORD_REGEX.test(value)) return null;
  if (!value) return `Enter a password. ${PASSWORD_RULE}`;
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
  if (!faults.length) return PASSWORD_RULE;
  return faults.map((fault, i) => `${i ? 'It' : 'Your password'} ${fault}.`).join(' ');
}

// The second copy of a new password (sign-up, reset and the account page's change), each
// mistake in its own words (2 Jan 2027, finding 2: an empty copy and a different one were one
// message with the rule's)
export const PASSWORD_CONFIRM_MISSING = 'Enter the password again to confirm it.';
export const PASSWORD_MISMATCH = 'Passwords do not match. Please re-enter them.';
export const confirmPasswordProblem = (password, confirm) =>
  !confirm ? PASSWORD_CONFIRM_MISSING : confirm !== password ? PASSWORD_MISMATCH : null;

// An email address the server accepts (server/src/utils/sanitize.js, normalizeEmail): one
// local part, one @, a dotted domain, and nothing that would quote or split it in a mail
// header. isValidEmail checks it the way the server does (trimmed, lower-cased).
export const EMAIL_REGEX = /^[^\s@<>()[\]\\,;:"]+@[^\s@<>()[\]\\,;:"]+\.[^\s@<>()[\]\\,;:".]+$/;
export const EMAIL_MAX_LENGTH = 254;

const isControlCharacter = (c) => c.charCodeAt(0) < 32 || c.charCodeAt(0) === 127;

export function isValidEmail(value) {
  const email = tidyEmail(value);
  return (
    email.length > 0 &&
    email.length <= EMAIL_MAX_LENGTH &&
    ![...email].some(isControlCharacter) &&
    EMAIL_REGEX.test(email)
  );
}

// What the server keeps of a name or message (sanitizeText): no tags, no control
// characters other than tabs and line breaks, trimmed. Empty means it would be refused.
export const serverText = (value) =>
  [...String(value ?? '').replace(/<[^>]*>/g, '')]
    .filter((c) => !isControlCharacter(c) || c === '\t' || c === '\n' || c === '\r')
    .join('')
    .trim();
