// @vitest-environment node
// The photo scan from a folder (job 17; src/utils/scan/photoScan.js): reading the folder (only
// dates and positions), the country of each photo, the countries found with their first visits,
// Stop, the scan keys and what uploading would do under the plan.
import { describe, expect, it, vi } from 'vitest';
import {
  canUpload,
  firstVisitsOf,
  isPhotoFile,
  latestDay,
  placeAt,
  placeFor,
  scanCountries,
  scanKey,
  scanPhotos,
  takenDay,
  uploadPlan,
  usableDay,
  wallClock,
} from '@/utils/scan/photoScan';

const file = (name, type = 'image/jpeg', size = 10) => new File([new Uint8Array(size)], name, { type });
// A camera's time, as exifr gives it: this browser's local time, as an ISO string
const local = (y, m, d, h = 12, min = 0) => new Date(y, m - 1, d, h, min).toISOString();
const NOW = new Date(2026, 11, 10, 12);

// Known positions for the tests' own lookup
const PLACES = { '48.8566,2.3522': 'FR', '41.9028,12.4964': 'IT', '55.9533,-3.1883': 'GB', '51.5074,-0.1278': 'GB' };
const NATIONS = { '55.9533,-3.1883': 'XC', '51.5074,-0.1278': 'XE' };
const place = async (lat, lng) => ({ country: PLACES[`${lat},${lng}`] ?? null, nation: NATIONS[`${lat},${lng}`] ?? null });
const PARIS = { latitude: 48.8566, longitude: 2.3522 };
const ROME = { latitude: 41.9028, longitude: 12.4964 };
const EDINBURGH = { latitude: 55.9533, longitude: -3.1883 };
const LONDON = { latitude: 51.5074, longitude: -0.1278 };
const AT_SEA = { latitude: 40, longitude: -40 };

// A folder whose files say, by name, what their EXIF holds
function folder(entries) {
  const meta = new Map();
  const files = entries.map(([name, data, type, size]) => {
    const f = file(name, type, size);
    meta.set(f, { takenAt: null, latitude: null, longitude: null, ...data });
    return f;
  });
  return { files, readMeta: async (f) => meta.get(f) };
}

describe('which files are photos', () => {
  it('reads JPEG, HEIC, PNG and WebP by name or type, never a Mac’s "._" files', () => {
    expect(['a.jpg', 'b.JPEG', 'c.heic', 'd.HEIF', 'e.png', 'f.webp', 'g.jpe'].every((name) => isPhotoFile(file(name, '')))).toBe(true);
    expect(isPhotoFile(file('IMG_1', 'image/heic'))).toBe(true);
    expect(isPhotoFile(file('notes.txt', 'text/plain'))).toBe(false);
    expect(isPhotoFile(file('clip.mp4', 'video/mp4'))).toBe(false);
    expect(isPhotoFile(file('._IMG_1.jpg'))).toBe(false);
  });

  it('uploads JPEG, PNG and WebP, never HEIC', () => {
    expect(canUpload(file('a.jpg'))).toBe(true);
    expect(canUpload(file('a.png', 'image/png'))).toBe(true);
    expect(canUpload(file('a.heic', 'image/heic'))).toBe(false);
    expect(canUpload(file('a.heic', ''))).toBe(false);
    expect(canUpload(file('a.jpg', 'image/jpeg-x'))).toBe(false);
  });
});

describe('the days', () => {
  it('gives back the camera’s own time and day, wherever the browser is', () => {
    expect(wallClock(local(2019, 5, 4, 23, 30))).toBe('2019-05-04T23:30:00');
    expect(takenDay(local(2019, 5, 4, 23, 30))).toBe('2019-05-04');
    expect(wallClock(null)).toBeNull();
    expect(wallClock('not a date')).toBeNull();
    expect(takenDay(null)).toBeNull();
  });

  it('takes 1900 to tomorrow as a first visit', () => {
    expect(latestDay(NOW)).toBe('2026-12-11');
    expect(usableDay('2026-12-11', NOW)).toBe(true);
    expect(usableDay('2026-12-12', NOW)).toBe(false);
    expect(usableDay('1900-01-01', NOW)).toBe(true);
    expect(usableDay('1899-12-31', NOW)).toBe(false);
    expect(usableDay(null, NOW)).toBe(false);
  });
});

describe('the scan keys', () => {
  const photo = { size: 2048, takenAt: local(2019, 5, 4, 10), ...PARIS };

  it('are the server’s shape, the same for the same photo', () => {
    expect(scanKey(photo)).toMatch(/^scan:photo:[0-9a-f]{32}$/);
    expect(scanKey({ ...photo })).toBe(scanKey(photo));
    // A position read to more decimals is still the same photo
    expect(scanKey({ ...photo, latitude: 48.856600001 })).toBe(scanKey(photo));
  });

  it('differ when the size, the time or the place does', () => {
    const keys = new Set([
      scanKey(photo),
      scanKey({ ...photo, size: 2049 }),
      scanKey({ ...photo, takenAt: local(2019, 5, 4, 10, 1) }),
      scanKey({ ...photo, takenAt: null }),
      scanKey({ ...photo, latitude: 48.8567 }),
    ]);
    expect(keys.size).toBe(5);
  });
});

describe('placeAt: the map’s own lookup', () => {
  it('finds a photo’s country, and a UK photo’s nation; at sea nothing', async () => {
    expect(await placeAt(PARIS.latitude, PARIS.longitude)).toEqual({ country: 'FR', nation: null });
    expect(await placeAt(EDINBURGH.latitude, EDINBURGH.longitude)).toEqual({ country: 'GB', nation: 'XC' });
    expect(await placeAt(AT_SEA.latitude, AT_SEA.longitude)).toEqual({ country: null, nation: null });
  });

  it('puts a UK photo in its nation only on a map that splits the UK', () => {
    expect(placeFor({ country: 'GB', nation: 'XE' }, true)).toBe('XE');
    expect(placeFor({ country: 'GB', nation: 'XE' }, false)).toBe('GB');
    expect(placeFor({ country: 'FR', nation: null }, true)).toBe('FR');
  });
});

describe('scanPhotos: reading the folder', () => {
  it('reads each photo’s date and place, counting what it couldn’t place', async () => {
    const { files, readMeta } = folder([
      ['paris.jpg', { takenAt: local(2015, 3, 12), ...PARIS }],
      ['rome.jpg', { takenAt: local(2019, 4, 2), ...ROME }],
      ['nogps.jpg', { takenAt: local(2019, 4, 2) }],
      ['boat.jpg', AT_SEA],
      ['old.jpg', { takenAt: local(1890, 1, 1), ...PARIS }],
      ['notes.txt', {}, 'text/plain'],
    ]);
    const result = await scanPhotos(files, { readMeta, place, now: NOW });
    expect(result).toMatchObject({ total: 5, read: 5, others: 1, noLocation: 1, atSea: 1, stopped: false });
    expect(result.found.map((f) => [f.file.name, f.country, f.day])).toEqual(
      expect.arrayContaining([
        ['paris.jpg', 'FR', '2015-03-12'],
        ['rome.jpg', 'IT', '2019-04-02'],
        // A clock that was never set gives no first visit
        ['old.jpg', 'FR', null],
      ]),
    );
    expect(result.found.find((f) => f.file.name === 'paris.jpg').key).toBe(scanKey({ size: 10, takenAt: local(2015, 3, 12), ...PARIS }));
  });

  it('says how far it’s got, and reads a few at a time', async () => {
    let reading = 0;
    let most = 0;
    const entries = Array.from({ length: 20 }, (_, i) => [`p${i}.jpg`, { takenAt: local(2015, 1, 1 + i), ...PARIS }]);
    const { files, readMeta } = folder(entries);
    const slowRead = async (f) => {
      reading += 1;
      most = Math.max(most, reading);
      await new Promise((resolve) => setTimeout(resolve, 2));
      reading -= 1;
      return readMeta(f);
    };
    const onProgress = vi.fn();
    const result = await scanPhotos(files, { readMeta: slowRead, place, atOnce: 4, onProgress, now: NOW });
    expect(result.found).toHaveLength(20);
    expect(most).toBe(4);
    expect(onProgress).toHaveBeenNthCalledWith(1, { read: 0, total: 20, found: 0 });
    expect(onProgress).toHaveBeenLastCalledWith({ read: 20, total: 20, found: 20 });
  });

  it('stops when asked, keeping what it has read', async () => {
    const controller = new AbortController();
    const entries = Array.from({ length: 10 }, (_, i) => [`p${i}.jpg`, { takenAt: local(2015, 1, 1 + i), ...PARIS }]);
    const { files, readMeta } = folder(entries);
    let reads = 0;
    const stopAtThree = async (f) => {
      reads += 1;
      if (reads === 3) controller.abort();
      return readMeta(f);
    };
    const result = await scanPhotos(files, { readMeta: stopAtThree, place, atOnce: 1, signal: controller.signal, now: NOW });
    expect(result).toMatchObject({ total: 10, read: 3, stopped: true });
    expect(result.found).toHaveLength(3);
  });

  it('reads nothing from an empty folder', async () => {
    expect(await scanPhotos([], { readMeta: vi.fn(), place })).toMatchObject({ total: 0, read: 0, found: [], stopped: false });
  });
});

describe('the countries found', () => {
  const found = [
    { file: file('a.jpg'), key: 'k1', takenAt: local(2015, 3, 12), day: '2015-03-12', country: 'FR', nation: null },
    { file: file('b.jpg'), key: 'k2', takenAt: local(2019, 4, 2), day: '2019-04-02', country: 'FR', nation: null },
    { file: file('c.heic', 'image/heic'), key: 'k3', takenAt: local(2012, 8, 1), day: '2012-08-01', country: 'IT', nation: null },
    { file: file('d.jpg'), key: 'k4', takenAt: local(2010, 1, 5), day: '2010-01-05', country: 'GB', nation: 'XC' },
    { file: file('e.jpg'), key: 'k5', takenAt: local(2011, 6, 6), day: '2011-06-06', country: 'GB', nation: 'XE' },
    { file: file('f.jpg'), key: 'k6', takenAt: null, day: null, country: 'ES', nation: null },
  ];

  it('lists each with its count and first and last day, the earliest first, undated last', () => {
    expect(scanCountries(found)).toEqual([
      { code: 'GB', name: 'United Kingdom', count: 2, firstDay: '2010-01-05', lastDay: '2011-06-06', uploadable: 2 },
      { code: 'IT', name: 'Italy', count: 1, firstDay: '2012-08-01', lastDay: '2012-08-01', uploadable: 0 },
      { code: 'FR', name: 'France', count: 2, firstDay: '2015-03-12', lastDay: '2019-04-02', uploadable: 2 },
      { code: 'ES', name: 'Spain', count: 1, firstDay: null, lastDay: null, uploadable: 1 },
    ]);
  });

  it('lists the UK’s nations on a map that splits it', () => {
    expect(scanCountries(found, { splitUk: true }).map((row) => row.code)).toEqual(['XC', 'XE', 'IT', 'FR', 'ES']);
  });

  it('gives the quick fill each country’s first day, where it has one', () => {
    expect(firstVisitsOf(scanCountries(found))).toEqual({ GB: '2010-01-05', IT: '2012-08-01', FR: '2015-03-12' });
  });

  it('plans each chosen country’s upload: never twice, never HEIC, the oldest first under the plan', () => {
    const fr = (n) => ({ file: file(`fr${n}.jpg`), key: `fr${n}`, takenAt: local(2015, 1, 10 - n), day: null, country: 'FR', nation: null });
    const photos = [...found, fr(1), fr(2), fr(3)];
    const [france, italy] = uploadPlan(photos, { codes: ['FR', 'IT'], keysOnMap: new Set(['k2']), photoCounts: { FR: 27 }, cap: 30 });
    expect(france).toMatchObject({ code: 'FR', name: 'France', total: 5, already: 1, notUploadable: 0, overCap: 1, used: 27, cap: 30 });
    // The oldest three of the four not on the map: room for 3 of France's 30
    expect(france.send.map((p) => p.key)).toEqual(['fr3', 'fr2', 'fr1']);
    expect(italy).toMatchObject({ total: 1, notUploadable: 1, send: [], overCap: 0, used: 0 });
  });

  it('sends everything with no cap, and nothing to a country already full', () => {
    expect(uploadPlan(found, { codes: ['FR'] })[0]).toMatchObject({ send: [expect.anything(), expect.anything()], overCap: 0, cap: null });
    expect(uploadPlan(found, { codes: ['FR'], photoCounts: { FR: 31 }, cap: 30 })[0]).toMatchObject({ send: [], overCap: 2 });
    expect(uploadPlan(found, { codes: ['XC'], splitUk: true })[0].send.map((p) => p.key)).toEqual(['k4']);
  });
});
