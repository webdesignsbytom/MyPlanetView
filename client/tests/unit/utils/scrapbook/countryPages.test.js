// The scrapbook's pages in order, each country's own page first and its landmarks after it
// (src/utils/scrapbook/countryPages.js; 24 Dec 2026, the user's wish: "i can see the country one
// first and then all the french landmark ones would come after that").
// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { countryPageId, scrapbookPages } from '@/utils/scrapbook/countryPages';
import { seenSights, sortSeen } from '@/utils/scrapbook/sights';

const stamp = (landmarkId, name, stampedOn, extra = {}) => ({ landmarkId, name, isUnesco: false, stampedOn, photoCount: 1, ticked: false, photo: null, moments: [], ...extra });

// The passport's order (by first visit, as the API sends it) isn't A to Z, and France's landmarks
// by date aren't A to Z either, so each sort shows
const PASSPORT = {
  pages: [
    {
      countryCode: 'FR',
      status: 'VISITED',
      enteredOn: '2019-04-10',
      stamps: [
        stamp('mont', 'Mont-Saint-Michel', null, { photoCount: 0, ticked: true }),
        stamp('arc', 'Arc de Triomphe', '2020-01-01'),
        stamp('eiffel', 'Eiffel Tower', '2019-04-12'),
      ],
    },
    { countryCode: 'IT', status: 'VISITED', enteredOn: '2016-08-01T00:00:00.000Z', stamps: [stamp('colosseum', 'Colosseum', '2016-08-01')] },
    { countryCode: 'DE', status: 'LIVED', enteredOn: null, stamps: [] },
    { countryCode: 'AT', status: 'VISITED', enteredOn: '2021-05-05', stamps: [stamp('schonbrunn', 'Schönbrunn Palace', '2021-05-05')] },
  ],
};

const countriesOf = (pages) => pages.filter((page) => page.kind === 'country').map((page) => page.countryCode);
// Each page as "FR" (a country's) or "FR:eiffel" (a landmark's, after its country)
const shape = (pages) => pages.map((page) => (page.kind === 'country' ? page.countryCode : `${page.countryCode}:${page.id}`));

describe('countryPageId', () => {
  it('names a country’s page apart from any landmark’s', () => {
    expect(countryPageId('FR')).toBe('country:FR');
    expect(countryPageId('XE')).toBe('country:XE');
  });
});

describe('scrapbookPages', () => {
  it('gives each passport page a country page of its own, followed by the landmarks seen there', () => {
    expect(shape(scrapbookPages(PASSPORT, 'date'))).toEqual(['FR', 'FR:eiffel', 'FR:arc', 'FR:mont', 'IT', 'IT:colosseum', 'DE', 'AT', 'AT:schonbrunn']);
  });

  it('keeps the passport’s order of countries by date, and puts them A to Z by name or country', () => {
    expect(countriesOf(scrapbookPages(PASSPORT, 'date'))).toEqual(['FR', 'IT', 'DE', 'AT']);
    expect(countriesOf(scrapbookPages(PASSPORT))).toEqual(['FR', 'IT', 'DE', 'AT']);
    // Austria, France, Germany, Italy
    expect(countriesOf(scrapbookPages(PASSPORT, 'name'))).toEqual(['AT', 'FR', 'DE', 'IT']);
    expect(countriesOf(scrapbookPages(PASSPORT, 'country'))).toEqual(['AT', 'FR', 'DE', 'IT']);
  });

  it('orders each country’s landmarks as the sort orders the sights seen', () => {
    for (const by of ['date', 'name', 'country']) {
      const pages = scrapbookPages(PASSPORT, by);
      const sorted = sortSeen(seenSights(PASSPORT), by);
      for (const country of pages.filter((page) => page.kind === 'country')) {
        const expected = sorted.filter((sight) => sight.countryCode === country.countryCode).map((sight) => sight.landmarkId);
        expect(country.sights.map((sight) => sight.landmarkId), `${by} ${country.countryCode}`).toEqual(expected);
      }
    }
    // By date the oldest first and the undated last; by name A to Z
    expect(scrapbookPages(PASSPORT, 'date')[0].sights.map((sight) => sight.id)).toEqual(['eiffel', 'arc', 'mont']);
    expect(scrapbookPages(PASSPORT, 'name').find((page) => page.id === 'country:FR').sights.map((sight) => sight.id)).toEqual(['arc', 'eiffel', 'mont']);
    expect(scrapbookPages(PASSPORT, 'country').find((page) => page.id === 'country:FR').sights.map((sight) => sight.id)).toEqual(['eiffel', 'arc', 'mont']);
  });

  it('makes a country’s page with its id, name, first visit, status and landmarks', () => {
    const [france] = scrapbookPages(PASSPORT, 'date');
    expect(france).toMatchObject({ kind: 'country', id: 'country:FR', name: 'France', countryCode: 'FR', enteredOn: '2019-04-10', status: 'VISITED' });
    expect(france.sights).toHaveLength(3);
    const italy = scrapbookPages(PASSPORT, 'date').find((page) => page.id === 'country:IT');
    expect(italy.enteredOn).toBe('2016-08-01T00:00:00.000Z');
  });

  it('makes a landmark’s page the sight seen, as a sight with its landmark’s id, and the same one its country lists', () => {
    const pages = scrapbookPages(PASSPORT, 'date');
    const eiffel = pages[1];
    expect(eiffel).toMatchObject({ kind: 'sight', id: 'eiffel', landmarkId: 'eiffel', name: 'Eiffel Tower', countryCode: 'FR', stampedOn: '2019-04-12', photoCount: 1 });
    expect(pages[0].sights[0]).toBe(eiffel);
  });

  it('still gives a country with no stamps a page, with no landmarks', () => {
    const pages = scrapbookPages(PASSPORT, 'date');
    const at = pages.findIndex((page) => page.id === 'country:DE');
    expect(pages[at]).toMatchObject({ kind: 'country', name: 'Germany', status: 'LIVED', enteredOn: null, sights: [] });
    // The next page is the next country's
    expect(pages[at + 1].id).toBe('country:AT');
  });

  it('fills what a passport page leaves out with null', () => {
    const [page] = scrapbookPages({ pages: [{ countryCode: 'JP' }] }, 'date');
    expect(page).toEqual({ kind: 'country', id: 'country:JP', name: 'Japan', countryCode: 'JP', enteredOn: null, status: null, sights: [] });
  });

  it('lists a landmark under the first country it’s stamped in only, as the passport does', () => {
    const twice = { pages: [...PASSPORT.pages, { countryCode: 'XE', status: 'VISITED', enteredOn: '2022-01-01', stamps: [stamp('eiffel', 'Eiffel Tower', '2019-04-12')] }] };
    const pages = scrapbookPages(twice, 'date');
    expect(pages.filter((page) => page.id === 'eiffel')).toHaveLength(1);
    expect(pages.find((page) => page.id === 'country:XE').sights).toEqual([]);
  });

  it('is empty with no passport or no pages, and leaves the passport as it was', () => {
    expect(scrapbookPages(null, 'date')).toEqual([]);
    expect(scrapbookPages(undefined)).toEqual([]);
    expect(scrapbookPages({ pages: [] }, 'name')).toEqual([]);
    const before = PASSPORT.pages.map((page) => page.countryCode);
    scrapbookPages(PASSPORT, 'name');
    expect(PASSPORT.pages.map((page) => page.countryCode)).toEqual(before);
  });
});
