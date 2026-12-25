// An email address as typed, trimmed and lower-cased, the way the server keeps it
// (server/src/utils/email.js; a test keeps the two the same). It never checks the address:
// isValidEmail (utils/regex/regex.js) does.
export const tidyEmail = (value) => String(value ?? '').trim().toLowerCase();
