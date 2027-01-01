// A change (a PATCH) that names none of the fields its route changes is refused, rather than
// answered "done" with nothing changed (26 Dec 2026, the test audit: tests/integration/
// junkInput.test.js found a list, a form or unknown keys taken as a change to a trip, a photo
// or a map). Each route lists every field it reads; a new field goes on its list too.

/** Whether `body` is a plain object naming at least one of `fields` with a value. */
export const namesAnyField = (body, fields) =>
  body !== null &&
  typeof body === 'object' &&
  !Array.isArray(body) &&
  fields.some((field) => Object.hasOwn(body, field) && body[field] !== undefined);

/**
 * Whether a text field's value can be taken: left out, null (take it away), text or a number.
 * An object, a list or true/false is refused rather than read as "no text", which would wipe
 * what was there (sanitizeText reads them as null).
 */
export const isTextValue = (value) =>
  value === undefined || value === null || typeof value === 'string' || (typeof value === 'number' && Number.isFinite(value));
