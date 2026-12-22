// When a photo was taken, as its camera wrote it. Its own small module (22 Dec 2026), so the
// upload (uploadPhoto: the day it sends as `takenOn`, its country's first visit) never brings
// the photo scan with it; utils/scan/photoScan.js passes them on.

const pad = (n, width = 2) => String(n).padStart(width, '0');

/**
 * The time a photo was taken as its camera wrote it (EXIF has no time zone): exifr reads it as
 * this browser's local time, so the local parts of the date give it back. -> `YYYY-MM-DDTHH:mm:ss`
 * or null.
 */
export function wallClock(iso) {
  if (!iso) return null;
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return null;
  return `${pad(d.getFullYear(), 4)}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
}

/** The day a photo was taken, where it was taken: `YYYY-MM-DD` or null. */
export const takenDay = (iso) => wallClock(iso)?.slice(0, 10) ?? null;
