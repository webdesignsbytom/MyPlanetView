import { createHash } from 'node:crypto';

// A landmark's id, made from its Wikidata item: a version 5 UUID (RFC 9562, SHA-1 of this
// namespace and the item), so the same landmark always gets the same id. The dev seed wipes
// every table and inserts the landmarks again, and with random ids each reseed gave all 1,366
// new ones: a browser still holding the landmark list (kept an hour, places.js) then got 404s
// for every tick (3 Dec 2026). `npm run db:reference` gives new rows this id too, and never
// changes an existing row's (production's photo matches, ticks and stamps point at them).
// Never change the namespace: every landmark would get a new id at the next seed.
const NAMESPACE = Buffer.from('ae44ad53321c41b9ae644c7bedd73272', 'hex');

const WIKIDATA_ITEM = /^Q[1-9]\d*$/;

/** The id of the landmark whose Wikidata item is `wikidataId` ("Q243"). */
export function landmarkIdFor(wikidataId) {
  if (typeof wikidataId !== 'string' || !WIKIDATA_ITEM.test(wikidataId)) {
    throw new Error(`A landmark id needs a Wikidata item such as "Q243" (got ${JSON.stringify(wikidataId)}).`);
  }
  const bytes = createHash('sha1').update(NAMESPACE).update(wikidataId, 'utf8').digest().subarray(0, 16);
  bytes[6] = (bytes[6] & 0x0f) | 0x50; // version 5
  bytes[8] = (bytes[8] & 0x3f) | 0x80; // RFC 9562 variant
  const hex = bytes.toString('hex');
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}
