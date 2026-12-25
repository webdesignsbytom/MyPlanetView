// An email address as typed, trimmed and lower-cased (the client's utils/functions/email.js is
// the same; a test compares them). It never checks the address: normalizeEmail
// (utils/sanitize.js) does, and refuses anything that isn't one plain address.
export const tidyEmail = (value) => String(value ?? '').trim().toLowerCase();
