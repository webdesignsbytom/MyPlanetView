// Reference data (countries and landmarks) loaded without wiping anything, so it
// is safe on the production database: rows are created or updated, never deleted.
// Run with `npm run db:reference`. The dev seed (prisma/seed.js) wipes and inserts
// the same data with createMany instead.
// Database
import { prisma } from '../../src/prisma.js';
// Data
import { COUNTRIES } from './data/countries.js';
import { landmarkRows } from './landmarks.js';

export async function upsertCountries() {
  for (const { code, ...fields } of COUNTRIES) {
    await prisma.country.upsert({ where: { code }, update: fields, create: { code, ...fields } });
  }
  return COUNTRIES.length;
}

// Keyed by Wikidata id, so renaming a landmark (a new name and slug) updates its row
// and its photo matches stay with it. A landmark removed from the data stays in the
// table (photo matches may point at it); delete a retired one by hand. A new row gets the
// id made from its Wikidata item, as the seed's; an existing row keeps its id, whatever it
// is (rows loaded before 3 Dec 2026 have random ones, and everything on the map points at
// them). `rows` is for the tests.
export async function upsertLandmarks(rows = landmarkRows()) {
  for (const { id, wikidataId, ...fields } of rows) {
    await prisma.landmark.upsert({ where: { wikidataId }, update: fields, create: { id, wikidataId, ...fields } });
  }
  return rows.length;
}
