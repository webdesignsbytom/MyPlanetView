// The day a photo was taken in mock mode (src/dev/mock/photoDay.js): the server's rules
// (utils/photoDay.js), compared here; the routes are tested in handlers/maps.test.js and photos.test.js.
import { describe, expect, it } from 'vitest';
import { photoDay as serverPhotoDay } from '../../../../../server/src/utils/photoDay.js';
import { photoDay } from '@/dev/mock/photoDay';

const NOW = new Date('2026-12-22T12:00:00Z');
// The server keeps days as Dates, the mock as `YYYY-MM-DD`
const serverDay = (input) => serverPhotoDay({ ...input, takenAt: input.takenAt ? new Date(input.takenAt) : input.takenAt }, NOW)?.toISOString().slice(0, 10) ?? null;

describe('the day a photo was taken, as the server’s', () => {
  it('reads the same photos the same way', () => {
    const inputs = [
      { takenAt: '2019-05-04T10:00:00Z' },
      { takenAt: '2019-05-04T23:30:00Z', takenOn: '2019-05-05' },
      { takenAt: '2019-05-04T23:30:00Z', takenOn: '2019-05-03' },
      { takenAt: '2019-05-04T10:00:00Z', takenOn: '2019-05-07' },
      { takenAt: '2019-05-04T10:00:00Z', takenOn: '2019-02-31' },
      { takenAt: '2019-05-04T10:00:00Z', takenOn: 'yesterday' },
      { takenAt: '2019-05-04T10:00:00Z', takenOn: 20190505 },
      { takenAt: null, takenOn: '2019-05-04' },
      { takenOn: '2019-05-04' },
      { takenAt: '1899-12-31T10:00:00Z' },
      { takenAt: '1900-01-01T10:00:00Z' },
      { takenAt: '2026-12-23T10:00:00Z' },
      { takenAt: '2026-12-24T10:00:00Z' },
    ];
    for (const input of inputs) expect(photoDay(input, NOW)).toBe(serverDay(input));
  });

  it('keeps a day as the store does', () => {
    expect(photoDay({ takenAt: '2019-05-04T23:30:00Z', takenOn: '2019-05-05' }, NOW)).toBe('2019-05-05');
    expect(photoDay({ takenAt: 'not a date' }, NOW)).toBeNull();
  });
});
