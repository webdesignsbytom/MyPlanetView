// The server's landmark list as its seed combines it (server/prisma/seed/landmarks.js): every
// landmark in landmarks.js, then the UNESCO sites in landmarksUnesco.js, each marked isUnesco.
// For the tests that check the client's words, models and examples name real landmarks.
import { LANDMARKS as SEED_LANDMARKS } from '../../../server/prisma/seed/data/landmarks.js';
import { UNESCO_IN_EXISTING, UNESCO_LANDMARKS } from '../../../server/prisma/seed/data/landmarksUnesco.js';

const unescoInExisting = new Set(UNESCO_IN_EXISTING);

const row = ({ countryCode, name, latitude, longitude, matchRadiusM, wikidataId }, isUnesco) => ({
  countryCode,
  name,
  latitude,
  longitude,
  matchRadiusM,
  isUnesco,
  wikidataId,
});

export const LANDMARKS = [
  ...SEED_LANDMARKS.map((landmark) => row(landmark, unescoInExisting.has(landmark.wikidataId))),
  ...UNESCO_LANDMARKS.map((landmark) => row(landmark, true)),
];
