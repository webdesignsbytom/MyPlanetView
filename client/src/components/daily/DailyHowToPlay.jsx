import React from 'react';
// Components
import GuideSection from '@/components/countries/GuideSection';
// Utils
import { DAILY_GUESSES, DAILY_HINT_AFTER } from '@/utils/daily/dailyRules';
import { squareKey } from '@/utils/daily/dailyWords';

const RULES = [
  'Every day there’s a new landmark, drawn as a little 3D model. Which country is it in?',
  `You have ${DAILY_GUESSES} guesses. After each miss you’re told how far the landmark is from the middle of the country you guessed, and which way to look.`,
  `Miss ${DAILY_HINT_AFTER} times and its name shows as a hint.`,
  'Everyone gets the same landmark, and the next one comes at midnight UTC.',
  'Your guesses and your record are kept in this browser, so there’s nothing to sign up for.',
];

/**
 * The rules, the squares' key (its distances in the viewer's `unit`, km in the first render) and
 * where results are kept: all in the first render. Drawn straight on the page's ground, as
 * About's story and a guide's overview (21 Dec 2026, the user's wish: it was a card): the heading
 * on the left, a gold line, the words on the right (GuideSection, its colours from
 * styles/countryGuide.css, which the page loads).
 */
function DailyHowToPlay({ unit = 'km' }) {
  return (
    <GuideSection id='daily-how-title' kicker='The rules' title='How to play' columns data-daily-how=''>
      <ul className='grid list-disc gap-2 pl-5 text-lg leading-relaxed marker:text-ground-gold'>
        {RULES.map((rule) => (
          <li key={rule}>{rule}</li>
        ))}
      </ul>
      <div className='grid gap-3'>
        <h3 className='text-sm font-semibold uppercase tracking-xl text-ground-title'>The squares in your result</h3>
        <ul className='grid gap-1.5 text-lg' data-daily-key=''>
          {squareKey(unit).map(([square, words]) => (
            <li key={square} className='grid grid-cols-[1.5rem_minmax(0,1fr)] items-center gap-3'>
              <span aria-hidden='true' className='text-lg leading-none'>
                {square}
              </span>
              <span>{words}</span>
            </li>
          ))}
        </ul>
        <p className='guide-muted'>The arrows point the way from your guess to the landmark.</p>
      </div>
    </GuideSection>
  );
}

export default DailyHowToPlay;
