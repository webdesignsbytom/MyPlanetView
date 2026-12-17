import React, { useState } from 'react';
// Components
import DailyGuessField from './DailyGuessField';
import DailyGuessList from './DailyGuessList';
import DailyResult from './DailyResult';
// Utils
import { DAILY_HINT_AFTER, judgeGuess, playState } from '@/utils/daily/dailyRules';
import { guessSentence } from '@/utils/daily/dailyWords';

/**
 * One day's game: the landmark's model, large (its name only as a hint after the third miss, or
 * once the game is over; until then the picture says nothing to screen readers but what it is),
 * the guesses so far, then the guess box, or once it's over, the result. `play` is the day's
 * guesses as kept; `onGuess(guess)` keeps a judged one. Each guess is said in a polite status.
 * Distances are in the viewer's `unit`.
 */
function DailyGame({ number, model, play, stats, onGuess, unit = 'km' }) {
  const { guesses, done, won, hint, left } = playState(play);
  const [said, setSaid] = useState('');

  const guess = (code) => {
    const judged = judgeGuess(code, model);
    setSaid(guessSentence(judged, unit));
    onGuess(judged);
  };

  return (
    <div className='grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] lg:items-start' data-daily-game={number} data-daily-model={done ? model.id : undefined}>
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
          {hint ? (
            <>
              <span className='block text-xs uppercase tracking-wide opacity-80'>{done ? 'It’s' : 'Hint: it’s called'}</span>
              <span className='text-xl font-semibold'>{model.name}</span>
            </>
          ) : (
            <span className='text-sm opacity-80'>Its name shows as a hint after {DAILY_HINT_AFTER} misses.</span>
          )}
        </figcaption>
      </figure>

      <div className='grid content-start gap-4'>
        <DailyGuessList guesses={guesses} unit={unit} />
        {done ? (
          <DailyResult number={number} model={model} guesses={guesses} won={won} stats={stats} unit={unit} />
        ) : (
          <DailyGuessField guessed={guesses.map((g) => g.code)} left={left} onGuess={guess} />
        )}
        <p role='status' className='sr-only'>
          {said}
        </p>
      </div>
    </div>
  );
}

export default DailyGame;
