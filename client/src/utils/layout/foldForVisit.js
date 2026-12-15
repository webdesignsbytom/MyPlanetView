// A section folded away by the arrow on its heading, kept for the rest of the visit, so every
// country ticket opens it the same way (sessionStorage; a country ticket's Moments, 23 Nov 2026,
// and Album, 15 Dec 2026, the user's wishes). Read as the ticket first draws: it only ever draws
// in the browser (the map is never pre-rendered), and reading it in an effect would show the
// section for a frame first.

/** Whether the section under `key` was folded away this visit. */
export function closedForVisit(key) {
  try {
    return sessionStorage.getItem(key) === '1';
  } catch {
    return false;
  }
}

/** Keeps the section under `key` open or folded for the rest of the visit. */
export function rememberFold(key, open) {
  try {
    if (open) sessionStorage.removeItem(key);
    else sessionStorage.setItem(key, '1');
  } catch {
    // Storage blocked: it stays as chosen on this ticket
  }
}
