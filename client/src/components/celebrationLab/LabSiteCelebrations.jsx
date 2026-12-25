import React, { useMemo } from 'react';
// Icons
import { FaCheck } from 'react-icons/fa';
// Styles
import '@/styles/celebration.css';
// Hooks
import useLandmarkPhotos from '@/hooks/useLandmarkPhotos';
import useOneShotPhotos from '@/hooks/useOneShotPhotos';
// Components
import Button from '@/components/common/Button';
import LandmarkStamp from '@/components/passport/LandmarkStamp';
import BucketCelebrationPicture from '@/components/map/celebration/BucketCelebrationPicture';
import CelebrationConfetti from '@/components/map/celebration/CelebrationConfetti';
import CelebrationPass from '@/components/map/celebration/CelebrationPass';
import CelebrationRings from '@/components/map/celebration/CelebrationRings';
import CelebrationStars from '@/components/map/celebration/CelebrationStars';
import CelebrationTick from '@/components/map/celebration/CelebrationTick';
import CountryCompletePicture from '@/components/map/celebration/CountryCompletePicture';
import LandmarkPinDrop from '@/components/map/celebration/LandmarkPinDrop';
import OneShotGlint from '@/components/map/celebration/OneShotGlint';
import LabOneShotPicture from './LabOneShotPictures';
import OneShotStamp from '@/components/oneShots/OneShotStamp';
import { MedalFace } from '@/components/achievements/CollectionMedal';
// Utils
import { countryName } from '@/utils/map/countries';
import {
  CELEBRATION_KICKERS,
  CELEBRATION_TIMING,
  completionText,
  completionTitle,
  destinationWords,
  landmarkPassWords,
  passLabel,
  passportPageOf,
} from '@/utils/map/celebrations';
import { modelsForPlace } from '@/utils/map/celebrationModels';
import { landmarkPhotoInfo } from '@/utils/map/landmarkPhotoInfo';
import { ONE_SHOTS, ONE_SHOT_BY_KEY } from '@/utils/oneShots/oneShotItems';
import { ONE_SHOTS_NAME, ONE_SHOT_LIST_LABELS, ONE_SHOT_TICK_WORDS, oneShotProgress, progressWords } from '@/utils/oneShots/oneShotWords';
import { oneShotPhotoInfo } from '@/utils/oneShots/oneShotPhotoInfo';
import { bucketProgressWords } from '@/utils/bucketList/bucketWords';

// The map's own (CelebrationDialog): the stamp coming down on the stub
const STUB_STAMP = 'grid celebration-slam-late';
// The day each was ticked, as the pass prints it
const LAB_DAY = '2026-12-24';
// A bucket list as far along as one might be
const LAB_BUCKET = { items: 12, done: 5 };

// One of the place's own One Shots, else the leopard
function shotFor(code) {
  return ONE_SHOTS.find((shot) => shot.countries?.includes(code)) || ONE_SHOT_BY_KEY.get('leopard');
}

// The picture and the pass's words for one kind in `code`; `tryOut`, a new try for a One Shot's
function useSiteCelebration(kind, code, tryOut) {
  const landmarkPhotos = useLandmarkPhotos();
  const shotPhotos = useOneShotPhotos({ enabled: kind === 'oneShot' });
  const allModels = useMemo(() => modelsForPlace(code, Infinity), [code]);
  const name = countryName(code);
  const model = allModels[0] || null;
  const timing = CELEBRATION_TIMING[kind];
  const stampStyle = { '--slam-delay': `${timing.stamp}s` };

  if (kind === 'landmark') {
    return {
      seed: model?.landmark || code,
      timing,
      tall: false,
      phoneTall: true,
      label: passLabel('landmark'),
      kicker: CELEBRATION_KICKERS.landmark,
      heading: model?.name || name,
      words: landmarkPassWords(name, ''),
      facts: [
        { key: 'destination', label: 'Destination', value: destinationWords(code, name) },
        { key: 'stamped', label: 'Stamped', value: 'Today' },
        { key: 'landmarks', label: 'Landmarks', value: `1 of ${allModels.length}`, progress: 1 },
        { key: 'passport', label: 'Passport', value: passportPageOf(name, { capital: true }) },
      ],
      stamp: model ? (
        <div aria-hidden='true' className={STUB_STAMP} style={stampStyle}>
          <LandmarkStamp
            stamp={{ landmarkId: model.landmark || model.id, name: model.name, isUnesco: true, stampedOn: LAB_DAY, ticked: true, photo: null }}
            countryCode={code}
          />
        </div>
      ) : null,
      passport: true,
      picture: <LandmarkPinDrop model={model} />,
    };
  }

  if (kind === 'oneShot') {
    const shot = shotFor(code);
    const progress = oneShotProgress([{ itemKey: shot.key }])[shot.list];
    return {
      seed: shot.key,
      tall: false,
      label: `${ONE_SHOTS_NAME} · ${ONE_SHOT_LIST_LABELS[shot.list]}`,
      kicker: CELEBRATION_KICKERS[shot.list === 'JOURNEYS' ? 'done' : 'seen'],
      heading: shot.name,
      words: `Ticked in ${ONE_SHOTS_NAME}.`,
      facts: [
        { key: 'when', label: ONE_SHOT_TICK_WORDS[shot.list] || ONE_SHOT_TICK_WORDS.WILDLIFE, value: 'December 2026' },
        { key: 'where', label: 'Where', value: name },
        {
          key: 'list',
          label: ONE_SHOT_LIST_LABELS[shot.list],
          value: `${progressWords(shot.list, progress)} ticked`,
          progress: progress.have,
          bar: Math.round((100 * progress.have) / Math.max(1, progress.total)),
          wide: true,
        },
      ],
      stamp: (
        <div aria-hidden='true' className={STUB_STAMP} style={stampStyle}>
          <OneShotStamp list={shot.list} />
        </div>
      ),
      share: false,
      // 6 to 9: a new try for its opening, its confetti and stars when it comes (ONE_SHOT_LAB_TRIES)
      timing: tryOut ? { ...timing, confetti: tryOut.confetti, stars: tryOut.stars } : timing,
      picture: tryOut ? (
        <LabOneShotPicture look={tryOut.look} photo={oneShotPhotoInfo(shotPhotos, shot.key)} />
      ) : (
        <OneShotGlint photo={oneShotPhotoInfo(shotPhotos, shot.key)} />
      ),
    };
  }

  if (kind === 'bucket') {
    // The place's biggest landmark with a photo of its own, for all three parts; else its biggest
    const photoModel = allModels.find((m) => landmarkPhotoInfo(landmarkPhotos, m.id)) || model;
    const photo = photoModel ? landmarkPhotoInfo(landmarkPhotos, photoModel.id) : null;
    return {
      seed: `bucket-${code}`,
      tall: false,
      label: passLabel('bucket'),
      kicker: CELEBRATION_KICKERS.bucket,
      heading: photoModel ? `See ${photoModel.name}` : `Go to ${name}`,
      words: 'Ticked off your bucket list.',
      facts: [
        { key: 'where', label: 'Where', value: name },
        photoModel ? { key: 'landmark', label: 'Landmark', value: photoModel.name } : null,
        { key: 'list', label: 'Your bucket list', value: bucketProgressWords(LAB_BUCKET), progress: LAB_BUCKET.done },
      ].filter(Boolean),
      stamp: (
        <div aria-hidden='true' className={`${STUB_STAMP} justify-items-center`} style={stampStyle}>
          <span className='grid size-24 -rotate-12 place-items-center content-center gap-1 rounded-full border-[6px] border-double border-atlas-gold text-atlas-gold sideways:size-20'>
            <FaCheck className='size-7' />
            <span className='text-xs font-bold uppercase tracking-widest'>Done</span>
          </span>
        </div>
      ),
      share: true,
      picture: (
        <div className='relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center'>
          <BucketCelebrationPicture code={code} name={name} model={photoModel} photoUrl={photo?.webp || null} />
          <CelebrationTick />
          <CelebrationRings at={timing.rings} />
        </div>
      ),
    };
  }

  // A place completed: every one of its landmarks stamped
  const models = allModels.slice(0, 3);
  return {
    seed: `complete-${code}`,
    tall: true,
    label: passLabel('complete'),
    kicker: CELEBRATION_KICKERS.complete,
    heading: completionTitle(name),
    words: completionText(name, allModels.length),
    facts: [
      { key: 'destination', label: 'Destination', value: destinationWords(code, name) },
      { key: 'landmarks', label: 'Landmarks', value: `${allModels.length} of ${allModels.length} stamped` },
    ],
    stamp: (
      <div aria-hidden='true' className={`${STUB_STAMP} justify-items-center`} style={stampStyle}>
        <MedalFace tier='gold' earned large className='-rotate-6' />
      </div>
    ),
    share: true,
    picture: <CountryCompletePicture code={code} name={name} models={models} />,
  };
}

/**
 * Dev only (the celebration lab, 25 Dec 2026, the user's wish: "add them all to the dev page"):
 * a celebration the map plays, `kind` (SITE_LAB_KINDS, celebrationLabOptions.js), drawn with the map's own parts and timing
 * (CelebrationDialog, CELEBRATION_TIMING): one of `code`'s landmarks stamped, one of its One Shots
 * ticked, a bucket list item done there, or `code` itself completed, so each can be played again
 * here. Its buttons only close it.
 * `box` and `pictureBox` are the map's dialog box and picture box (LabCelebrations). No tests
 * (the user's rule for the labs).
 */
export function SiteLabCelebration({ kind, tryOut = null, code, box, pictureBox, pictureBoxTall, screen, dialogRef, titleId, textId, onClose }) {
  const spec = useSiteCelebration(kind, code, tryOut);
  const timing = spec.timing || CELEBRATION_TIMING[kind];
  // A landmark's picture is taller on a phone held upright, as the map's (CelebrationDialog)
  const picture = spec.tall ? pictureBoxTall : spec.phoneTall ? pictureBox.replace('relative grid h-56 ', 'relative grid h-72 ') : pictureBox;
  return (
    <>
      <CelebrationConfetti seed={spec.seed} start={timing.confetti} />
      <div
        ref={dialogRef}
        {...(screen ? { role: 'dialog', 'aria-modal': 'true', 'aria-labelledby': titleId, 'aria-describedby': textId } : {})}
        className={box}
        data-celebration-lab={kind}
      >
        <div aria-hidden='true' inert className={picture}>
          <CelebrationStars seed={spec.seed} start={timing.stars} />
          {spec.picture}
        </div>
        <CelebrationPass
          label={spec.label}
          kicker={spec.kicker}
          heading={spec.heading}
          titleId={titleId}
          textId={textId}
          words={spec.words}
          facts={spec.facts}
          stamp={spec.stamp}
          onClose={onClose}
          className='celebration-pass-in'
          buttons={
            <>
              {spec.share ? (
                <Button small quiet onClick={onClose}>
                  Share a picture
                </Button>
              ) : null}
              {spec.passport ? (
                <Button small quiet onClick={onClose}>
                  Open passport
                </Button>
              ) : null}
              <Button small onClick={onClose}>
                Carry on
              </Button>
            </>
          }
        />
      </div>
    </>
  );
}
