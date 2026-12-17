import React, { useId, useState } from 'react';
// Hooks
import { useTimeToNextDaily } from '@/hooks/useDailyNumber';
// Components
import Button from '@/components/common/Button';
import ShareLinkButton from '@/components/common/ShareLinkButton';
// Utils
import { DAILY_URL, countdownClock, countdownWords, resultText, scoreWords } from '@/utils/daily/dailyWords';
import { answerCodes } from '@/utils/daily/dailyRules';
import { countryName } from '@/utils/map/countries';
import { withThe } from '@/utils/map/travelStatWords';

/**
 * The day's game over: got it or not, the answer, the result to paste into chats (never the
 * answer: squares and arrows), "Copy the result" and "Share", this browser's record and the time
 * to the next landmark. A lost day's closest miss is in the viewer's `unit`.
 */
function DailyResult({ number, model, guesses, won, stats, unit = 'km' }) {
  const headingId = useId();
  const [copied, setCopied] = useState('');
  const text = resultText({ number, guesses, won }, { unit });
  const where = answerCodes(model)
    .map((code) => withThe(countryName(code)))
    .join(' and ');

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied('The result is copied: paste it into a chat.');
    } catch {
      setCopied('It couldn’t be copied here: select the result above and copy it.');
    }
  };

  return (
    <section aria-labelledby={headingId} className='grid gap-4' data-daily-result={won ? 'won' : 'lost'}>
      <div className='grid gap-1'>
        <h3 id={headingId} className='text-2xl font-semibold leading-tight text-atlas-title'>
          {won ? (guesses.length === 1 ? 'First time!' : `You got it in ${guesses.length}!`) : 'Not this time'}
        </h3>
        <p data-daily-answer=''>
          It’s {model.name}, in {where}.
        </p>
      </div>

      <div className='grid gap-2'>
        <p className='text-sm font-semibold'>Your result, {scoreWords(guesses, won)}</p>
        <p className='whitespace-pre-line break-words rounded-md border border-field-edge bg-field px-3 py-2 font-mono text-sm text-colour4' data-daily-share-text=''>
          {text}
        </p>
        <div className='grid gap-2 sm:grid-cols-2'>
          <Button onClick={copy}>Copy the result</Button>
          <ShareLinkButton
            link={DAILY_URL}
            message={resultText({ number, guesses, won }, { url: null, unit })}
            subject={`Daily landmark #${number}`}
            contentType='daily_landmark'
            name='your result'
            title='Share your result'
          >
            Share your result
          </ShareLinkButton>
        </div>
        <p role='status' className='min-h-5 text-sm'>
          {copied}
        </p>
      </div>

      <DailyStats stats={stats} />
      <DailyCountdown />
    </section>
  );
}

/** This browser's record: days played and won, the run of days won and the best. */
function DailyStats({ stats }) {
  const items = [
    ['Played', stats.played],
    ['Won', stats.won],
    ['Streak', stats.streak],
    ['Best streak', stats.best],
  ];
  return (
    <dl className='grid grid-cols-2 gap-2 sm:grid-cols-4' data-daily-stats=''>
      {items.map(([label, value]) => (
        <div key={label} className='grid justify-items-center gap-0.5 rounded-md border border-field-edge px-2 py-2 text-center'>
          <dt className='text-xs uppercase tracking-wide opacity-80'>{label}</dt>
          <dd className='text-2xl font-semibold tabular-nums'>{value}</dd>
        </div>
      ))}
    </dl>
  );
}

/** The time to the next landmark, ticking each second (UTC midnight). */
function DailyCountdown() {
  const ms = useTimeToNextDaily();
  if (ms === null) return null;
  return (
    <p className='text-sm' data-daily-countdown=''>
      Next landmark in <span aria-hidden='true' className='font-mono font-semibold tabular-nums'>{countdownClock(ms)}</span>
      <span className='sr-only'>{countdownWords(ms)}</span>
    </p>
  );
}

export default DailyResult;
