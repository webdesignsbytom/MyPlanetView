import { createValueStore } from './valueStore';
import { clamp } from '../functions/numbers.js';

// The map's loading bar (components/map/LoadingBar.jsx; 8 Dec 2026, the user's wish): how much
// of it is filled. While nothing says how far the loading has got (the page waiting for the
// map's reply and the map's code), it creeps on by the clock, quickly at first and then ever
// more slowly, never quite full; once the map is drawn, the jobs its loading screen waits on
// (MapExperience) fill it as each one comes in. It never goes back.

// The clock's creep: never past CREEP_TOP, two thirds of the way there after CREEP_MS
export const CREEP_TOP = 0.9;
export const CREEP_MS = 6000;
// Where the jobs' part of the bar starts: the map's reply and code come before it
export const JOBS_FROM = 0.2;

/**
 * The share of the bar filled (0 to 1): `elapsedMs` since the loading began, `done` the share of
 * the jobs in (null while nothing counts them), never less than `before`, what it showed last.
 */
export function barShare(elapsedMs, done = null, before = 0) {
  const creep = CREEP_TOP * (1 - Math.exp(-Math.max(0, elapsedMs) / CREEP_MS));
  const jobs = done === null ? 0 : JOBS_FROM + (1 - JOBS_FROM) * clamp(done, 0, 1);
  return Math.min(1, Math.max(before, creep, jobs));
}

/**
 * The jobs a loading screen waits on, each in or not, as a value store of the share in (0 to 1)
 * that only the loading bar follows, so a job coming in re-renders nothing else. Null until a
 * set starts: the map's one loading screen (MapLoading) is up before the map page has any jobs
 * to count, and its bar creeps on by the clock meanwhile.
 * `start(run, keys)` begins the set for `run` (a map's id): for a new run none is in; started
 * again for the same run (its jobs asked for again), the keys already in stay in.
 * `done(key)` marks one in (a key not in the set, or one already in, changes nothing).
 * `reset()`: nothing counted again, for the next load (another map from the switcher).
 */
export function createLoadingProgress() {
  const store = createValueStore(null);
  let current;
  let jobs = new Map();
  const publish = () => {
    const all = [...jobs.values()];
    store.set(all.length ? all.filter(Boolean).length / all.length : 0);
  };
  return {
    get: store.get,
    subscribe: store.subscribe,
    start(run, keys) {
      const before = run === current ? jobs : new Map();
      current = run;
      jobs = new Map(keys.map((key) => [key, before.get(key) === true]));
      publish();
    },
    done(key) {
      if (jobs.get(key) !== false) return;
      jobs.set(key, true);
      publish();
    },
    reset() {
      current = undefined;
      jobs = new Map();
      store.set(null);
    },
  };
}
