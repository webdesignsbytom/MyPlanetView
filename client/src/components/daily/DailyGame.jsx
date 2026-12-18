import React, { useState } from 'react';
// Components
import CountryFlag from '@/components/countryMap/CountryFlag';
import DailyCountdown from './DailyCountdown';
import DailyGuessField from './DailyGuessField';
import DailyGuessList from './DailyGuessList';
import DailyHeadline from './DailyHeadline';
import DailyResult from './DailyResult';
import DailyScore from './DailyScore';
import DailyStats from './DailyStats';
// Utils
import { DAILY_HINT_AFTER, answerCodes, judgeGuess, playState } from '@/utils/daily/dailyRules';
import { guessSentence } from '@/utils/daily/dailyWords';
import { countryName } from '@/utils/map/countries';

// The gold line between the card's two sides on a wide screen, fading out at both ends
const SIDE_LINE =
  'lg:before:absolute lg:before:inset-y-2 lg:before:left-0 lg:before:w-px lg:before:bg-linear-to-b lg:before:from-transparent lg:before:via-atlas-gold-muted lg:before:to-transparent';

/**
 * One day's game (19 Dec 2026, the user's drawing, "Winner's ticket"): once it's over, the result
 * first and across the card; then on the left the landmark's model, large (its name only as a
 * hint after the third miss, or once it's over, then with its country's flag; until then the
 * picture says nothing to screen readers but what it is), the guesses so far and the score; on
 * the right the guess box, or once it's over the result to share, then this browser's record,
 * always (the user's wish), and the time to the next landmark. One column on narrower screens,
 * in that order. `play` is the day's guesses as kept; `onGuess(guess)` keeps a judged one. Each
 * guess is said in a polite status. Distances are in the viewer's `unit`.
 */
function DailyGame({ number, model, play, stats, onGuess, unit = 'km' }) {
  const { guesses, done, won, hint, left } = playState(play);
  const [said, setSaid] = useState('');
  const answers = answerCodes(model);

  const guess = (code) => {
    const judged = judgeGuess(code, model);
    setSaid(guessSentence(judged, unit));
    onGuess(judged);
  };

  return (
    <div
      className='grid gap-6'
      data-daily-game={number}
      data-daily-model={done ? model.id : undefined}
      data-daily-result={done ? (won ? 'won' : 'lost') : undefined}
    >
      {done ? <DailyHeadline model={model} guesses={guesses} won={won} /> : null}

      <div className='grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] lg:gap-0'>
        <div className='grid content-start gap-4 lg:pr-8' data-daily-side='landmark'>
          <figure className='grid justify-items-center gap-3'>
            <img
              src={model.images[320]}
              alt={done ? `${model.name}, a little 3D model` : 'Today’s landmark, a little 3D model'}
              width={Math.round(320 * model.aspect)}
              height={320}
              decoding='async'
              draggable='false'
              className='h-56 w-auto max-w-full select-none object-contain sm:h-72 motion-safe:animate-model-pop'
            />
            <figcaption className='text-center' data-daily-hint={hint ? 'shown' : 'hidden'}>
              {done ? (
                <span className='grid grid-flow-col items-center justify-center gap-2.5'>
                  {answers.map((code) => (
                    <CountryFlag key={code} code={code} className='h-6 w-8' />
                  ))}
                  <span className='text-xl font-semibold' data-daily-place=''>
                    {model.name}, {answers.map((code) => countryName(code)).join(' and ')}
                  </span>
                </span>
              ) : hint ? (
                <>
                  <span className='block text-xs uppercase tracking-wide opacity-80'>Hint: it’s called</span>
                  <span className='text-xl font-semibold'>{model.name}</span>
                </>
              ) : (
                <span className='text-sm opacity-80'>Its name shows as a hint after {DAILY_HINT_AFTER} misses.</span>
              )}
            </figcaption>
          </figure>
          <DailyGuessList guesses={guesses} unit={unit} />
          {done ? <DailyScore guesses={guesses} won={won} /> : null}
        </div>

        {/* On a wide screen the countdown sits at the foot, level with the score */}
        <div className={`relative grid content-start gap-5 lg:grid-rows-[auto_auto_1fr] lg:pl-8 ${SIDE_LINE}`} data-daily-side='play'>
          {done ? (
            <DailyResult number={number} guesses={guesses} won={won} unit={unit} />
          ) : (
            <DailyGuessField guessed={guesses.map((g) => g.code)} left={left} onGuess={guess} />
          )}
          <DailyStats stats={stats} />
          {done ? (
            <div className='lg:self-end lg:pb-2'>
              <DailyCountdown />
            </div>
          ) : null}
        </div>
      </div>

      <p role='status' className='sr-only'>
        {said}
      </p>
    </div>
  );
}

export default DailyGame;
