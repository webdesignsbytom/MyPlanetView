import React from 'react';
// Icons
import { FaBell } from 'react-icons/fa';
// Utils
import { newsLines } from '@/utils/challenges/challengeWords';
import { formatDay } from '@/utils/functions/dates';

/**
 * "Since you last looked" (docs/history/HISTORY.md job 23, the user's wish: "people can just check in and
 * see that their rank has changed or new results are in"): over the leaderboard, your place
 * then and now, each person's gain, who joined and the photos added, from the server's `news`.
 * Nothing on a first look, or when nothing changed. A polite status, so it's read once.
 */
function ChallengeNews({ challenge, unit }) {
  const lines = newsLines(challenge.news, challenge, { unit });
  if (!lines.length) return null;
  return (
    <section aria-labelledby='challenge-news-heading' className='grid gap-2 rounded-xl border border-atlas-gold-muted bg-atlas-gold/10 px-4 py-3' data-challenge-news=''>
      <h3 id='challenge-news-heading' className='grid grid-flow-col justify-start items-center gap-2 text-sm font-bold uppercase tracking-wider text-atlas-gold'>
        <FaBell aria-hidden='true' />
        <span>Since you last looked</span>
        <span className='text-xs font-normal normal-case tracking-normal opacity-80'>({formatDay(challenge.news.since)})</span>
      </h3>
      <ul role='status' className='grid gap-1 text-sm'>
        {lines.map((line) => (
          <li key={line} data-news-line=''>
            {line}
          </li>
        ))}
      </ul>
    </section>
  );
}

export default ChallengeNews;
