// Features switched off for now. Their code and their rows in the database stay, so turning
// one back on is this line (and the client's copy, client/src/utils/constants/features.js,
// which a client test keeps the same).

// Monthly photo themes (docs/API.md "Photo themes"; 14 Dec 2026, the user's wish: "turn off the
// monthly theme code completely"). Off: every theme route answers 404 (middleware/photoThemes.js),
// the theme badges aren't listed or awarded (utils/badges.js BADGES), a new friends challenge
// can't count theme photos (utils/challenges.js), a photo's reply has no themes, and the seed
// writes none. Themes and entries already saved stay as they are.
export const PHOTO_THEMES_ON = false;
