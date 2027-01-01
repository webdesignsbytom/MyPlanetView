import React, { useState } from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useLandmarks from '@/hooks/useLandmarks';
import useModelFacts from '@/hooks/useModelFacts';
import useDefaultMap from '@/hooks/useDefaultMap';
// Components
import GuideSection from '@/components/countries/GuideSection';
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
import NewTabHint from '@/components/common/NewTabHint';

const CREDIT_LINK = 'underline underline-offset-2';
// A link on the page's ground: its words (AppLink's own colour is the cards' gold, which the
// cream paper would hide)
const GROUND_LINK = 'text-ground-ink underline underline-offset-2 hover:brightness-75';
// An error on the page's ground: the delete button's red on the cream paper, the cards' light red
// on dark mode's navy
const GROUND_ALERT = 'font-medium text-(--danger-red) dark:text-(--atlas-alert)';
// "Mark it on your map"'s button (and the link in its place when signed out): the banner back to
// the map's lettering, 16px, with the site's usual button padding (21 Dec 2026, the user's wish:
// "buttons are supposed to have the same size text. the map one is the correct size. we need the
// size from the map button and the padding from the tick button"; it was 18px)
const MARK_BUTTON = 'btn-poster grid-row justify-center gap-2 [--btn-leading:1.5rem] [--btn-pad-x:1rem] [--btn-pad-y:0.375rem] [--btn-size:1rem]';

/**
 * The day's landmark once the game is over, as a model's card on a country's map says it: a few
 * sentences from its Wikipedia article and its facts (utils/map/landmarkModelFacts/, its country's chunk, loaded
 * then), the landmark's photo from Wikimedia Commons, and "Mark it on your map": ticked "been
 * here" on your own map for someone signed in (it stamps the passport), or a way to start one.
 * Drawn straight on the page's ground, as About's story and a guide's overview (21 Dec 2026, the
 * user's wish: it was a card): the heading on the left with the photo under it, a gold line, the
 * words on the right; on a phone the heading, the photo, then the words (the photo first: the
 * same day, the user's wish).
 */
function DailyLandmarkAbout({ model }) {
  const { landmarks } = useLandmarks(null);
  const landmark = landmarkOfModel(landmarks, model);
  // Its country's words only (utils/map/factChunks.js)
  const factsData = useModelFacts(model);
  const facts = factsData?.MODEL_FACTS?.[model.id] || null;
  const textLicence = factsData?.TEXT_LICENCE;
  const where = answerCodes(model).map(countryName).join(' and ');
  const rows = modelFactRows({ model, facts, stateName: null, countryName: where, landmark });
  const readMore = facts ? articleUrl(facts.article) : wikipediaUrlFor(model.landmark);

  // The photo under the heading, before the words (21 Dec 2026, the user's wish: "on phones the
  // image should be at the top of the component above the first line of info")
  const photo = landmark?.slug ? (
    <div className='grid justify-items-center' data-daily-about-photo=''>
      <LandmarkPhotoPrint slug={landmark.slug} />
    </div>
  ) : null;

  return (
    <GuideSection
      id='daily-about-title'
      kicker='Today’s answer'
      title={`About ${model.name}`}
      columns
      aside={photo}
      asideUnder
      data-daily-about={model.id}
    >
      <div className='grid content-start gap-4' data-daily-about-words=''>
        {facts ? <p className='text-lg leading-relaxed'>{facts.text}</p> : null}
        {rows.length ? (
          <dl className='grid grid-cols-[auto_minmax(0,1fr)] gap-x-4 gap-y-1.5 border-y border-dashed border-ground-gold py-3'>
            {rows.map(([label, words]) => (
              <React.Fragment key={label}>
                <dt className='font-semibold text-ground-title'>{label}</dt>
                <dd className='break-words'>{words}</dd>
              </React.Fragment>
            ))}
          </dl>
        ) : null}
        {landmark ? <MarkOnMap landmark={landmark} /> : null}
        {facts && textLicence ? (
          <p className='guide-muted text-xs leading-snug'>
            Text from Wikipedia’s article{' '}
            <a href={readMore} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
              {facts.article}
              <NewTabHint />
            </a>
            ,{' '}
            <a href={textLicence[1]} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
              {textLicence[0]}
              <NewTabHint />
            </a>
          </p>
        ) : null}
        {readMore ? (
          <a href={readMore} target='_blank' rel='noopener noreferrer' className='justify-self-start font-semibold underline underline-offset-2'>
            Read more on Wikipedia
            <span className='sr-only'> (opens in a new tab)</span>
          </a>
        ) : null}
      </div>
    </GuideSection>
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
        <p>Been there? Colour it in on your own travel map, and collect a passport stamp for every landmark.</p>
        {/* 21 Dec 2026, the user's wish: it said "Start your map, free" */}
        <AppLink to={SIGN_UP_PAGE_URL} label='Start your free map' className={MARK_BUTTON} />
      </div>
    );
  }
  if (user.emailVerified === false) {
    return (
      <p data-daily-mark='unverified'>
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
        <p role='status' className='font-semibold'>
          Ticked on your map: {landmark.name} is stamped in your passport.{' '}
          <AppLink to={MAP_PAGE_URL} label='Open your map' className={GROUND_LINK} />
        </p>
      ) : (
        <button type='button' onClick={tick} disabled={!mapId || state.busy} aria-busy={state.busy ? 'true' : undefined} className={MARK_BUTTON}>
          Been there? Tick it on my map
        </button>
      )}
      {state.error ? (
        <p role='alert' className={GROUND_ALERT}>
          {state.error}
        </p>
      ) : null}
    </div>
  );
}

export default DailyLandmarkAbout;
