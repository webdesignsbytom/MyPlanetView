import React from 'react';
import { FaTrophy } from 'react-icons/fa';
// Components
import CountryFlag from '@/components/countryMap/CountryFlag';
// Utils
import { answerCodes } from '@/utils/daily/dailyRules';
import { historyDayWords, historyResultWords, resultMarks, scoreWords } from '@/utils/daily/dailyWords';
import { countryName } from '@/utils/map/countries';

const RESULT_LOOK = {
  won: 'border-atlas-gold text-atlas-title',
  lost: 'border-atlas-gold text-atlas-title',
  unfinished: 'border-field-edge text-atlas-muted',
};

/**
 * One past game in the history: the landmark's model, small, then its number and day, its
 * name and country with the country's flag, the squares and arrows of the guesses as shared,
 * and how it ended in a pill ("🏆 3/6", "X/6", "Unfinished"; in words for screen readers).
 * `entry` is a historyEntries() item; `model` its model, or null when it isn't known.
 */
function DailyHistoryItem({ entry, model }) {
  const { number, day, guesses, done, won } = entry;
  const result = !done ? 'unfinished' : won ? 'won' : 'lost';
  const answers = model ? answerCodes(model) : [];
  return (
    // On a phone the pill goes under the words, so the name has the row's width
    <li
      className='grid grid-cols-[4.5rem_minmax(0,1fr)] items-center gap-x-3 gap-y-1.5 rounded-lg border border-field-edge px-3 py-2 sm:grid-cols-[6rem_minmax(0,1fr)_auto] sm:gap-x-4'
      data-daily-history-item={number}
      data-result={result}
    >
      {model ? (
        <img
          src={model.images[160]}
          alt=''
          width={Math.round(160 * model.aspect)}
          height={160}
          loading='lazy'
          decoding='async'
          draggable='false'
          className='row-span-2 h-16 w-full select-none object-contain sm:row-span-1 sm:h-20'
        />
      ) : (
        <span aria-hidden='true' className='row-span-2 h-16 sm:row-span-1 sm:h-20' />
      )}
      <div className='grid min-w-0 gap-1'>
        <p className='text-xs uppercase tracking-wide text-atlas-gold' data-daily-history-day={day}>
          #{number}
          <span aria-hidden='true'> · </span>
          <span className='sr-only'>, </span>
          {historyDayWords(day)}
        </p>
        <p className='grid grid-flow-col items-center justify-start gap-2 font-semibold leading-snug' data-daily-history-place=''>
          {answers.map((code) => (
            <CountryFlag key={code} code={code} className='h-4 w-[1.35rem]' />
          ))}
          <span className='min-w-0 break-words'>{model ? `${model.name}, ${answers.map((code) => countryName(code)).join(' and ')}` : `Landmark #${number}`}</span>
        </p>
        <p aria-hidden='true' className='text-sm' data-daily-history-marks=''>
          {resultMarks(guesses)}
        </p>
      </div>
      <p
        className={`grid grid-flow-col items-center gap-1.5 justify-self-start whitespace-nowrap rounded-full border px-3 py-1 text-sm font-semibold tabular-nums sm:justify-self-auto ${RESULT_LOOK[result]}`}
        data-daily-history-result={result}
      >
        {won ? <FaTrophy aria-hidden='true' className='h-3.5 w-3.5 text-atlas-gold' /> : null}
        <span aria-hidden='true'>{done ? scoreWords(guesses, won) : 'Unfinished'}</span>
        <span className='sr-only'>{historyResultWords(entry)}</span>
      </p>
    </li>
  );
}

export default DailyHistoryItem;
