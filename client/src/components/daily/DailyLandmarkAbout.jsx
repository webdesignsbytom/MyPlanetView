import React, { useState } from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useLandmarks from '@/hooks/useLandmarks';
import useModelFacts from '@/hooks/useModelFacts';
import useDefaultMap from '@/hooks/useDefaultMap';
// Components
import PaperCard from '@/components/common/PaperCard';
import AppLink from '@/components/common/AppLink';
import LandmarkPhotoPrint from '@/components/map/celebration/LandmarkPhotoPrint';
// API
import { tickLandmark } from '@/api/travelApi';
// Constants
import { MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Utils
import { answerCodes } from '@/utils/daily/dailyRules';
import { articleUrl, landmarkOfModel, modelFactRows, wikipediaUrlFor } from '@/utils/map/landmarkModelInfo';
import { countryName } from '@/utils/map/countries';

const CREDIT_LINK = 'underline underline-offset-2';
// "Mark it on your map"'s button (and the link in its place when signed out): the banner back to
// the map's lettering, 16px, with the site's usual button padding (21 Dec 2026, the user's wish:
// "buttons are supposed to have the same size text. the map one is the correct size. we need the
// size from the map button and the padding from the tick button"; it was 18px)
const MARK_BUTTON = 'btn-poster grid-row justify-center gap-2 [--btn-leading:1.5rem] [--btn-pad-x:1rem] [--btn-pad-y:0.375rem] [--btn-size:1rem]';

/**
 * The day's landmark once the game is over, as a model's card on a country's map says it: a few
 * sentences from its Wikipedia article and its facts (utils/map/landmarkModelFacts.js, loaded
 * then), the landmark's photo from Wikimedia Commons, and "Mark it on your map": ticked "been
 * here" on your own map for someone signed in (it stamps the passport), or a way to start one.
 */
function DailyLandmarkAbout({ model }) {
  const { landmarks } = useLandmarks(null);
  const landmark = landmarkOfModel(landmarks, model);
  const factsData = useModelFacts();
  const facts = factsData?.MODEL_FACTS?.[model.id] || null;
  const textLicence = factsData?.TEXT_LICENCE;
  const where = answerCodes(model).map(countryName).join(' and ');
  const rows = modelFactRows({ model, facts, stateName: null, countryName: where, landmark });
  const readMore = facts ? articleUrl(facts.article) : wikipediaUrlFor(model.landmark);

  return (
    <PaperCard strip title={`About ${model.name}`} titleId='daily-about-title' data-daily-about={model.id}>
      <div className='grid gap-6 lg:grid-cols-[minmax(0,1fr)_auto] lg:items-start'>
        {/* The photo first: at the top, over the words, until lg (21 Dec 2026, the user's wish:
            "on phones the image should be at the top of the component above the first line of
            info"), then beside them on the right */}
        {landmark?.slug ? (
          <div className='justify-self-center lg:col-start-2 lg:row-start-1' data-daily-about-photo=''>
            <LandmarkPhotoPrint slug={landmark.slug} />
          </div>
        ) : null}
        <div className='grid content-start gap-4 lg:col-start-1 lg:row-start-1' data-daily-about-words=''>
          {facts ? <p className='leading-relaxed'>{facts.text}</p> : null}
          {rows.length ? (
            <dl className='grid grid-cols-[auto_minmax(0,1fr)] gap-x-4 gap-y-1.5 border-y border-dashed border-field-edge py-3 text-sm'>
              {rows.map(([label, words]) => (
                <React.Fragment key={label}>
                  <dt className='font-semibold'>{label}</dt>
                  <dd className='break-words'>{words}</dd>
                </React.Fragment>
              ))}
            </dl>
          ) : null}
          {landmark ? <MarkOnMap landmark={landmark} /> : null}
          {facts && textLicence ? (
            <p className='text-2xs leading-snug opacity-80'>
              Text from Wikipedia’s article{' '}
              <a href={readMore} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
                {facts.article}
              </a>
              ,{' '}
              <a href={textLicence[1]} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
                {textLicence[0]}
              </a>
            </p>
          ) : null}
          {readMore ? (
            <a href={readMore} target='_blank' rel='noopener noreferrer' className='justify-self-start text-sm font-semibold underline underline-offset-2'>
              Read more on Wikipedia
              <span className='sr-only'> (opens in a new tab)</span>
            </a>
          ) : null}
        </div>
      </div>
    </PaperCard>
  );
}

/**
 * "Mark it on your map": signed in with a verified address, a button ticking the landmark "been
 * here" on your own map (the map the map page opens); unverified, why it can't yet; signed out,
 * a link to start a map.
 */
function MarkOnMap({ landmark }) {
  const { user } = useAuth();
  const signedIn = Boolean(user);
  const { mapId, noMap } = useDefaultMap(signedIn);
  const [state, setState] = useState({ busy: false, done: false, error: '' });

  if (!signedIn) {
    return (
      <div className='grid justify-items-start gap-2' data-daily-mark='signed-out'>
        <p className='text-sm'>Been there? Colour it in on your own travel map, and collect a passport stamp for every landmark.</p>
        {/* 21 Dec 2026, the user's wish: it said "Start your map, free" */}
        <AppLink to={SIGN_UP_PAGE_URL} label='Start your free map' className={MARK_BUTTON} />
      </div>
    );
  }
  if (user.emailVerified === false) {
    return (
      <p className='text-sm' data-daily-mark='unverified'>
        Been there? Verify your email address, then you can tick it on your map.
      </p>
    );
  }
  if (noMap) return null;

  const tick = async () => {
    setState({ busy: true, done: false, error: '' });
    try {
      await tickLandmark(mapId, landmark.id);
      setState({ busy: false, done: true, error: '' });
    } catch (err) {
      setState({ busy: false, done: false, error: err?.friendlyMessage || 'That couldn’t be saved. Please try again.' });
    }
  };

  return (
    <div className='grid justify-items-start gap-2' data-daily-mark={state.done ? 'ticked' : 'ready'}>
      {state.done ? (
        <p role='status' className='text-sm font-semibold'>
          Ticked on your map: {landmark.name} is stamped in your passport.{' '}
          <AppLink to={MAP_PAGE_URL} label='Open your map' />
        </p>
      ) : (
        <button type='button' onClick={tick} disabled={!mapId || state.busy} aria-busy={state.busy ? 'true' : undefined} className={MARK_BUTTON}>
          Been there? Tick it on my map
        </button>
      )}
      {state.error ? (
        <p role='alert' className='text-sm font-medium text-status-critical'>
          {state.error}
        </p>
      ) : null}
    </div>
  );
}

export default DailyLandmarkAbout;
