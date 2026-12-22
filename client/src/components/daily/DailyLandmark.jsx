import React, { useCallback, useEffect, useState } from 'react';
// Icons
import { FaLandmark } from 'react-icons/fa';
// Hooks
import useDailyNumber from '@/hooks/useDailyNumber';
import useDailyPlays, { recordDailyGuess } from '@/hooks/useDailyPlays';
// Components
import PaperCard from '@/components/common/PaperCard';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import Button from '@/components/common/Button';
import DailyGame from './DailyGame';
import DailyGameHeader from './DailyGameHeader';
import DailyHistory from './DailyHistory';
import DailyLandmarkAbout from './DailyLandmarkAbout';
// Utils
import { dailyModelId, dailyStats, playState, withGuess } from '@/utils/daily/dailyRules';
import { loadDailyModels, modelById } from '@/utils/daily/dailyModels';
import { trackDailyFinished, trackDailyStarted } from '@/utils/analytics/siteActions';

const TITLE_ID = 'daily-game-title';

/**
 * Today's landmark: its place in the order by the UTC date (never shown: 19 Dec 2026, the user's
 * wish), its model (the models load once the page has drawn: the first render, which the build
 * saves, only says it's opening), the game, and once it's over the landmark's own card. The
 * card's top is "Guess the country" beside "Today's landmark" (19 Dec 2026, the user's
 * drawing); the game history is under it (the same day, the user's
 * wish), before the landmark's own part, drawn on the page's ground (21 Dec 2026, the user's
 * wish: it was a card). Guesses are kept in this browser; the first and the last
 * are counted (never which landmark, or a country). Distances are in the viewer's `unit`.
 */
function DailyLandmark({ unit = 'km' }) {
  const number = useDailyNumber();
  const plays = useDailyPlays();
  const [models, setModels] = useState(null);
  const [failed, setFailed] = useState(false);

  const load = useCallback(() => {
    setFailed(false);
    loadDailyModels().then(setModels, () => setFailed(true));
  }, []);

  useEffect(() => {
    if (number !== null) load();
  }, [number, load]);

  const model = number === null ? null : modelById(models, dailyModelId(number));
  const play = number === null ? null : plays[number];
  const { done } = playState(play);

  const guess = (judged) => {
    const after = withGuess(play, judged);
    if (!play?.guesses?.length) trackDailyStarted();
    if (after.result) trackDailyFinished({ won: after.result === 'won', guesses: after.guesses.length });
    recordDailyGuess(number, judged);
  };

  return (
    <>
      <PaperCard
        header={<DailyGameHeader titleId={TITLE_ID} />}
        aria-labelledby={TITLE_ID}
        bodyClassName='gap-6'
        data-daily-number={number ?? undefined}
      >
        {failed ? (
          <div className='grid justify-items-start gap-3' data-daily-failed=''>
            <p role='alert'>Today’s landmark couldn’t be loaded. Check your connection, then try again.</p>
            <Button onClick={load}>Try again</Button>
          </div>
        ) : model ? (
          <DailyGame key={number} number={number} model={model} play={play} stats={dailyStats(plays, number)} onGuess={guess} unit={unit} />
        ) : models && number !== null ? (
          <p role='alert'>Today’s landmark is missing. Please come back tomorrow.</p>
        ) : (
          // The photo album's loading page (19 Dec 2026, the user's wish: "a custom loading spinner
          // like on our other screens"): the dashed ring turning round a landmark stamp
          <div className='grid' data-daily-loading=''>
            <PanelEmptyState busy icon={<FaLandmark />} title='Opening today’s landmark…' />
          </div>
        )}
      </PaperCard>
      <DailyHistory plays={plays} today={number} models={models} failed={failed} unit={unit} />
      {model && done ? <DailyLandmarkAbout model={model} /> : null}
    </>
  );
}

export default DailyLandmark;
