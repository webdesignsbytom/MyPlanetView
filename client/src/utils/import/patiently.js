// Waiting out the server's "slow down" (a 429) for the long runs in the browser: the import
// from Polarsteps (runImport.js) and the photo scan's uploads (utils/scan/runScanUpload.js).
// A wait is as long as the server says, then the same request is sent again; Stop ends it.
import { MINUTE_MS } from '../functions/time.js';

/** An AbortError, as a stopped run rejects with. */
export const stopped = () => Object.assign(new Error('The import was stopped.'), { name: 'AbortError' });

export const statusOf = (err) => err?.response?.status ?? null;

/** How long the server asked us to wait (Retry-After, else RateLimit-Reset), in ms; a minute if it didn't say. */
export function waitAsked(err) {
  const headers = err?.response?.headers ?? {};
  const seconds = Number(headers['retry-after'] ?? headers['ratelimit-reset']);
  return Number.isFinite(seconds) && seconds > 0 ? Math.min(seconds, 15 * 60) * 1000 : MINUTE_MS;
}

export function sleep(ms, signal) {
  return new Promise((resolve, reject) => {
    if (signal?.aborted) return reject(stopped());
    const timer = setTimeout(resolve, ms);
    signal?.addEventListener(
      'abort',
      () => {
        clearTimeout(timer);
        reject(stopped());
      },
      { once: true },
    );
  });
}

/**
 * `patiently(job)` runs `job()` and, on a 429, waits as asked and runs it again, as often as
 * it takes; any other failure is thrown. `onWait(until)` says when a wait starts (the time it
 * ends) and ends (null). Rejects with an AbortError once `signal` stops it.
 */
export function makePatient({ signal, onWait } = {}) {
  return async function patiently(job) {
    for (;;) {
      if (signal?.aborted) throw stopped();
      try {
        return await job();
      } catch (err) {
        if (statusOf(err) !== 429) throw err;
        const ms = waitAsked(err);
        onWait?.(Date.now() + ms);
        await sleep(ms, signal);
        onWait?.(null);
      }
    }
  };
}
