import React, { useEffect, useState } from 'react';
// Components
import MapStatusScreen from '@/components/map/MapStatusScreen';
// Utils
import { createLoadingProgress } from '@/utils/map/loadingProgress';

// One whole load, then it starts again from an empty screen, as a new load does
export const LOAD_MS = 14000;
// Stand-in jobs, as the map page counts its own: the bar creeps on by the clock until they
// start, then fills as each comes in, full before the load starts again
const JOBS = ['map', 'trips', 'photos', 'moments', 'landmarks', 'badges', 'oneShots', 'countries'];
const JOBS_FROM_MS = 3000;
const JOB_MS = 1100;

// One load: the map's own loading screen in a box, its jobs coming in one after another
function MapLoadingRound() {
  const [progress] = useState(() => createLoadingProgress());
  useEffect(() => {
    const timers = [window.setTimeout(() => progress.start('lab', JOBS), JOBS_FROM_MS)];
    JOBS.forEach((key, i) => timers.push(window.setTimeout(() => progress.done(key), JOBS_FROM_MS + (i + 1) * JOB_MS)));
    return () => timers.forEach((timer) => window.clearTimeout(timer));
  }, [progress]);
  return <MapStatusScreen loading overlay inMap progress={progress} />;
}

/**
 * The button lab's sample of the map's loading screen (dev server only, /dev/button-lab): the
 * real screen (MapStatusScreen, as a country's own map draws it, in its box), started afresh
 * every LOAD_MS, so its stamps, bar and travellers run for ever.
 */
function MapLoadingLoop() {
  const [round, setRound] = useState(0);
  useEffect(() => {
    const timer = window.setInterval(() => setRound((before) => before + 1), LOAD_MS);
    return () => window.clearInterval(timer);
  }, []);
  return (
    <div className='relative h-[26rem] overflow-hidden rounded-xl sm:h-[30rem]' data-lab-map-loading={round}>
      <MapLoadingRound key={round} />
    </div>
  );
}

export default MapLoadingLoop;
