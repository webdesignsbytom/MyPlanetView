// The map page's country lists (controllers/countryLists.js; 31 Dec 2026, the audit's SPD-1):
// every country's first page from one query per kind, however many countries. The pages
// themselves, against the real database: tests/integration/countryLists.test.js
import { beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('../src/domain/photos.js', async (importOriginal) => ({ ...(await importOriginal()), findCountryPhotoPages: vi.fn() }));
vi.mock('../src/domain/moments.js', async (importOriginal) => ({ ...(await importOriginal()), findCountryMomentPages: vi.fn() }));
vi.mock('../src/controllers/helpers/countries.js', async (importOriginal) => ({
  ...(await importOriginal()),
  isKnownCountry: vi.fn(async (code) => code !== 'ZZ'),
}));
vi.mock('../src/controllers/helpers/views.js', async (importOriginal) => ({
  ...(await importOriginal()),
  photoListItem: vi.fn(async (photo) => ({ id: photo.id, display: Boolean(photo.withDisplay) })),
}));

const { findCountryPhotoPages } = await import('../src/domain/photos.js');
const { findCountryMomentPages } = await import('../src/domain/moments.js');
const { countryListPages } = await import('../src/controllers/countryLists.js');
const { EVENT_MESSAGES } = await import('../src/utils/responses/responses.js');
const { ROLES } = await import('../src/utils/access.js');

const photo = (id, extra = {}) => ({ id, hidden: false, kind: 'PHOTO', videoState: null, ...extra });
// 60 two-letter codes: AA, AB … CH
const CODES = Array.from({ length: 60 }, (_, i) => `${String.fromCharCode(65 + Math.floor(i / 26))}${String.fromCharCode(65 + (i % 26))}`);
const pages = (query, role = ROLES.OWNER) =>
  countryListPages({ query, mapId: 'map-1', role, photoAccess: { mapRole: role, trip: null } });

beforeEach(() => {
  vi.mocked(findCountryPhotoPages).mockReset().mockResolvedValue(new Map());
  vi.mocked(findCountryMomentPages).mockReset().mockResolvedValue(new Map());
});

describe('countryListPages', () => {
  it('asks the database once per kind, whatever the number of countries', async () => {
    vi.mocked(findCountryPhotoPages).mockResolvedValue(new Map([['AA', { rows: [photo('p1'), photo('p2'), photo('p3')], total: 7 }]]));
    const result = await pages({ photos: CODES.join(','), moments: CODES.join(','), limit: '2', display: '1', momentLimit: '5' });
    expect(findCountryPhotoPages).toHaveBeenCalledTimes(1);
    expect(findCountryPhotoPages).toHaveBeenCalledWith({ mapId: 'map-1', countryCodes: CODES, includeHidden: true, limit: 2, withDisplay: true });
    expect(findCountryMomentPages).toHaveBeenCalledTimes(1);
    expect(findCountryMomentPages).toHaveBeenCalledWith({ mapId: 'map-1', countryCodes: CODES, includeHidden: true, limit: 5 });
    // A page of two, the third read saying more follow; every other country empty
    expect(result.photos.AA).toEqual({ photos: [{ id: 'p1', display: true }, { id: 'p2', display: true }], nextCursor: 'p2', total: 7 });
    expect(result.photos.AB).toEqual({ photos: [], nextCursor: null, total: 0 });
    expect(Object.keys(result.photos)).toEqual(CODES);
    expect(result.moments.CH).toEqual({ moments: [], nextCursor: null });
  });

  it('below editor, asks for nothing hidden and shows nothing hidden', async () => {
    vi.mocked(findCountryPhotoPages).mockResolvedValue(new Map([['AA', { rows: [photo('p1'), photo('p2', { hidden: true })], total: 2 }]]));
    const result = await pages({ photos: 'AA', moments: 'AA' }, ROLES.VIEWER);
    expect(findCountryPhotoPages).toHaveBeenCalledWith(expect.objectContaining({ includeHidden: false, withDisplay: false, limit: 30 }));
    expect(findCountryMomentPages).toHaveBeenCalledWith(expect.objectContaining({ includeHidden: false }));
    // The query leaves hidden ones out already; the page checks again
    expect(result.photos.AA.photos).toEqual([{ id: 'p1', display: false }]);
  });

  it('refuses an unknown country, a bad display flag or a list that isn’t codes, before any photo query', async () => {
    expect(await pages({ photos: 'AA,ZZ' })).toEqual({ error: EVENT_MESSAGES.countryNotFound });
    expect(await pages({ moments: 'ZZ' })).toEqual({ error: EVENT_MESSAGES.countryNotFound });
    expect(await pages({ photos: 'AA', display: 'maybe' })).toEqual({ error: EVENT_MESSAGES.malformedData });
    expect(await pages({ photos: 'AA,fr' })).toEqual({ error: EVENT_MESSAGES.malformedData });
    expect(findCountryPhotoPages).not.toHaveBeenCalled();
  });

  it('answers empty lists for no codes', async () => {
    expect(await pages({})).toEqual({ photos: {}, moments: {} });
  });
});
