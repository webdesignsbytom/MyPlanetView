import React, { useCallback, useEffect, useState } from 'react';
// Hooks
import useDailyNumber from '@/hooks/useDailyNumber';
import useDailyPlays, { recordDailyGuess } from '@/hooks/useDailyPlays';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import DailyGame from './DailyGame';
import DailyLandmarkAbout from './DailyLandmarkAbout';
// Utils
import { dailyModelId, dailyStats, playState, withGuess } from '@/utils/daily/dailyRules';
import { loadDailyModels, modelById } from '@/utils/daily/dailyModels';
import { trackDailyFinished, trackDailyStarted } from '@/utils/analytics/siteActions';

/**
 * Today's landmark: its number by the UTC date, its model (the models load once the page has
 * drawn: the first render, which the build saves, only says it's opening), the game, and once
 * it's over the landmark's own card. Guesses are kept in this browser; the first and the last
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
        title={number === null ? 'Today’s landmark' : `Landmark #${number}`}
        titleId='daily-game-title'
        kicker='Guess the country'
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
          <p role='status' className='py-12 text-center' data-daily-loading=''>
            Opening today’s landmark…
          </p>
        )}
      </PaperCard>
      {model && done ? <DailyLandmarkAbout model={model} /> : null}
    </>
  );
}

export default DailyLandmark;
