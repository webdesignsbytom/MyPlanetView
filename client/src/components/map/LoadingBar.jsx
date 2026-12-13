import React, { useEffect, useState } from 'react';
// Utils
import { barShare } from '@/utils/map/loadingProgress';
// Components
import LoadingVehicle from './LoadingVehicle';

// How often the bar creeps on by the clock
const TICK_MS = 200;
// The travellers' round, the plane, then the train, then the bus, each from the bar's start to
// its end, is the plane-run, train-run and bus-run animations' 7.5 s (index.css)

// Each traveller's lane: the plane skims the bar, the train and the bus run with their
// wheels on its top edge. Each runs in a box as wide as the bar less its own width (its picture's
// width at its height), so it starts with its tail on the bar's start and stops with its nose on
// its end.
const TRAVELLERS = [
  { kind: 'plane', box: 'bottom-1 right-18 motion-safe:animate-plane-run', sway: 'motion-safe:animate-plane-sway', size: 'h-8 w-18' },
  { kind: 'train', box: 'bottom-0 right-28 motion-safe:animate-train-run', sway: '', size: 'h-9 w-28' },
  { kind: 'bus', box: 'bottom-0 right-21 motion-safe:animate-bus-run', sway: 'motion-safe:animate-road-bump', size: 'h-9 w-21' },
];

/**
 * The map's loading bar (8 Dec 2026, the user's wish), under the loading screen's word: a bar
 * filling as the map loads, with a plane flying along it, then a train, then a bus, again and
 * again until the map opens. `progress`: the loading screen's jobs as they come in (a store,
 * utils/map/loadingProgress.js `createLoadingProgress`, MapExperience's); without it the bar
 * creeps on by the clock (`barShare`), as it does until the jobs start. Under reduced motion the
 * bar fills in steps and the travellers stay away. Drawn once for a whole load: the map has one
 * loading screen (MapLoading; 14 Dec 2026, the user's wish), so the bar never starts again part
 * way.
 */
function LoadingBar({ progress = null }) {
  const [startedAt] = useState(() => Date.now());
  const [share, setShare] = useState(0);

  useEffect(() => {
    const tick = () => setShare((before) => barShare(Date.now() - startedAt, progress ? progress.get() : null, before));
    tick();
    const timer = window.setInterval(tick, TICK_MS);
    const stop = progress ? progress.subscribe(tick) : () => {};
    return () => {
      window.clearInterval(timer);
      stop();
    };
  }, [startedAt, progress]);

  return (
    <div data-loading-bar='' className='relative z-10 grid w-[min(26rem,85vw)]'>
      {/* The travellers, glowing with the navy so a stamp underneath never hides them */}
      <div aria-hidden='true' className='relative h-10 text-atlas-cream motion-reduce:hidden'>
        {TRAVELLERS.map(({ kind, box, sway, size }) => (
          <div key={kind} data-vehicle={kind} className={`absolute left-0 ${box}`}>
            <div className={sway}>
              <LoadingVehicle kind={kind} className={`block ${size} drop-shadow-[0_0_6px_var(--color-atlas-night)]`} />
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
        className='h-7 rounded-full border-[3px] border-atlas-cream bg-atlas-night p-[3px] shadow-[0_0_14px_4px_var(--color-atlas-night)]'
      >
        <div
          data-loading-fill=''
          className='h-full rounded-full bg-linear-to-b from-atlas-cream to-atlas-cream/80 motion-safe:transition-[width] motion-safe:duration-500 motion-safe:ease-out'
          style={{ width: `${share * 100}%` }}
        />
      </div>
    </div>
  );
}

export default LoadingBar;
