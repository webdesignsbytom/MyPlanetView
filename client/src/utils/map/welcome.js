// The welcome (components/map/WelcomeDialog.jsx; 19 Dec 2026, the user's wish: "a welcome panel
// that shows up after the map loads for the first time for new people"): when the map shows it.

import { QUICK_FILL_SHOWN_KEY } from './quickFill.js';

// Once a visit (the account's setting `welcomeShown` keeps it to once for good); the e2e
// fixtures set it so tests start as if it had shown
export const WELCOME_SHOWN_KEY = 'mpv:welcomeShown';

/**
 * Forgets that the welcome and "Where have you been?" showed this visit, on signing out or into
 * another account (AuthProvider; 2 Jan 2027, the user's wish: every account's first visit to the
 * map greets it): they were the last account's, so the next one's first visit shows them too.
 * Kept out of the sign-in code's way: no other imports.
 */
export function forgetFirstVisitDialogs() {
  try {
    sessionStorage.removeItem(WELCOME_SHOWN_KEY);
    sessionStorage.removeItem(QUICK_FILL_SHOWN_KEY);
  } catch {
    // Storage blocked: nothing kept to forget
  }
}

/**
 * Whether the map greets the viewer: signed in, off a share link, on an account it hasn't greeted
 * yet (`welcomeShown`) and new to the map, which an account the map has already asked "Where have
 * you been?" (`countriesAsked`) isn't: those opened their map before the welcome was made.
 */
export function welcomeDue({ signedIn, shareCode, settings }) {
  return Boolean(signedIn) && !shareCode && settings?.welcomeShown !== true && settings?.countriesAsked !== true;
}
