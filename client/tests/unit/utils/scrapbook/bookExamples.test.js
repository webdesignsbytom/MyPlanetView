// The book picker's made-up pages (src/utils/scrapbook/bookExamples.js; 24 Dec 2026, the user's
// wish: "showing them some hard coded examples of filled out pages").
import { describe, expect, it } from 'vitest';
import { BOOK_EXAMPLES, bookExample } from '@/utils/scrapbook/bookExamples';
import { SCRAPBOOK_DESIGNS } from '@/utils/scrapbook/scrapbookDesigns';
import { postersFor } from '@/utils/map/posterData';
import { LANDMARKS } from '@/dev/mock/data/landmarks';

const slugify = (name) =>
  name
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');
// The landmarks reply's rows, as the API gives them (id, slug, wikidataId)
const ROWS = LANDMARKS.map((l) => ({ ...l, id: `lm-${slugify(l.name)}`, slug: slugify(l.name) }));
// The photos' credits, as utils/map/landmarkPhotos.js has them, for two of Italy's
const PHOTOS = {
  LICENCES: [['CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0']],
  LANDMARK_PHOTOS: { colosseum: [640, 427, 'A. Photographer', 0, 'Colosseum.jpg'], 'amalfi-coast': [640, 480, 'B. Photographer', 0, 'Amalfi.jpg'] },
};

describe('BOOK_EXAMPLES', () => {
  it('has a page for every book, each a different country with its travel poster', () => {
    expect(Object.keys(BOOK_EXAMPLES).sort()).toEqual(SCRAPBOOK_DESIGNS.map((d) => d.id).sort());
    const codes = Object.values(BOOK_EXAMPLES).map((e) => e.countryCode);
    expect(new Set(codes).size).toBe(codes.length);
    for (const code of codes) expect(postersFor(code).length).toBeGreaterThan(0);
  });

  it('names only landmarks in the seed, each in its page’s country, six to a page', () => {
    const byWikidata = new Map(LANDMARKS.map((l) => [l.wikidataId, l]));
    for (const example of Object.values(BOOK_EXAMPLES)) {
      expect(example.landmarks).toHaveLength(6);
      for (const [wikidataId, day] of example.landmarks) {
        expect(byWikidata.get(wikidataId)?.countryCode).toBe(example.countryCode);
        expect(day).toMatch(/^\d{4}-\d{2}-\d{2}$/);
      }
      expect(example.note.length).toBeGreaterThan(0);
    }
  });
});

describe('bookExample', () => {
  it('makes a country page with its landmarks as sights, and the photos it has', () => {
    const { page, photos, note } = bookExample('collage', ROWS, PHOTOS);
    expect(page).toMatchObject({ kind: 'country', id: 'country:IT', name: 'Italy', countryCode: 'IT', enteredOn: '2019-04-12', status: 'VISITED' });
    expect(page.sights.map((s) => s.name)).toEqual(['Colosseum', 'Appian Way', 'Amalfi Coast', 'City of Verona', 'Assisi', 'Aeolian Islands']);
    expect(page.sights[0]).toMatchObject({ kind: 'sight', id: 'lm-colosseum', landmarkId: 'lm-colosseum', countryCode: 'IT', stampedOn: '2019-04-12', isUnesco: false });
    // Only the two with a photo, in the page's order
    expect(photos.map((p) => p.id)).toEqual(['lm-colosseum', 'lm-amalfi-coast']);
    expect(photos[0].avif).toMatch(/landmarkPhotos\/colosseum-640\.avif$/);
    expect(photos[0].webp).toMatch(/landmarkPhotos\/colosseum-640\.webp$/);
    expect(note).toBe(BOOK_EXAMPLES.collage.note);
  });

  // 25 Dec 2026, the user's wish: "dont the landmark stamps have a photo in the center like they
  // do on the passport page"
  it('gives each stamp its landmark’s photo in its middle, as the passport’s, and none to those without', () => {
    const { page } = bookExample('collage', ROWS, PHOTOS);
    const bySight = Object.fromEntries(page.sights.map((s) => [s.landmarkId, s.photo]));
    expect(bySight['lm-colosseum'].thumbUrl).toMatch(/landmarkPhotos\/colosseum-640\.webp$/);
    expect(bySight['lm-amalfi-coast'].thumbUrl).toMatch(/landmarkPhotos\/amalfi-coast-640\.webp$/);
    expect(bySight['lm-assisi']).toBeNull();
    // None till the photos' credits come
    expect(bookExample('collage', ROWS, null).page.sights.every((s) => s.photo === null)).toBe(true);
  });

  it('leaves out landmarks not loaded yet, and photos till their credits come', () => {
    expect(bookExample('journal', [], null).page.sights).toEqual([]);
    expect(bookExample('journal', ROWS, null).photos).toEqual([]);
    expect(bookExample('journal', ROWS, null).page.countryCode).toBe('JP');
  });

  it('falls back to the first book’s page for one it doesn’t know', () => {
    expect(bookExample('field-atlas', ROWS, null).page.countryCode).toBe('IT');
  });
});
