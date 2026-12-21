import React, { useId } from 'react';
import { Link } from 'react-router-dom';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
// Utils
import { mapPath } from '@/utils/constants/routes';
import { count } from '@/utils/scan/scanWords';

/**
 * The photo scan's uploads (job 17): how far it's got, any wait the server asked for, and
 * Stop; then what went, what was there already, what the plan had no room for (with "Make room
 * for more", the upgrade dialog) and what failed. Step 3's card shows it (ScanPhotosCard
 * `progressPart`; 22 Dec 2026, the user's report: it was a second "Step 3" card under the
 * first); ScanUploadCard is it in a card of its own, for a run on a map no longer chosen.
 */
export function ScanUploadProgress({ progress, mapId, error, stoppedEarly, isOwner, canMakeRoom, onMakeRoom, onStop }) {
  const running = progress && progress.stage !== 'done' && !error && !stoppedEarly;
  const handled = progress ? progress.sent + progress.already + progress.failed : 0;
  const share = progress?.total ? Math.round((Math.min(handled, progress.total) / progress.total) * 100) : null;
  return (
    <>
      <div className='grid gap-2' data-scan-stage={progress?.stage}>
        <p role='status' aria-live='polite' className='font-medium'>
          {error ? 'The upload stopped.' : stoppedEarly ? 'Stopped. Run it again to carry on where it stopped.' : running ? 'Uploading…' : progress ? 'Done.' : 'Starting…'}
        </p>
        {share !== null ? <progress max={100} value={share} className='h-3 w-full accent-poster-red' aria-label='Photos uploaded' /> : null}
        {progress ? (
          <ul className='grid gap-0.5 text-sm'>
            <li data-scan-sent={progress.sent}>
              Uploaded: {progress.sent.toLocaleString('en-GB')} of {count(progress.total, 'photo')}
            </li>
            {progress.already ? <li>{count(progress.already, 'photo')} on the map already</li> : null}
            {progress.full ? <li data-scan-full={progress.full}>{count(progress.full, 'photo')} left out: the plan’s photos per country are used</li> : null}
            {progress.failed ? <li>{count(progress.failed, 'photo')} couldn’t be uploaded</li> : null}
          </ul>
        ) : null}
        {progress?.waitingUntil ? <p className='text-sm'>Waiting a little: the site’s limit on uploads. It carries on by itself.</p> : null}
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
      ) : (
        <div className='grid gap-2 sm:auto-cols-fr sm:grid-flow-col'>
          {progress?.full && canMakeRoom ? (
            <Button quiet onClick={onMakeRoom}>
              {isOwner ? 'Make room for more' : 'How to add more'}
            </Button>
          ) : null}
          {mapId ? (
            <Link to={mapPath(mapId)} className='btn-poster text-center'>
              Open the map
            </Link>
          ) : null}
        </div>
      )}
    </>
  );
}

function ScanUploadCard(props) {
  const uid = useId();
  const { progress, error, stoppedEarly } = props;
  const running = progress && progress.stage !== 'done' && !error && !stoppedEarly;
  return (
    <PaperCard strip title={running ? 'Uploading your photos' : 'Your photos'} titleId={`${uid}-title`} kicker='Step 3'>
      <ScanUploadProgress {...props} />
    </PaperCard>
  );
}

export default ScanUploadCard;
