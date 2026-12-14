// Features switched off for now: a copy of the server's src/utils/constants/features.js (a test
// keeps the two the same; change both together). Their code stays, so turning one back on is
// this line and the server's.

// Monthly photo themes (docs/API.md "Photo themes"; 14 Dec 2026, the user's wish: "turn off the
// monthly theme code completely"). Off: no theme card in the badges and goals panel, no themes
// in the photo viewer, nothing loaded for them behind the map's loading screen, no admin page or
// links to it, and no "Photos in the monthly themes" for a new challenge. The mock answers no
// theme route, as the server answers 404.
export const PHOTO_THEMES_ON = false;
