import React, { useId } from 'react';
import { Link } from 'react-router-dom';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import ProgressBar from '@/components/common/ProgressBar';
// Utils
import { mapPath } from '@/utils/constants/routes';
import { pluralCount } from '@/utils/functions/plural';

const STAGES = { trips: 'Adding the trips…', photos: 'Bringing the photos…', stories: 'Adding the stories…', done: 'Done.' };

// Importing from Polarsteps, step 3: how it's going (trips, photos, stories), any wait the
// server asked for, and Stop; then what came, what was there already, what didn't fit.
function ImportProgressCard({ progress, mapId, error, stoppedEarly, onStop }) {
  const uid = useId();
  const running = progress && progress.stage !== 'done' && !error && !stoppedEarly;
  const share = progress?.photosTotal ? Math.round(((progress.photos + progress.already + progress.full + progress.failed) / progress.photosTotal) * 100) : null;
  return (
    <PaperCard strip title={running ? 'Bringing your travels' : 'Your import'} titleId={`${uid}-title`} kicker='Step 3'>
      <div className='grid gap-2' data-import-stage={progress?.stage}>
        <p role='status' aria-live='polite' className='font-medium'>
          {error ? 'The import stopped.' : stoppedEarly ? 'Stopped. Run it again to carry on where it stopped.' : STAGES[progress?.stage] ?? 'Starting…'}
        </p>
        {progress?.photosTotal && share !== null ? (
          <ProgressBar value={share} label='Photos brought' />
        ) : null}
        {progress ? (
          <ul className='grid gap-0.5 text-sm'>
            <li>
              Trips: {pluralCount(progress.trips, 'trip')} of {progress.tripsTotal}
              {progress.tripsNew !== progress.trips ? ` (${pluralCount(progress.trips - progress.tripsNew, 'was', 'were')} there already)` : ''}
            </li>
            {progress.photosTotal ? (
              <li data-import-photos={progress.photos}>
                Photos: {pluralCount(progress.photos, 'photo')} of {progress.photosTotal}
                {progress.already ? `, ${progress.already} there already` : ''}
                {progress.full ? `, ${progress.full} left out (the plan’s photos per country are used)` : ''}
              </li>
            ) : null}
            {progress.storiesTotal ? (
              <li data-import-stories={progress.stories}>
                Stories: {progress.stories} of {progress.storiesTotal}
                {/* As the photos' (2 Jan 2027, the browser test run's finding 32: a second run
                    counted the story there already as brought) */}
                {progress.storiesAlready ? `, ${progress.storiesAlready} there already` : ''}
              </li>
            ) : null}
            {progress.failed ? <li>{pluralCount(progress.failed, 'thing')} couldn’t be brought.</li> : null}
          </ul>
        ) : null}
        {progress?.waitingUntil ? (
          <p className='text-sm'>Waiting a little: the site’s limit on uploads. It carries on by itself.</p>
        ) : null}
        {progress?.failures?.length ? (
          <ul className='grid list-disc gap-0.5 pl-5 text-sm opacity-80'>
            {progress.failures.map((text, i) => (
              <li key={i}>{text}</li>
            ))}
          </ul>
        ) : null}
        {error ? (
          <p role='alert' className='text-sm font-medium text-status-critical'>
            {error}
          </p>
        ) : null}
      </div>
      {running ? (
        <Button quiet onClick={onStop}>
          Stop
        </Button>
      ) : mapId ? (
        <Link to={mapPath(mapId)} className='btn-poster text-center'>
          Open the map
        </Link>
      ) : null}
    </PaperCard>
  );
}

export default ImportProgressCard;
