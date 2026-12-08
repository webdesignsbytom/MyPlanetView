import React, { useEffect, useState } from 'react';
// Utils
import { barShare } from '@/utils/map/loadingProgress';
// Components
import LoadingVehicle from './LoadingVehicle';

// How often the bar creeps on by the clock
const TICK_MS = 200;
// The travellers' round: the plane, then the train, then the bus, each from the bar's start to
// its end (the plane-run, train-run and bus-run animations in index.css share this length)
const ROUND_MS = 7500;
// Kept across screens, as the stamps are (StampLoading): the map page's own loading screen hands
// over to the one over the map while its data loads (MapExperience), and the bar carries on from
// where it was, its travellers too, instead of starting again. A screen opening more than a
// moment after the last one was on screen (or with the clock gone back) starts afresh.
// `shownAt` is noted on every tick, not only as a screen closes: when one screen takes another's
// place, the new one draws before the old one's clean-up runs, and it found no screen closed
// a moment ago, so it started empty (the bar went back from 3% to 0% in the e2e test).
const CARRY_ON_MS = 1500;
const kept = { startedAt: 0, share: 0, shownAt: 0 };

function beginOrCarryOn() {
  const now = Date.now();
  const since = now - kept.shownAt;
  if (!(since >= 0 && since <= CARRY_ON_MS)) {
    kept.startedAt = now;
    kept.share = 0;
  }
  return { startedAt: kept.startedAt, from: kept.share, into: Math.max(0, now - kept.startedAt) % ROUND_MS };
}

// Each traveller's lane: the plane flies above the bar, the train and the bus run with their
// wheels on its top edge. Each runs in a box as wide as the bar less its own width (its picture's
// width at its height), so it starts with its tail on the bar's start and stops with its nose on
// its end.
const TRAVELLERS = [
  { kind: 'plane', box: 'top-0 right-18 motion-safe:animate-plane-run', sway: 'motion-safe:animate-plane-sway', size: 'h-8 w-18' },
  { kind: 'train', box: 'bottom-0 right-28 motion-safe:animate-train-run', sway: 'motion-safe:animate-road-bump', size: 'h-9 w-28' },
  { kind: 'bus', box: 'bottom-0 right-21 motion-safe:animate-bus-run', sway: 'motion-safe:animate-road-bump', size: 'h-9 w-21' },
];

/**
 * The map's loading bar (8 Dec 2026, the user's wish), under the loading screen's word: a bar
 * filling as the map loads, with a plane flying along it, then a train, then a bus, again and
 * again until the map opens. `progress`: the loading screen's jobs as they come in (a store,
 * utils/map/loadingProgress.js `createLoadingProgress`, MapExperience's); without it the bar
 * creeps on by the clock (`barShare`). Under reduced motion the bar fills in steps and the
 * travellers stay away.
 */
function LoadingBar({ progress = null }) {
  const [run] = useState(beginOrCarryOn);
  const [share, setShare] = useState(run.from);

  useEffect(() => {
    const tick = () => {
      kept.shownAt = Date.now();
      setShare((before) => barShare(kept.shownAt - run.startedAt, progress ? progress.get() : null, before));
    };
    tick();
    const timer = window.setInterval(tick, TICK_MS);
    const stop = progress ? progress.subscribe(tick) : () => {};
    return () => {
      window.clearInterval(timer);
      stop();
      kept.shownAt = Date.now();
    };
  }, [run, progress]);

  // Handed on to the next screen
  useEffect(() => {
    kept.share = share;
  }, [share]);

  return (
    <div data-loading-bar='' className='relative z-10 grid w-[min(26rem,85vw)]'>
      {/* The travellers, glowing with the sea so a stamp underneath never hides them; each
          carries on its round where the screen before left it (a negative delay) */}
      <div aria-hidden='true' className='relative h-16 text-map-sea-ink motion-reduce:hidden'>
        {TRAVELLERS.map(({ kind, box, sway, size }) => (
          <div key={kind} data-vehicle={kind} className={`absolute left-0 ${box}`} style={{ animationDelay: `${-run.into}ms` }}>
            <div className={sway}>
              <LoadingVehicle kind={kind} className={`block ${size} drop-shadow-[0_0_6px_var(--color-map-sea)]`} />
            </div>
          </div>
        ))}
      </div>
      <div
        role='progressbar'
        aria-label='Loading the map'
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={Math.round(share * 100)}
        className='h-7 rounded-full border-[3px] border-map-sea-ink bg-map-sea p-[3px] shadow-[0_0_14px_4px_var(--color-map-sea)]'
      >
        <div
          data-loading-fill=''
          className='h-full rounded-full bg-linear-to-b from-map-sea-ink to-map-sea-ink/80 motion-safe:transition-[width] motion-safe:duration-500 motion-safe:ease-out'
          style={{ width: `${share * 100}%` }}
        />
      </div>
    </div>
  );
}

export default LoadingBar;
