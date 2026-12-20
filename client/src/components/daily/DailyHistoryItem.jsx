import React from 'react';
import { FaLandmark, FaTrophy } from 'react-icons/fa';
import { FiClock, FiX } from 'react-icons/fi';
// Components
import CountryFlag from '@/components/countryMap/CountryFlag';
import DailyGuessSquare from './DailyGuessSquare';
// Styles
import '@/styles/stubTicket.css';
// Utils
import { answerCodes, squareKind } from '@/utils/daily/dailyRules';
import { historyGuessWords, historyGuessesWords, historyResultWords, historyStampWords, playedDayWords } from '@/utils/daily/dailyWords';
import { countryName } from '@/utils/map/countries';

// A punched notch at each end of the stub's perforation, showing the card's own colour
const NOTCH = 'stub-ticket-notch absolute -right-2.5 size-5 rounded-full';

// How it ended, as a rubber stamp: won in the trophy's gold, lost in the panels' red for a
// problem, unfinished a dashed one in the quieter ink (each flips with dark mode's cream card)
const STAMPS = {
  won: { Icon: FaTrophy, look: 'border-4 border-double border-atlas-gold text-atlas-gold' },
  lost: { Icon: FiX, look: 'border-4 border-double border-atlas-alert text-atlas-alert' },
  unfinished: { Icon: FiClock, look: 'border-2 border-dashed border-atlas-muted text-atlas-muted' },
};

// A label over its value, as a boarding pass's fields
const LABEL = 'text-2xs font-bold uppercase leading-tight tracking-xl text-atlas-gold';

// The stub: the landmark's model, small (a landmark's icon when it isn't known), behind a dashed
// perforation punched at both ends
function Stub({ model }) {
  return (
    <span className='stub-ticket-stub relative grid place-items-center border-r-2 border-dashed px-1.5 py-3 sm:px-3' data-daily-history-stub=''>
      {model ? (
        <img
          src={model.images[160]}
          alt=''
          width={Math.round(160 * model.aspect)}
          height={160}
          loading='lazy'
          decoding='async'
          draggable='false'
          className='h-14 w-full select-none object-contain sm:h-20'
        />
      ) : (
        <FaLandmark aria-hidden='true' className='size-7 text-atlas-gold-muted' />
      )}
      <span aria-hidden='true' className={`${NOTCH} -top-2.5`} />
      <span aria-hidden='true' className={`${NOTCH} -bottom-2.5`} />
    </span>
  );
}

// "Won", "Lost" or "Unfinished" on a tilted stamp; the whole result in words for screen readers
function ResultStamp({ entry, result }) {
  const { Icon, look } = STAMPS[result];
  return (
    <p className='self-center' data-daily-history-result={result}>
      <span
        aria-hidden='true'
        className={`grid -rotate-6 grid-flow-col items-center gap-1.5 rounded-md px-2 py-1 text-xs font-bold uppercase leading-none tracking-widest sm:px-2.5 sm:text-sm ${look}`}
        data-daily-history-stamp=''
      >
        <Icon className='size-3.5' />
        <span>{historyStampWords(entry)}</span>
      </span>
      <span className='sr-only'>{historyResultWords(entry)}</span>
    </p>
  );
}

/**
 * One past game in the history, a slim ticket (20 Dec 2026, the user's wish: restyled in the
 * site's ticket style, and clear whether it was won or lost, when it was played and how it went):
 * the landmark's model on the stub; then the day it was played, its stamp ("Won", "Lost",
 * "Unfinished"), the landmark's name and country with the country's flag; under a dashed line its
 * guesses, "3 of 6", and a drawn square for each, coloured as the result's emoji squares with the
 * arrow the way to the landmark (each guess in words for screen readers, and as a tooltip). A won
 * game's ticket has the brighter gold edge. `entry` is a historyEntries() item; `model` its
 * model, or null when it isn't known; distances in the viewer's `unit`.
 */
function DailyHistoryItem({ entry, model, unit = 'km' }) {
  const { number, day, guesses, done, won } = entry;
  const result = !done ? 'unfinished' : won ? 'won' : 'lost';
  const answers = model ? answerCodes(model) : [];
  return (
    <li
      className={`stub-ticket stub-ticket-slim relative grid grid-cols-[4.75rem_minmax(0,1fr)] overflow-hidden sm:grid-cols-[7.5rem_minmax(0,1fr)] ${won ? 'stub-ticket-you' : ''}`}
      data-daily-history-item={number}
      data-result={result}
    >
      <Stub model={model} />
      <div className='grid min-w-0 content-start gap-2.5 px-3.5 py-3 sm:px-5 sm:py-3.5'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3'>
          <p className='grid gap-0.5' data-daily-history-day={day}>
            <span className={LABEL}>Played</span>{' '}
            <span className='text-sm font-semibold sm:text-base'>{playedDayWords(entry)}</span>
          </p>
          <ResultStamp entry={entry} result={result} />
        </div>
        <p className='grid grid-flow-col items-start justify-start gap-2 text-base font-bold leading-snug sm:text-lg' data-daily-history-place=''>
          {/* Each flag level with the name's first line, however many lines it takes */}
          {answers.map((code) => (
            <span key={code} className='grid h-[1.375em] items-center'>
              <CountryFlag code={code} className='h-4 w-[1.35rem]' />
            </span>
          ))}
          <span className='min-w-0 break-words'>{model ? `${model.name}, ${answers.map((code) => countryName(code)).join(' and ')}` : 'That day’s landmark'}</span>
        </p>
        <div className='grid gap-2 border-t border-dashed border-atlas-gold-muted pt-2.5'>
          <p aria-hidden='true' className={`grid grid-flow-col justify-start gap-3 ${LABEL}`}>
            <span>Your guesses</span>
            <span className='tabular-nums' data-daily-history-guesses=''>
              {historyGuessesWords(entry)}
            </span>
          </p>
          <ol aria-label='Guesses, in order' className='grid grid-cols-[repeat(6,auto)] justify-start gap-1.5' data-daily-history-marks=''>
            {guesses.map((guess, index) => {
              const words = historyGuessWords(guess, index, unit);
              return (
                <li key={`${guess.code}-${index}`} title={words} data-daily-history-guess={guess.code}>
                  <DailyGuessSquare kind={squareKind(guess)} direction={guess.correct ? null : guess.direction} />
                  <span className='sr-only'>{words}</span>
                </li>
              );
            })}
          </ol>
        </div>
      </div>
    </li>
  );
}

export default DailyHistoryItem;
