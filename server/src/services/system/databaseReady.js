// Is the database reachable? Asked before the daily clean-up's work (31 Dec 2026, the audit's
// LIVE-6: at 04:00 UTC on 10 and 25 Dec it couldn't reach the database, and every purge, its
// record and the admins' alert failed with it). A few tries a few seconds apart, as a restart or
// a backup on the database's server can take a moment; Vercel stops a run after 60 seconds
// (vercel.json), so it gives up well before that: four tries, each up to the pool's 5-second
// connect time-out, with 5 seconds between them, are about 35 seconds at most.
import { prisma } from '../../prisma.js';

export const DATABASE_TRIES = 4;
export const DATABASE_RETRY_MS = 5000;

const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/** True once a `SELECT 1` answers; false after `tries` failures, each one logged. */
export async function waitForDatabase({
  tries = DATABASE_TRIES,
  retryMs = DATABASE_RETRY_MS,
  check = () => prisma.$queryRaw`SELECT 1`,
  wait = pause,
} = {}) {
  for (let attempt = 1; attempt <= tries; attempt += 1) {
    try {
      await check();
      return true;
    } catch (err) {
      console.error(`[cron] database not reachable (try ${attempt} of ${tries}):`, err?.message ?? err);
      if (attempt < tries) await wait(retryMs);
    }
  }
  return false;
}
