import React, { useId, useMemo } from 'react';
import { Link } from 'react-router-dom';
// Hooks
import useModalA11y from '@/hooks/useModalA11y';
import useLandmarks from '@/hooks/useLandmarks';
import useLandmarkMarks from '@/hooks/useLandmarkMarks';
import useSplitUk from '@/hooks/useSplitUk';
import useOneShotPhotos from '@/hooks/useOneShotPhotos';
import { useOneShotsHere } from '@/hooks/useOneShots';
// Components
import Button from '@/components/common/Button';
import CloseStamp from '@/components/common/CloseStamp';
import EntryStamp from '@/components/passport/EntryStamp';
import LandmarkStamp from '@/components/passport/LandmarkStamp';
import BucketCelebrationPicture from './BucketCelebrationPicture';
import CelebrationStars from './CelebrationStars';
import CountryCelebrationPicture from './CountryCelebrationPicture';
import LandmarkModelImage from './LandmarkModelImage';
import LandmarkPhotoPrint from './LandmarkPhotoPrint';
import OneShotPicture from '@/components/oneShots/OneShotPicture';
import OneShotStamp from '@/components/oneShots/OneShotStamp';
import { MedalFace } from '@/components/achievements/CollectionMedal';
// Utils
import { countryName } from '@/utils/map/countries';
import { CELEBRATION_KICKERS, completionText, completionTitle, countryCelebrationText, countryCelebrationTitle } from '@/utils/map/celebrations';
import { landmarkPlace } from '@/utils/map/ukNations';
import { modelById, modelForLandmark, modelsForPlace } from '@/utils/map/celebrationModels';
import { ONE_SHOT_BY_KEY } from '@/utils/oneShots/oneShotItems';
import { ONE_SHOTS_NAME, ONE_SHOT_LIST_LABELS, oneShotProgress, progressWords, tickedWords } from '@/utils/oneShots/oneShotWords';
import { oneShotPhotoInfo } from '@/utils/oneShots/oneShotPhotoInfo';
import { bucketProgressWords } from '@/utils/bucketList/bucketWords';

// A photo on the dimmed page (a One Shot's, a bucket list tick's): a print in a white frame (19 Dec
// 2026, the user's wish: it was the atlas look's cream), popping up as it shows
const PHOTO_PRINT = 'grid w-60 max-w-full bg-photo-white p-2 shadow-paper motion-safe:animate-model-pop lg:nophone:w-72';

/**
 * The celebration (24 Nov 2026, the user's wish): stars bursting out, the place's little 3D
 * model popping up, and its passport stamp coming down on a ticket that says so. MapExperience
 * opens it when the passport gains something by the viewer's own hand:
 *   - `{ kind: 'landmark', landmarkId, stampedOn, photoUrl, newPlace, modelId }`: a landmark
 *     stamped for the first time, ticked "been here" (`photoUrl` null) or a photo's match
 *     confirmed (that photo's picture). `newPlace`: the country (or nation) the tick marked
 *     visited too; `modelId`: ticked on that landmark model's card (a country's own map), so
 *     the celebration shows that model;
 *   - `{ kind: 'country', code, status, firstVisitedOn }`: a country (or a special place, a
 *     region, a UK nation) marked visited or lived in from its ticket: its page in the passport;
 *   - `{ kind: 'oneShot', itemKey, seenOn, datePrecision, countryCode, photoUrl }`: an item of
 *     Life's One Shots ticked for the first time (24 Nov 2026): its photo, and how far along its
 *     list is; no passport stamp and no passport button (the user: nothing in the passport yet).
 *     Its card a ticket since 20 Dec 2026 (the user's wish: it "doesnt look great"): "Life's One
 *     Shots · Wildlife" printed over "Seen it!" and its name, when and where it was seen, a gold
 *     rubber stamp of its own coming down beside them (OneShotStamp), and under a dashed tear line
 *     how far along its list is, in words and as a gold bar;
 *   - `{ kind: 'bucket', itemId, title, countryCode, landmarkId, photoUrl, progress }`: a bucket
 *     list item ticked off (10 Dec 2026, the user's wish): only what's its own (21 Dec 2026, the
 *     user's wish), the outline of the country it was done in, its landmark's model in front when
 *     there is one, and its photo beside them (BucketCelebrationPicture); how far the list is and
 *     its next reward, and "Share a picture" (`onShare`: "I ticked something off my bucket
 *     list"); no stamp and no passport button;
 *   - `{ kind: 'complete', code, total }`: a place completed, every one of its `total` landmarks
 *     stamped (15 Dec 2026, the user's wish: "another animation after the first animation saying
 *     you completed a country. well done. share"), after the landmark's own: "Well done!", its
 *     outline and models, its gold medal coming down on the ticket in the stamp's place, and
 *     "Share a picture" (`onShare`: the gold medal's card); no passport button.
 * The picture is the landmark's model, else the map's own photo, else its photo from Wikimedia
 * Commons; a country's is its outline above its models. A country's heading says it: "You
 * visited France!", and its words name it (24 Nov 2026, the user's wishes). The stamp is the
 * very one the passport shows (LandmarkStamp, EntryStamp). "Open passport" goes there. It
 * closes with its stamp, "Carry on", Escape or a press outside it. It has no box to turn it off
 * (24 Nov 2026, the user's wish): Settings, Help, has the switch (`showCelebrations`). On a
 * wide screen the picture and its stars stand beside the ticket, never behind it, the pair in
 * the middle of the screen (4 Dec 2026, the user's wish), and on a phone held sideways (8 Dec
 * 2026, the user's wish); on phones held upright and tablets, above it.
 * The photo scan (22 Dec 2026, the user's wish: a country it adds plays its celebration) gives
 * no `passportHref` (leaving would lose the scan: no passport button) and, with more queued
 * behind this one (`waiting`), `onSkipRest`: "Skip the other 4".
 */
function CelebrationDialog({ celebration, passportHref, onShare = null, onClose, waiting = 0, onSkipRest = null }) {
  const titleId = useId();
  const textId = useId();
  const dialogRef = useModalA11y(onClose);
  const splitUk = useSplitUk();
  const marks = useLandmarkMarks();
  const isLandmark = celebration.kind === 'landmark';
  // Life's One Shots (24 Nov 2026): an item ticked for the first time
  const isOneShot = celebration.kind === 'oneShot';
  // A bucket list item ticked off (10 Dec 2026)
  const isBucket = celebration.kind === 'bucket';
  // A place completed (15 Dec 2026): its gold medal in the stamp's place
  const isComplete = celebration.kind === 'complete';
  // Neither is in the passport: no stamp and no passport button
  const noStamp = isOneShot || isBucket;
  // Shared as a picture (`onShare`): a bucket list item ticked off, a place completed
  const canShare = (isBucket || isComplete) && Boolean(onShare);
  // To the passport: a landmark's or a country's, where the page gives the way
  const showPassport = !noStamp && !isComplete && Boolean(passportHref);
  const shot = isOneShot ? ONE_SHOT_BY_KEY.get(celebration.itemKey) : null;
  const shotPhotos = useOneShotPhotos({ enabled: isOneShot });
  const shotPhoto = shot ? oneShotPhotoInfo(shotPhotos, shot.key) : null;
  const { oneShots: ticks } = useOneShotsHere();

  // The landmark (its name, slug, item and place) from the session's list, which its card or
  // the photo's landmark list has already loaded; a bucket list tick's too, for its model (the
  // tick form's landmark list loaded it)
  const bucketLandmarkId = isBucket ? celebration.landmarkId || null : null;
  const { landmarks } = useLandmarks(null, { enabled: isLandmark || Boolean(bucketLandmarkId) });
  const landmark = isLandmark ? landmarks.find((l) => l.id === celebration.landmarkId) || null : null;
  const bucketLandmark = bucketLandmarkId ? landmarks.find((l) => l.id === bucketLandmarkId) || null : null;
  // Where it is: a UK landmark's nation on a map that splits the UK. A place completed says how
  // many in its words, so it counts none here
  const place = noStamp || isComplete ? null : isLandmark ? (landmark ? landmarkPlace(landmark, splitUk) : null) : celebration.code;
  const { landmarks: placeLandmarks } = useLandmarks(place, { enabled: Boolean(place) });
  // How many of the place's landmarks the map has been to now (this one included, before the
  // map's own reply catches up)
  const beenTo = useMemo(() => {
    const been = new Set([...marks.stamped, ...marks.ticked]);
    if (isLandmark) been.add(celebration.landmarkId);
    return placeLandmarks.filter((l) => been.has(l.id)).length;
  }, [marks, placeLandmarks, isLandmark, celebration.landmarkId]);

  const name = isBucket ? celebration.title || '' : isOneShot ? shot?.name || '' : isLandmark ? landmark?.name || '' : countryName(celebration.code);
  // A country's heading says it all ("You visited France!"): no words over it
  const kicker = isComplete
    ? CELEBRATION_KICKERS.complete
    : isBucket
      ? CELEBRATION_KICKERS.bucket
      : isOneShot
        ? CELEBRATION_KICKERS[shot?.list === 'JOURNEYS' ? 'done' : 'seen']
        : isLandmark
          ? CELEBRATION_KICKERS.landmark
          : '';
  const heading = isComplete ? completionTitle(name) : noStamp || isLandmark ? name : countryCelebrationTitle(name, celebration.status);
  // Life's One Shots: how far along its list is (this one included)
  const shotProgress = shot ? oneShotProgress(ticks.some((t) => t.itemKey === shot.key) ? ticks : [...ticks, { itemKey: shot.key }])[shot.list] : null;
  // The model whose card the tick was on (a country's own map), else the landmark's own
  const model = isLandmark ? modelById(celebration.modelId) || modelForLandmark(landmark) : null;
  // A bucket list tick shows only what's its own (21 Dec 2026, the user's wish): the country it
  // was done in, its landmark's model, its photo. Never the country's other models
  const bucketCode = isBucket ? celebration.countryCode || null : null;
  const bucketModel = bucketLandmark ? modelForLandmark(bucketLandmark) : null;
  const countryModels = useMemo(() => (isLandmark || isBucket ? [] : modelsForPlace(celebration.code)), [isLandmark, isBucket, celebration.code]);
  const placeName = place ? countryName(place) : '';
  const total = placeLandmarks.length;

  return (
    <div
      className='fixed inset-0 z-60 grid grid-rows-[minmax(0,1fr)] place-items-center overflow-hidden bg-scrim px-4 py-6 sideways:py-3'
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      {/* Darker than other dialogs' backdrop, so the picture and its stars stand out */}
      <div aria-hidden='true' className='pointer-events-none absolute inset-0 bg-scrim' />
      <div
        ref={dialogRef}
        role='dialog'
        aria-modal='true'
        aria-labelledby={titleId}
        aria-describedby={textId}
        data-celebration={celebration.kind}
        className='grid max-h-full w-full max-w-sm grid-rows-[auto_minmax(0,1fr)] justify-items-center lg:nophone:w-auto lg:nophone:max-w-none lg:nophone:grid-cols-[30rem_24rem] lg:nophone:grid-rows-[minmax(0,1fr)] lg:nophone:items-center lg:nophone:gap-x-4 min-[70rem]:nophone:[zoom:1.2] sideways:w-auto sideways:max-w-full sideways:grid-cols-[minmax(0,20rem)_minmax(0,24rem)] sideways:grid-rows-[minmax(0,1fr)] sideways:items-center sideways:gap-x-4'
      >
        {/* The picture on the dimmed page, the stars bursting out round it. On a wide screen
            (4 Dec 2026, the user's wish) it stands beside the ticket, the pair in the middle of
            the screen: its column (30rem) holds the whole burst, the stars reaching 15rem from
            its middle at most (burstStars), so none of it passes behind the ticket. Both 20%
            bigger (the user's wish, the same day) once the screen has room for the pair at that
            size: 1.2 × 55rem is 66rem, with the screen's padding 68rem, so from 70rem wide.
            A phone held sideways has them side by side too (8 Dec 2026, the user's wish: stacked,
            the ticket's buttons ran past the screen's foot), the picture's column 20rem */}
        {/* One cell as tall as the box (not its content), so the picture fits it. On a phone held
            upright 14rem (19 Dec 2026, the user's report: at 11rem a photo's print ran under the
            ticket, "there is space for both"): a print (PHOTO_PRINT) is about 12.75rem tall */}
        <div
          aria-hidden='true'
          className='relative grid h-56 w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center sideways:h-52 nophone:h-52 lg:nophone:h-72'
          data-celebration-picture=''
        >
          {/* A place completed bursts its own way, not as its visit did */}
          <CelebrationStars
            seed={isBucket ? celebration.itemId : isOneShot ? celebration.itemKey : isLandmark ? celebration.landmarkId : isComplete ? `complete-${celebration.code}` : celebration.code}
          />
          {isBucket ? (
            <BucketCelebrationPicture
              code={bucketCode}
              name={bucketCode ? countryName(bucketCode) : ''}
              model={bucketModel}
              photoUrl={celebration.photoUrl || null}
            />
          ) : isOneShot ? (
            <div className='relative grid h-full place-items-center'>
              <span className={`${PHOTO_PRINT} -rotate-2`} data-celebration-print=''>
                {/* The map's own photo of it, when the tick has one; else its photo from Commons */}
                {celebration.photoUrl ? (
                  <img src={celebration.photoUrl} alt='' className='block aspect-[4/3] w-full object-cover' referrerPolicy='no-referrer' />
                ) : (
                  <OneShotPicture photo={shotPhoto} className='aspect-[4/3] w-full' />
                )}
              </span>
            </div>
          ) : isLandmark ? (
            model ? (
              <LandmarkModelImage model={model} height={11} className='relative h-full! max-w-full! object-contain motion-safe:animate-model-pop' />
            ) : landmark ? (
              <div className='relative grid h-full place-items-center'>
                {/* Smaller below lg (but a phone held upright), so the print and its credit fit
                    the picture's box whole */}
                <LandmarkPhotoPrint slug={landmark.slug} photoUrl={celebration.photoUrl} width='w-52 sideways:w-48 nophone:w-48 lg:nophone:w-72' />
              </div>
            ) : null
          ) : (
            <div className='relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] lg:nophone:max-w-80'>
              <CountryCelebrationPicture code={celebration.code} name={name} models={countryModels} />
            </div>
          )}
        </div>

        <div
          className='ticket-edge relative grid max-h-full w-full grid-rows-[minmax(0,1fr)] overflow-hidden rounded-xl bg-paper-cream text-colour4 shadow-paper'
          data-celebration-ticket=''
        >
          {/* Never scrolls (25 Nov 2026, the user's wish: "there should be no scrollbars on any of
              this"; the screen has room): the stamp waits to come down at 2.4× its size
              (stamp-slam), which gave a scrolling box a scrollbar each way as it opened. What
              passes the ticket's edge is cut off by the ticket (overflow-hidden), with no bar. */}
          <div className='grid min-h-0 content-start gap-4 px-5 pb-5 pt-4' data-celebration-body=''>
            {/* The words from the top, the close stamp in the corner beside them with the passport
                stamp under it (25 Nov 2026, the user's wish: a country's has no kicker, and its close
                stamp stood on a row of its own). A One Shot has no passport stamp (24 Nov 2026, the
                user: nothing in the passport yet) */}
            {/* A One Shot's ticket says what it's from on a row of its own, as a boarding pass prints
                its airline, the close stamp at its end */}
            {shot ? (
              <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3'>
                <p className='text-2xs uppercase tracking-xl text-atlas-gold-muted' data-celebration-list={shot.list}>
                  {ONE_SHOTS_NAME} · {ONE_SHOT_LIST_LABELS[shot.list]}
                </p>
                <CloseStamp label='Close' onClick={onClose} small />
              </div>
            ) : null}
            <div
              className={`grid items-start gap-3 ${isBucket ? 'grid-cols-[minmax(0,1fr)_auto]' : isComplete ? 'grid-cols-[minmax(0,1fr)_8rem]' : 'grid-cols-[minmax(0,1fr)_7.5rem]'}`}
            >
              <div className='grid content-start gap-2'>
                {kicker ? <p className='font-travel text-lg uppercase tracking-wide text-poster-red-deep'>{kicker}</p> : null}
                <h2
                  id={titleId}
                  className={`font-travel leading-tight text-colour6 [overflow-wrap:anywhere] ${isOneShot ? 'text-3xl font-bold' : 'text-2xl'}`}
                >
                  {heading}
                </h2>
                <p id={textId} className='text-sm'>
                  {isComplete ? (
                    completionText(name, celebration.total)
                  ) : isBucket ? (
                    <>Ticked off your bucket list.</>
                  ) : isOneShot ? (
                    tickedWords(shot?.list, celebration)
                  ) : isLandmark ? (
                    <>
                      Stamped in your passport.
                      {celebration.newPlace ? ` ${countryName(celebration.newPlace)} is on your map now, with its own page.` : ''}
                    </>
                  ) : (
                    countryCelebrationText(name, celebration.status, Boolean(celebration.firstVisitedOn))
                  )}
                </p>
              </div>
              <div className='grid justify-items-end gap-1'>
                {shot ? null : <CloseStamp label='Close' onClick={onClose} small />}
                {/* The stamp as the passport has it, pressed down onto the ticket. Room above it
                    (pt-3): tilted up to 10°, a 7.5rem stamp's top corner rises about 10px (24 Nov
                    2026, the user's report: Mongolia's was cut off) */}
                {/* A place completed: its gold medal comes down as a stamp does */}
                {/* A One Shot: its own gold rubber stamp, never a passport's */}
                {shot ? (
                  <div aria-hidden='true' className='grid justify-self-stretch pt-1 motion-safe:animate-stamp-slam' data-celebration-one-shot-stamp=''>
                    <OneShotStamp list={shot.list} />
                  </div>
                ) : null}
                {isComplete ? (
                  <div aria-hidden='true' className='grid justify-self-stretch justify-items-center pt-3 motion-safe:animate-stamp-slam' data-celebration-medal='gold'>
                    <MedalFace tier='gold' earned large className='-rotate-6' />
                  </div>
                ) : null}
                {noStamp || isComplete ? null : (
                <div aria-hidden='true' className='grid justify-self-stretch pt-3 motion-safe:animate-stamp-slam' data-celebration-stamp=''>
                  {isLandmark ? (
                    landmark ? (
                      <LandmarkStamp
                        stamp={{
                          landmarkId: landmark.id,
                          name: landmark.name,
                          isUnesco: landmark.isUnesco,
                          stampedOn: celebration.stampedOn,
                          ticked: !celebration.photoUrl,
                          photo: celebration.photoUrl ? { thumbUrl: celebration.photoUrl } : null,
                        }}
                        countryCode={place}
                      />
                    ) : null
                  ) : (
                    <EntryStamp countryCode={celebration.code} status={celebration.status} enteredOn={celebration.firstVisitedOn} />
                  )}
                </div>
                )}
              </div>
            </div>

            {isBucket && celebration.progress ? (
              <p className='text-sm font-medium' data-celebration-progress={celebration.progress.done}>
                {bucketProgressWords(celebration.progress)}.
              </p>
            ) : null}
            {/* How far along its list is, under a dashed tear line across the ticket: in words,
                then a gold bar */}
            {shotProgress ? (
              <div className='-mx-5 grid gap-2 border-t border-dashed border-atlas-gold-muted px-5 pt-4' data-celebration-tally=''>
                <p className='text-sm font-medium' data-celebration-progress={shotProgress.have}>
                  {progressWords(shot.list, shotProgress)} ticked.
                </p>
                <span aria-hidden='true' className='grid h-2.5 overflow-hidden rounded-full border border-atlas-gold-muted bg-atlas-deep/50' data-celebration-bar=''>
                  <span
                    className='h-full rounded-full bg-atlas-gold'
                    style={{ width: `${Math.round((100 * shotProgress.have) / Math.max(1, shotProgress.total))}%` }}
                  />
                </span>
              </div>
            ) : null}
            {total ? (
              <p className='text-sm font-medium' data-celebration-progress={beenTo}>
                {isLandmark
                  ? `Been to ${beenTo} of ${total} landmarks in ${placeName}.`
                  : beenTo
                    ? `Been to ${beenTo} of its ${total} landmarks: tick the others you’ve seen on its ticket.`
                    : `${total} ${total === 1 ? 'landmark' : 'landmarks'} to collect there: tick the ones you’ve seen on its ticket.`}
              </p>
            ) : null}

            {/* A One Shot isn't in the passport (yet): "Carry on" alone */}
            {/* A bucket list item: "Share a picture" (the user's wish: "a special share option for
                i completed a item") beside "Carry on" */}
            {/* A place completed: "Share a picture" of its gold medal (15 Dec 2026, the user's
                wish: "well done. share") beside "Carry on" */}
            <div className={`grid gap-2 ${canShare || showPassport ? 'grid-cols-[minmax(0,1fr)_auto]' : ''}`}>
              {canShare ? (
                <Button quiet onClick={onShare}>
                  Share a picture
                </Button>
              ) : null}
              {/* To the place's own page: the passport opens from its cover straight to it
                  (24 Nov 2026, the user's wish), a landmark's the page its stamp is on */}
              {!showPassport ? null : (
                <Link
                  to={passportHref}
                  state={place ? { openAt: place } : undefined}
                  className='btn-paper grid-flow-col justify-center gap-2 text-center [--btn-leading:1.25rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.375rem] [--btn-size:1rem]'
                >
                  Open passport
                </Link>
              )}
              <Button onClick={onClose}>Carry on</Button>
            </div>
            {onSkipRest && waiting > 0 ? (
              <div className='grid' data-celebration-skip={waiting}>
                <Button small quiet onClick={onSkipRest}>
                  Skip the other {waiting}
                </Button>
              </div>
            ) : null}
          </div>
        </div>
      </div>
    </div>
  );
}

export default CelebrationDialog;
