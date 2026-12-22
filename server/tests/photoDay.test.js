// The day a photo was taken, for its country's first visit (utils/photoDay.js; 22 Dec 2026, the
// user's wish: an upload dates the country it puts on the map, as the photo scan does)
import { describe, expect, it } from 'vitest';
import { photoDay } from '../src/utils/photoDay.js';

const NOW = new Date('2026-12-22T12:00:00Z');
const day = (result) => (result ? result.toISOString().slice(0, 10) : result);

describe('photoDay', () => {
  it('is takenAt’s UTC day when the browser sends no day', () => {
    expect(day(photoDay({ takenAt: new Date('2019-05-04T10:00:00Z') }, NOW))).toBe('2019-05-04');
  });

  it('takes the day as the camera wrote it, a day either side of takenAt’s', () => {
    // 00:30 on 5 May in London is 23:30 on 4 May in UTC
    const takenAt = new Date('2019-05-04T23:30:00Z');
    expect(day(photoDay({ takenOn: '2019-05-05', takenAt }, NOW))).toBe('2019-05-05');
    expect(day(photoDay({ takenOn: '2019-05-03', takenAt }, NOW))).toBe('2019-05-03');
    expect(day(photoDay({ takenOn: '2019-05-04', takenAt }, NOW))).toBe('2019-05-04');
  });

  it('ignores a day that isn’t one, or is far from takenAt’s, as only a hint', () => {
    const takenAt = new Date('2019-05-04T10:00:00Z');
    for (const takenOn of ['2019-05-07', '2019-02-31', 'yesterday', '', null, 20190505, undefined]) {
      expect(day(photoDay({ takenOn, takenAt }, NOW))).toBe('2019-05-04');
    }
  });

  it('has no day without a time taken: the upload day is no visit', () => {
    expect(photoDay({ takenOn: '2019-05-04', takenAt: null }, NOW)).toBeNull();
    expect(photoDay({ takenOn: '2019-05-04' }, NOW)).toBeNull();
    expect(photoDay({ takenAt: new Date('not a date') }, NOW)).toBeNull();
  });

  it('has no day for a camera never set: before 1900, or after tomorrow', () => {
    expect(photoDay({ takenAt: new Date('1899-12-31T10:00:00Z') }, NOW)).toBeNull();
    expect(day(photoDay({ takenAt: new Date('1900-01-01T10:00:00Z') }, NOW))).toBe('1900-01-01');
    expect(day(photoDay({ takenAt: new Date('2026-12-23T10:00:00Z') }, NOW))).toBe('2026-12-23');
    expect(photoDay({ takenAt: new Date('2026-12-24T10:00:00Z') }, NOW)).toBeNull();
  });
});
