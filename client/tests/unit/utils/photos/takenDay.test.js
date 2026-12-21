// When a photo was taken, as its camera wrote it (utils/photos/takenDay.js; 22 Dec 2026: the upload
// sends the day for its country's first visit, so it lives apart from the photo scan)
import { describe, expect, it } from 'vitest';
import { takenDay, wallClock } from '@/utils/photos/takenDay';
import * as scan from '@/utils/scan/photoScan';

// exifr reads the camera's time as this browser's local time
const local = (y, m, d, h, min) => new Date(y, m - 1, d, h, min).toISOString();

describe('takenDay', () => {
  it('gives back the camera’s own time and day, whatever the browser’s time zone', () => {
    expect(wallClock(local(2019, 5, 4, 23, 30))).toBe('2019-05-04T23:30:00');
    expect(takenDay(local(2019, 5, 4, 23, 30))).toBe('2019-05-04');
    expect(takenDay(local(2019, 5, 5, 0, 30))).toBe('2019-05-05');
  });

  it('is null for no date or a broken one', () => {
    expect(takenDay(null)).toBeNull();
    expect(takenDay('not a date')).toBeNull();
    expect(wallClock(undefined)).toBeNull();
  });

  it('is the photo scan’s own', () => {
    expect(scan.takenDay).toBe(takenDay);
    expect(scan.wallClock).toBe(wallClock);
  });
});
