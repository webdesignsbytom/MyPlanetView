import React, { useCallback } from 'react';
import { Link } from 'react-router-dom';
// Icons: Feather's, as the shop's
import { FiCheck } from 'react-icons/fi';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import EntryStamp from '@/components/passport/EntryStamp';
import LandmarkStamp from '@/components/passport/LandmarkStamp';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';

/**
 * The passport advert drawn as a page of the passport itself (components/passport/PassportLeaf.jsx
 * and PassportVisaPage.jsx; 29 Dec 2026, the user: "a passport has nothing to do with the scrap
 * book"): the book's cream paper with its faint printed rings and the page block's edges round it,
 * the running head ("My Planet View" and "Passport"), and on a wide screen an open spread with
 * the fold down the middle. The left-hand page: its hook in the visa page's lettering, `note` under
 * it as a visa page's status line, what you get (`info`), its points and the button; the right-hand
 * page: a country's entry stamp (`entry`, EntryStamp's) and landmark stamps (`stamps`, LandmarkStamp's),
 * as a visa page has them, printed clean. On a phone one page: the words, the stamps, the points and
 * the button.
 * Always the light paper (the map page is the same in light and dark mode). One link, as
 * HouseCardFrame's, telling analytics only which card.
 */
function HouseCardPassport({ cardKey, to, label, hook, info, note, entry, stamps = [], points = [], cta, onOpen = null }) {
  const seen = useCallback(() => trackHouseCardShown(cardKey), [cardKey]);
  const seenRef = useSeenOnce(seen);

  return (
    <Link
      ref={seenRef}
      to={to}
      onClick={() => {
        trackHouseCardChosen(cardKey);
        onOpen?.();
      }}
      aria-label={label}
      data-house-card={cardKey}
      data-house-look='passport'
      className='poster-look grid w-full bg-paper-cream p-1 text-left [color-scheme:light]'
    >
      <span
        aria-hidden='true'
        className='passport-pages relative grid bg-paper-cream bg-[repeating-radial-gradient(circle_at_50%_45%,transparent_0_14px,color-mix(in_oklab,var(--colour9)_7%,transparent)_14px_15px)] text-colour4 sm:bg-[length:50%_100%]'
      >
        <span className='grid border-b border-dashed border-colour9/50 px-5 py-1.5 text-center font-travel text-xs uppercase tracking-2xl text-colour9 sm:grid-cols-2 sm:py-2'>
          <span data-house-kicker=''>
            My Planet View
            <span className='sm:hidden'> · Passport</span>
          </span>
          <span className='hidden sm:block'>Passport</span>
        </span>
        <span className="grid gap-5 px-5 py-4 [grid-template-areas:'words'_'stamps'_'points'_'cta'] sm:grid-cols-2 sm:gap-x-16 sm:gap-y-4 sm:px-8 sm:py-6 sm:[grid-template-areas:'words_stamps'_'points_stamps'_'cta_stamps']">
          <span className='grid content-start gap-2 [grid-area:words]'>
            <span data-house-hook='' className='font-travel text-3xl uppercase leading-tight text-colour6'>
              {hook}
            </span>
            {note ? <span className='text-sm text-colour9'>{note}</span> : null}
            <span data-house-info='' className='leading-relaxed'>
              {info}
            </span>
          </span>
          <span data-house-art='stamps' className='grid grid-cols-2 content-center items-center justify-items-center gap-x-4 gap-y-3 [grid-area:stamps]'>
            <span className='col-span-2 grid w-full max-w-56 justify-self-center'>
              <EntryStamp countryCode={entry.countryCode} status='VISITED' enteredOn={entry.enteredOn} worn={false} />
            </span>
            {stamps.map((stamp) => (
              <span key={stamp.landmarkId} className={`grid w-full max-w-32 ${stamps.length % 2 && stamp === stamps[stamps.length - 1] ? 'col-span-2' : ''}`}>
                <LandmarkStamp stamp={stamp} countryCode={entry.countryCode} worn={false} />
              </span>
            ))}
          </span>
          {points.length ? (
            <span data-house-points='' className='grid content-start gap-1.5 text-sm leading-snug [grid-area:points]'>
              {points.map((point) => (
                <span key={point} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-2'>
                  <FiCheck className='translate-y-0.5 text-colour9' />
                  <span>{point}</span>
                </span>
              ))}
            </span>
          ) : null}
          <span data-house-cta='' className='btn-atlas grid-flow-col gap-2 justify-self-start [grid-area:cta] [--btn-leading:1.25rem] [--btn-pad-x:1rem] [--btn-pad-y:0.4rem] [--btn-size:0.9rem] sm:[--btn-pad-x:1.75rem] sm:[--btn-size:1rem]'>
            <span>{cta}</span>
            <PlaneArrow />
          </span>
        </span>
        <span className='grid px-5 py-1 text-center font-travel text-sm text-colour9 sm:grid-cols-2 sm:px-8 sm:py-2'>
          <span className='hidden text-left sm:block'>12</span>
          <span className='sm:text-right'>13</span>
        </span>
        <span className='passport-fold pointer-events-none absolute inset-y-0 left-1/2 hidden w-12 -translate-x-1/2 sm:block' />
      </span>
    </Link>
  );
}

export default HouseCardPassport;
