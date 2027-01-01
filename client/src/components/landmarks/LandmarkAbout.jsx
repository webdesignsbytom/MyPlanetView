import React, { useId, useState } from 'react';
// Icons
import { FaDraftingCompass, FaHourglassHalf, FaInfoCircle, FaLandmark, FaMapMarkerAlt, FaMountain, FaPuzzlePiece, FaRulerVertical } from 'react-icons/fa';
// Hooks
import useLandmarkMarks from '@/hooks/useLandmarkMarks';
import useLandmarkFacts from '@/hooks/useLandmarkFacts';
import useModelFacts from '@/hooks/useModelFacts';
// Components
import CheckboxInput from '@/components/ui/CheckboxInput';
import FirstVisitDateField from '@/components/map/FirstVisitDateField';
// Utils
import { articleUrl, modelFactRows, wikipediaUrlFor } from '@/utils/map/landmarkModelInfo';
import { formatDay } from '@/utils/functions/dates';
import NewTabHint from '@/components/common/NewTabHint';

const CREDIT_LINK = 'underline underline-offset-2 hover:text-colour6';

// Each fact's icon (modelFactRows' labels)
const FACT_ICONS = {
  Where: FaMapMarkerAlt,
  'Part of': FaPuzzlePiece,
  'Dates from': FaHourglassHalf,
  Height: FaRulerVertical,
  Elevation: FaMountain,
  Architect: FaDraftingCompass,
  Architects: FaDraftingCompass,
  'World Heritage': FaLandmark,
};
// A fact this long takes the whole row
const WIDE_FACT = 30;

/**
 * The facts as tiles, two to a row from `sm` (one on a phone): each its icon and label over its
 * answer, so it reads down, never across (15 Dec 2026, the user's report: a two-column list read
 * either way, and looked plain). A long answer takes the whole row.
 */
function FactTiles({ rows }) {
  return (
    <dl className='grid gap-2 sm:grid-cols-2' data-landmark-facts=''>
      {rows.map(([label, words]) => {
        const Icon = FACT_ICONS[label] || FaInfoCircle;
        return (
          <div
            key={label}
            data-landmark-fact={label}
            className={`paper-aged grid content-start gap-1 rounded-lg border border-dashed border-poster-brown/50 px-3 py-2 ${words.length > WIDE_FACT ? 'sm:col-span-2' : ''}`}
          >
            <dt className='grid grid-flow-col items-center justify-start gap-1.5 font-travel text-xs uppercase tracking-wide text-colour9'>
              <Icon aria-hidden='true' className='text-sm' />
              {label}
            </dt>
            <dd className='break-words text-sm font-semibold'>{words}</dd>
          </div>
        );
      })}
    </dl>
  );
}

/**
 * A landmark's card, inside its frame (a country's own map: LandmarkModelCard; the country
 * ticket's landmark list: LandmarkDialog, 15 Dec 2026). Two columns from `lg` (one above the
 * other on smaller screens):
 *   - `picture`, big, in the middle of its column (`pictureProps` on that column);
 *   - about the place, headed by its `name` alone (20 Dec 2026, the user's wish: no "About"): a few sentences from its Wikipedia article when its `model` has
 *     them (utils/map/landmarkModelFacts/, its country's chunk: useModelFacts), with the article and
 *     the licence credited and "Read more" right under them, else just "Read more" (the
 *     landmark's article, by its Wikidata item); its facts as tiles (where, the landmark it's
 *     part of, when it dates from, height or elevation, architects, the World Heritage Site:
 *     FactTiles); then an editor's "Been here" tick (the `landmark`'s, as `useLandmarkMarks`
 *     gives it: it stamps the passport, and a first stamp is celebrated with `model`; a photo's
 *     stamp shows it ticked, not to be taken off; "Stamped in your passport" under it keeps its
 *     room while unticked; viewers see whether the map has been), and under a tick its "When?",
 *     the day they were there (2 Jan 2027, the user: "start adding dates to these landmarks ...
 *     so it can count them", the year in travel; filled by the server as it's ticked when the map
 *     knows it, changed or cleared here, as "First went" is; viewers see the day with the tick).
 * `children` come last in the about column (the ticket's: the moments there).
 * `words`: whose words and facts, 'model' (the model's, as above) or 'landmark' (the landmark's
 * own article's, utils/map/landmarkFacts/, its country's chunk: useLandmarkFacts; the country ticket's
 * landmark cards, about the landmark whether it has a model or not: 15 Dec 2026, the user's wish,
 * as most landmarks have no model, and so had only "Read more").
 */
function LandmarkAbout({ name, model = null, landmark = null, stateName = null, countryName = null, picture, pictureProps = {}, words = 'model', children = null }) {
  const aboutId = useId();
  const ofLandmark = words === 'landmark';
  // Each fetches its country's words only (utils/map/factChunks.js)
  const modelData = useModelFacts(model, !ofLandmark);
  const landmarkData = useLandmarkFacts(landmark, ofLandmark);
  const factsData = ofLandmark ? landmarkData : modelData;
  const facts = (ofLandmark ? landmark && factsData?.LANDMARK_FACTS?.[landmark.wikidataId] : model && factsData?.MODEL_FACTS?.[model.id]) || null;
  const textLicence = factsData?.TEXT_LICENCE;
  const marks = useLandmarkMarks();
  const [tickError, setTickError] = useState('');
  // A landmark's own card has no "Part of" row: that's a model's, one thing of a bigger landmark
  const rows = modelFactRows({ model: ofLandmark ? null : model, facts, stateName, countryName, landmark });
  const readMore = facts ? articleUrl(facts.article) : wikipediaUrlFor(model?.landmark || landmark?.wikidataId);
  // A tick first: it can be taken off (a photo's stamp stays)
  const ticked = landmark ? marks.ticked.has(landmark.id) : false;
  const photoStamped = landmark ? !ticked && marks.stamped.has(landmark.id) : false;
  const been = ticked || photoStamped;
  // The day a tick was there, 'YYYY-MM-DD' or null (a photo's stamp is dated by its photo)
  const beenOn = ticked ? (marks.beenOn?.[landmark.id] ?? null) : null;

  const toggle = (on) => {
    setTickError('');
    Promise.resolve(marks.onToggle(landmark.id, on, { modelId: model?.id ?? null })).catch((err) =>
      setTickError(err?.friendlyMessage || 'That couldn’t be saved. Please try again.'),
    );
  };
  const saveDay = (day) => {
    setTickError('');
    Promise.resolve(marks.onSetBeenOn(landmark.id, day, beenOn)).catch((err) =>
      setTickError(err?.friendlyMessage || 'That date couldn’t be saved. Please try again.'),
    );
  };

  return (
    <div className='grid gap-6 lg:grid-cols-2 lg:gap-8'>
      <div className='grid place-items-center' {...pictureProps}>
        {picture}
      </div>

      <section aria-labelledby={aboutId} className='grid content-start gap-4' data-landmark-about=''>
        <h3 id={aboutId} className='font-travel text-xl uppercase leading-tight tracking-wide text-colour9'>
          {name}
        </h3>
        {/* Wikipedia's words, and where they're from right under them (15 Dec 2026, the user's wish) */}
        {facts || readMore ? (
          <div className='grid gap-2' data-landmark-words=''>
            {facts ? <p className='text-sm leading-relaxed'>{facts.text}</p> : null}
            {facts && textLicence ? (
              <p className='text-2xs leading-snug opacity-80'>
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
              <a href={readMore} target='_blank' rel='noopener noreferrer' className='justify-self-start text-sm font-semibold text-colour6 underline underline-offset-2'>
                Read more on Wikipedia
                <span className='sr-only'> (opens in a new tab)</span>
              </a>
            ) : null}
          </div>
        ) : null}
        {rows.length ? <FactTiles rows={rows} /> : null}

        {landmark && marks.onToggle ? (
          // Centred, the line under it too (19 Dec 2026, the user's wish)
          <div className='grid justify-items-center gap-1 text-center' data-landmark-been={been ? 'yes' : 'no'}>
            <CheckboxInput
              id={`${aboutId}-been`}
              checked={been}
              disabled={photoStamped}
              onChange={(e) => toggle(e.target.checked)}
              label={<span className='text-base font-semibold'>Been here</span>}
              ariaLabel={`Been to ${name}`}
            />
            {/* Always there, unseen until it's been, so ticking never makes the card grow
                (16 Dec 2026, the user's wish: the card grew a line after the celebration) */}
            <p className={`text-xs font-semibold text-poster-red-deep ${been ? '' : 'invisible'}`} data-landmark-stamped={been ? 'yes' : 'no'}>
              {photoStamped ? 'Stamped in your passport by a photo' : 'Stamped in your passport'}
            </p>
            {/* When they were there, for a tick: it keeps its room, unseen, until it's ticked, as
                the line above does, so ticking never makes the card grow */}
            {marks.onSetBeenOn ? (
              <div className={ticked ? '' : 'invisible'} inert={!ticked} data-landmark-when={ticked ? 'yes' : 'no'}>
                <FirstVisitDateField id={`${aboutId}-when`} label='When?' value={beenOn} onSave={saveDay} />
              </div>
            ) : null}
            {tickError ? (
              <p role='alert' className='text-sm font-medium text-status-critical'>
                {tickError}
              </p>
            ) : null}
          </div>
        ) : been ? (
          <p className='text-center text-sm font-semibold text-poster-red-deep' data-landmark-been='yes'>
            {beenOn ? `Been here on ${formatDay(beenOn)}: stamped in the passport` : 'Been here: stamped in the passport'}
          </p>
        ) : null}
        {children}
      </section>
    </div>
  );
}

export default LandmarkAbout;
