import React, { useId, useMemo } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaCheck } from 'react-icons/fa';
// Hooks
import useModalA11y from '@/hooks/useModalA11y';
import useLandmarks from '@/hooks/useLandmarks';
import useLandmarkMarks from '@/hooks/useLandmarkMarks';
import useSplitUk from '@/hooks/useSplitUk';
import useOneShotPhotos from '@/hooks/useOneShotPhotos';
import { useOneShotsHere } from '@/hooks/useOneShots';
// Components
import Button from '@/components/common/Button';
import EntryStamp from '@/components/passport/EntryStamp';
import LandmarkStamp from '@/components/passport/LandmarkStamp';
import BucketCelebrationPicture from './BucketCelebrationPicture';
import CelebrationConfetti from './CelebrationConfetti';
import CelebrationPass from './CelebrationPass';
import CelebrationRings from './CelebrationRings';
import CelebrationStars from './CelebrationStars';
import CelebrationTick from './CelebrationTick';
import CountryCompletePicture from './CountryCompletePicture';
import CountryLandingPicture from './CountryLandingPicture';
import LandingFlight from './LandingFlight';
import LandmarkModelImage from './LandmarkModelImage';
import LandmarkPhotoPrint from './LandmarkPhotoPrint';
import OneShotPicture from '@/components/oneShots/OneShotPicture';
import OneShotStamp from '@/components/oneShots/OneShotStamp';
import { MedalFace } from '@/components/achievements/CollectionMedal';
// Utils
import { countryName } from '@/utils/map/countries';
import {
  CELEBRATION_KICKERS,
  CELEBRATION_TIMING,
  completionText,
  completionTitle,
  countryCelebrationTitle,
  countryPassWords,
  destinationWords,
  landmarkPassWords,
  passLabel,
  passportPageOf,
} from '@/utils/map/celebrations';
import { formatDay } from '@/utils/functions/dates';
import { formatMomentDate } from '@/utils/moments/momentDates';
import { landmarkPlace } from '@/utils/map/ukNations';
import { modelById, modelForLandmark, modelsForPlace } from '@/utils/map/celebrationModels';
import { ONE_SHOT_BY_KEY } from '@/utils/oneShots/oneShotItems';
import { ONE_SHOTS_NAME, ONE_SHOT_LIST_LABELS, ONE_SHOT_TICK_WORDS, oneShotProgress, progressWords } from '@/utils/oneShots/oneShotWords';
import { oneShotPhotoInfo } from '@/utils/oneShots/oneShotPhotoInfo';
import { bucketProgressWords } from '@/utils/bucketList/bucketWords';

// A One Shot's photo on the dimmed page: a print in a white frame (19 Dec 2026, the user's wish:
// it was the atlas look's cream), dropping in after the camera's flash (24 Dec 2026)
const PHOTO_PRINT = 'celebration-print-drop grid w-60 max-w-full bg-photo-white p-2 shadow-paper shortphone:w-52 lg:nophone:w-72';
// The quiet button's link ("Open passport"), Button's `small` size, as "Carry on" beside it
const SMALL_LINK =
  'btn-paper grid-flow-col justify-center gap-2 text-center [--btn-leading:1.25rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.25rem] [--btn-size:1rem] pointer-coarse:[--btn-pad-y:0.5rem]';
// The stamp (or the medal) on the pass's stub, coming down onto it as a stamp is pressed, last of
// all (styles/celebration.css; when: CELEBRATION_TIMING)
const STUB_STAMP = 'grid celebration-slam-late';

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
 *     Its pass prints "Life's One Shots · Wildlife" along its top, and a gold rubber stamp of its
 *     own (OneShotStamp) comes down on its stub; how far along its list is, in words and as a gold
 *     bar;
 *   - `{ kind: 'bucket', itemId, title, countryCode, landmarkId, photoUrl, progress }`: a bucket
 *     list item ticked off (10 Dec 2026, the user's wish): only what's its own (21 Dec 2026, the
 *     user's wish), the outline of the country it was done in, its landmark's model in front when
 *     there is one, and its photo beside them (BucketCelebrationPicture); how far the list is,
 *     a gold "Done" stamp, and "Share a picture" (`onShare`: "I ticked something off my bucket
 *     list"); no passport stamp and no passport button;
 *   - `{ kind: 'complete', code, total }`: a place completed, every one of its `total` landmarks
 *     stamped (15 Dec 2026, the user's wish: "another animation after the first animation saying
 *     you completed a country. well done. share"), after the landmark's own: "Well done!", its
 *     outline and models, its gold medal coming down on the stub in the stamp's place, and
 *     "Share a picture" (`onShare`: the gold medal's card); no passport button.
 * The picture is the landmark's model, else the map's own photo, else its photo from Wikimedia
 * Commons; a country's is its outline above its models. A country's heading says it: "You
 * visited France!" (24 Nov 2026, the user's wishes). The ticket is a boarding pass for every kind
 * (22 Dec 2026, the user's pick from the design lab: CelebrationPass): the heading in gold
 * capitals, the facts in dashed boxes, and on a stub behind a tear line the stamp, the very one
 * the passport shows (LandmarkStamp, EntryStamp), beside the words and the buttons. "Open
 * passport" goes there. It closes with its stamp, "Carry on", Escape or a press outside it. It
 * has no box to turn it off (24 Nov 2026, the user's wish): Settings, Help, has the switch
 * (`showCelebrations`). On a wide screen the picture and its stars stand beside the ticket,
 * never behind it, the pair in the middle of the screen (4 Dec 2026, the user's wish), and on a
 * phone held sideways (8 Dec 2026, the user's wish); on phones held upright and tablets, above it.
 * A country's and a landmark's are a landing (24 Dec 2026, the user's pick from the celebration
 * lab, /dev/celebration-lab, its 7, and "the same sort of thing for the landmark"): the plane flies
 * in on a dashed flight path and lands in the picture's middle (LandingFlight), where a country
 * waiting in the map's plain land colour takes its own colour from where it lands, its models
 * popping up one by one, bigger (CountryLandingPicture), or a landmark's model or photo pops up;
 * then the stars, confetti falling over the screen (CelebrationConfetti), the pass sliding in and
 * its stamp coming down. A country's picture is taller on a wide screen, for its bigger models;
 * a landmark's model is already as big as its picture can be drawn sharp (320 px). The others
 * open their own way in the same style (24 Dec 2026, the user's wish: "they dont all need the
 * plane landing, but we want the same basic style"): a One Shot with a camera's flash, its print
 * dropping in and its photo developing; a bucket list tick with its picture popping up part by
 * part and a gold tick drawn over it (CelebrationTick); a place completed with its models popping
 * up as it fills with gold to the top (CountryCompletePicture). Each then has its rings
 * (CelebrationRings), confetti, stars, the pass sliding in and its stamp or medal coming down
 * last, each when CELEBRATION_TIMING says.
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
  // A landing (24 Dec 2026): a country marked visited, a landmark stamped
  const isCountry = celebration.kind === 'country';
  // When each part comes in (24 Dec 2026)
  const timing = CELEBRATION_TIMING[celebration.kind];
  const stampStyle = { '--slam-delay': `${timing.stamp}s` };
  // Its stars and confetti, the same each time for the same thing; a place completed bursts its
  // own way, not as its visit did
  const seed = isBucket ? celebration.itemId : isOneShot ? celebration.itemKey : isLandmark ? celebration.landmarkId : isComplete ? `complete-${celebration.code}` : celebration.code;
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

  // The pass: what it prints along its top, its facts in dashed boxes, and its stub's words and
  // stamp (CelebrationPass)
  const label = shot ? `${ONE_SHOTS_NAME} · ${ONE_SHOT_LIST_LABELS[shot.list]}` : passLabel(celebration.kind);
  const landmarksFact = total ? { key: 'landmarks', label: 'Landmarks', value: `${beenTo} of ${total}`, progress: beenTo } : null;
  const shotWhen = isOneShot && celebration.seenOn ? formatMomentDate({ happenedOn: celebration.seenOn, datePrecision: celebration.datePrecision }) : '';
  const facts = (
    isComplete
      ? [
          { key: 'destination', label: 'Destination', value: destinationWords(celebration.code, name) },
          // Its gold medal is on the stub, and its words say so: no fact of its own
          { key: 'landmarks', label: 'Landmarks', value: `${celebration.total} of ${celebration.total} stamped` },
        ]
      : isBucket
        ? [
            bucketCode ? { key: 'where', label: 'Where', value: countryName(bucketCode) } : null,
            bucketLandmark ? { key: 'landmark', label: 'Landmark', value: bucketLandmark.name } : null,
            celebration.progress
              ? { key: 'list', label: 'Your bucket list', value: bucketProgressWords(celebration.progress), progress: celebration.progress.done }
              : null,
          ]
        : isOneShot
          ? [
              shotWhen ? { key: 'when', label: ONE_SHOT_TICK_WORDS[shot?.list] || ONE_SHOT_TICK_WORDS.WILDLIFE, value: shotWhen } : null,
              celebration.countryCode ? { key: 'where', label: 'Where', value: countryName(celebration.countryCode) } : null,
              shotProgress
                ? {
                    key: 'list',
                    label: ONE_SHOT_LIST_LABELS[shot.list],
                    value: `${progressWords(shot.list, shotProgress)} ticked`,
                    progress: shotProgress.have,
                    bar: Math.round((100 * shotProgress.have) / Math.max(1, shotProgress.total)),
                    wide: true,
                    boxProps: { 'data-celebration-tally': '' },
                  }
                : null,
            ]
          : isLandmark
            ? [
                place ? { key: 'destination', label: 'Destination', value: destinationWords(place, placeName) } : null,
                { key: 'stamped', label: 'Stamped', value: formatDay(celebration.stampedOn) || 'Today' },
                landmarksFact,
                place ? { key: 'passport', label: 'Passport', value: passportPageOf(placeName, { capital: true }) } : null,
              ]
            : [
                { key: 'destination', label: 'Destination', value: destinationWords(celebration.code, name) },
                { key: 'first', label: 'First went', value: celebration.firstVisitedOn ? formatDay(celebration.firstVisitedOn) : 'Not dated yet' },
                landmarksFact,
                { key: 'passport', label: 'Passport', value: 'A page of its own' },
              ]
  ).filter(Boolean);
  const words = isComplete
    ? completionText(name, celebration.total)
    : isBucket
      ? 'Ticked off your bucket list.'
      : isOneShot
        ? `Ticked in ${ONE_SHOTS_NAME}.`
        : isLandmark
          ? landmarkPassWords(placeName, celebration.newPlace ? countryName(celebration.newPlace) : '')
          : countryPassWords(celebration.status);

  // The stamp coming down on the stub: the passport's own, else a One Shot's, a bucket list's
  // "Done", or a place's gold medal. Decorative: the words say it all
  const stamp = isComplete ? (
    <div aria-hidden='true' className={`${STUB_STAMP} justify-items-center`} style={stampStyle} data-celebration-medal='gold'>
      <MedalFace tier='gold' earned large className='-rotate-6' />
    </div>
  ) : isBucket ? (
    <div aria-hidden='true' className={`${STUB_STAMP} justify-items-center`} style={stampStyle} data-celebration-bucket-stamp=''>
      <span className='grid size-24 -rotate-12 place-items-center content-center gap-1 rounded-full border-[6px] border-double border-atlas-gold text-atlas-gold sideways:size-20'>
        <FaCheck className='size-7' />
        <span className='text-xs font-bold uppercase tracking-widest'>Done</span>
      </span>
    </div>
  ) : shot ? (
    <div aria-hidden='true' className={STUB_STAMP} style={stampStyle} data-celebration-one-shot-stamp=''>
      <OneShotStamp list={shot.list} />
    </div>
  ) : isOneShot ? null : (
    <div aria-hidden='true' className={STUB_STAMP} style={stampStyle} data-celebration-stamp=''>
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
  );

  return (
    <div
      className='fixed inset-0 z-60 grid grid-rows-[minmax(0,1fr)] place-items-center overflow-hidden bg-scrim px-4 py-6 sideways:py-3 shortphone:py-3'
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      {/* Darker than other dialogs' backdrop, so the picture and its stars stand out */}
      <div aria-hidden='true' className='pointer-events-none absolute inset-0 bg-scrim' />
      {/* Confetti falling over the whole screen behind the picture and the ticket */}
      <CelebrationConfetti seed={seed} start={timing.confetti} />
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
            ticket, "there is space for both"): a print (PHOTO_PRINT) is about 12.75rem tall. On a
            short one 12rem, its prints smaller, so the boarding pass under it is whole */}
        <div
          aria-hidden='true'
          inert
          className={`relative grid h-56 w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center sideways:h-52 shortphone:h-48 nophone:h-52 ${
            isCountry || isComplete ? 'lg:nophone:h-[26rem]' : 'lg:nophone:h-72'
          }`}
          data-celebration-picture=''
        >
          {/* A place completed bursts its own way, not as its visit did */}
          <CelebrationStars seed={seed} start={timing.stars} />
          {isBucket ? (
            // Its picture popping up part by part, then ticked off: a gold tick drawn over it
            <div className='relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center' data-celebration-ticking=''>
              <BucketCelebrationPicture
                code={bucketCode}
                name={bucketCode ? countryName(bucketCode) : ''}
                model={bucketModel}
                photoUrl={celebration.photoUrl || null}
              />
              <CelebrationTick />
              <CelebrationRings at={timing.rings} />
            </div>
          ) : isOneShot ? (
            // The camera's flash, then its print dropping in, its photo developing from white
            <div className='relative grid h-full place-items-center' data-celebration-shot=''>
              <span className='celebration-flash pointer-events-none absolute left-1/2 top-1/2 size-48 -translate-1/2 rounded-full bg-photo-white blur-2xl' data-celebration-flash='' />
              <span className={`${PHOTO_PRINT} -rotate-2`} data-celebration-print=''>
                {/* The map's own photo of it, when the tick has one; else its photo from Commons */}
                {celebration.photoUrl ? (
                  <img src={celebration.photoUrl} alt='' className='celebration-develop block aspect-[4/3] w-full object-cover' referrerPolicy='no-referrer' />
                ) : (
                  <OneShotPicture photo={shotPhoto} className='celebration-develop aspect-[4/3] w-full' />
                )}
              </span>
              <CelebrationRings at={timing.rings} />
            </div>
          ) : isLandmark ? (
            // The plane lands where its model or photo then pops up
            <div className='relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center' data-celebration-landing='landmark'>
              {model ? (
                <div className='celebration-pop-late relative grid h-full min-h-0 max-w-full place-items-center'>
                  <LandmarkModelImage model={model} height={11} className='h-full! max-w-full! object-contain' />
                </div>
              ) : landmark ? (
                <div className='celebration-pop-late relative grid h-full place-items-center'>
                  {/* Smaller below lg (but a phone held upright), so the print and its credit fit
                      the picture's box whole */}
                  <LandmarkPhotoPrint slug={landmark.slug} photoUrl={celebration.photoUrl} pop={false} width='w-52 sideways:w-48 shortphone:w-44 nophone:w-48 lg:nophone:w-72' />
                </div>
              ) : null}
              <LandingFlight />
            </div>
          ) : isCountry ? (
            <CountryLandingPicture code={celebration.code} name={name} models={countryModels} />
          ) : (
            <CountryCompletePicture code={celebration.code} name={name} models={countryModels} />
          )}
        </div>

        <CelebrationPass
          label={label}
          labelProps={shot ? { 'data-celebration-list': shot.list } : {}}
          kicker={kicker}
          heading={heading}
          titleId={titleId}
          textId={textId}
          words={words}
          facts={facts}
          stamp={stamp}
          onClose={onClose}
          className='celebration-pass-in'
          buttons={
            <>
              {/* A bucket list item: "Share a picture" (the user's wish: "a special share option
                  for i completed a item"); a place completed: of its gold medal (15 Dec 2026, the
                  user's wish: "well done. share") */}
              {canShare ? (
                <Button small quiet onClick={onShare}>
                  Share a picture
                </Button>
              ) : null}
              {/* To the place's own page: the passport opens from its cover straight to it
                  (24 Nov 2026, the user's wish), a landmark's the page its stamp is on */}
              {showPassport ? (
                <Link to={passportHref} state={place ? { openAt: place } : undefined} className={SMALL_LINK}>
                  Open passport
                </Link>
              ) : null}
              <Button small onClick={onClose}>
                Carry on
              </Button>
            </>
          }
          after={
            onSkipRest && waiting > 0 ? (
              <div className='grid' data-celebration-skip={waiting}>
                <Button small quiet onClick={onSkipRest}>
                  Skip the other {waiting}
                </Button>
              </div>
            ) : null
          }
        />
      </div>
    </div>
  );
}

export default CelebrationDialog;
