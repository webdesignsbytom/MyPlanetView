import React from 'react';
// Constants
import { VS_PAGE_URL } from '@/utils/constants/routes';
// Utils
import { VS_CARD } from '@/utils/challenges/challengeWords';
// Components
import ButtonLink from '@/components/common/ButtonLink';
import VsModeStamp from '@/components/vs/VsModeStamp';

/**
 * Vs mode on the challenges page (26 Nov 2026: everything compared at once, with medals, no
 * dates; 19 Dec 2026, the user's wish: "vs mode needs a bg vs mode stamp like our company stamp
 * on the contact page. and a proper button to open it"): a navy card (cream in dark mode) laid out
 * as a ticket (the same day, the user's wish: "the badge inside the container ... a dashed vertical
 * line to the left of the badge ... a dashed horizontal line below 'Vs mode' which intersects with
 * the vertical one"): its kicker and title, a dashed line under them running across to the
 * stamp's, then its words and the burgundy "Open Vs mode"; Vs mode's round gold stamp whole in its
 * own part on the right, a dashed line down the card between them. On a phone the stamp is under
 * the words, a dashed line across between them.
 */
function VsModeCard() {
  return (
    <section aria-labelledby='challenges-vs-heading' data-vs-card='' className='atlas-card grid overflow-hidden sm:grid-cols-[minmax(0,1fr)_17rem]'>
      <div className='grid content-start'>
        <div className='grid justify-items-start gap-4 px-6 pb-5 pt-8 sm:px-10 sm:pt-10'>
          <p className='text-2xs uppercase tracking-xl text-atlas-gold'>{VS_CARD.kicker}</p>
          <h2 id='challenges-vs-heading' className='text-3xl font-bold uppercase leading-tight tracking-wide text-atlas-title sm:text-4xl'>
            {VS_CARD.title}
          </h2>
        </div>
        {/* Under the title, across to the line down the card */}
        <span aria-hidden='true' data-vs-line='across' className='border-t-2 border-dashed border-atlas-gold-muted' />
        <div className='grid justify-items-start gap-4 px-6 pb-8 pt-5 sm:px-10 sm:pb-10'>
          <p className='max-w-prose leading-relaxed'>{VS_CARD.text}</p>
          <ButtonLink to={VS_PAGE_URL}>{VS_CARD.link}</ButtonLink>
        </div>
      </div>
      {/* The stamp's own part: the line down the card on its left (across, above it, on a phone) */}
      <div data-vs-line='down' className='grid place-items-center border-t-2 border-dashed border-atlas-gold-muted px-6 py-8 sm:border-l-2 sm:border-t-0 sm:px-10'>
        <VsModeStamp className='pointer-events-none max-w-40 sm:max-w-52' />
      </div>
    </section>
  );
}

export default VsModeCard;
