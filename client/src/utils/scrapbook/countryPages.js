// The scrapbook's pages in order, a country's own page first (24 Dec 2026, the user's wishes: "we
// have page for each country", then of the cards: "we need a special one for country. so i can
// see the country one first and then all the french landmark ones would come after that"). Pure.
// Utils
import { countryName } from '@/utils/map/countries';
import { seenSights, sortSeen } from './sights';

const byName = new Intl.Collator('en', { sensitivity: 'base' });

/** A country's page's id, apart from any landmark's. */
export const countryPageId = (countryCode) => `country:${countryCode}`;

/**
 * The scrapbook's pages: each country (or special place) on the map's passport (docs/API.md
 * "Passport": every place been to or lived in, and any with a stamp) as a page of its own, then
 * the landmarks seen there. Sorted `date` (the default), the countries go in the passport's
 * order (by first visit) and their landmarks by the day first seen; by `name`, both A to Z; by
 * `country`, the countries A to Z and their landmarks by date. Each is
 * `{ kind: 'country', id, name, countryCode, enteredOn, status, sights }` (`sights` its landmarks,
 * in the order shown) or a sight (utils/scrapbook/sights.js seenSights) with
 * `{ kind: 'sight', id }` (`id` its landmark's).
 */
export function scrapbookPages(passport, by) {
  const sights = sortSeen(seenSights(passport), by);
  const sightsByCountry = new Map();
  for (const sight of sights) {
    const list = sightsByCountry.get(sight.countryCode) || [];
    list.push({ ...sight, kind: 'sight', id: sight.landmarkId });
    sightsByCountry.set(sight.countryCode, list);
  }
  const countries = [...(passport?.pages || [])];
  if (by === 'name' || by === 'country') {
    countries.sort((a, b) => byName.compare(countryName(a.countryCode), countryName(b.countryCode)));
  }
  const pages = [];
  for (const page of countries) {
    const own = sightsByCountry.get(page.countryCode) || [];
    pages.push({
      kind: 'country',
      id: countryPageId(page.countryCode),
      name: countryName(page.countryCode),
      countryCode: page.countryCode,
      enteredOn: page.enteredOn || null,
      status: page.status || null,
      sights: own,
    });
    pages.push(...own);
  }
  return pages;
}
