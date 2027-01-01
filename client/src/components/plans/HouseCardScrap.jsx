import React, { useCallback, useId } from 'react';
import { Link } from 'react-router-dom';
// Icons: Feather's, as the shop's
import { FiCheck } from 'react-icons/fi';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import CountryStamp from '@/components/common/CountryStamp';
import BinderRings from '@/components/scrapbook/art/BinderRings';
import Doodle from '@/components/scrapbook/art/Doodle';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
// Styles
import '@/styles/scrapbook.css';

/** The page's picture (`art`): the country stamps pressed on it (`stamps`, each `{ code, ink, rotate }`, CountryStamp's). */
function ScrapArt({ art }) {
  const id = useId();
  if (!art?.stamps) return null;
  return (
    <span className='grid grid-cols-3 content-center items-center gap-x-6 gap-y-4 px-2 [grid-area:art] sm:grid-cols-2 sm:gap-x-5 sm:gap-y-6 sm:px-0' data-house-art='stamps'>
      {art.stamps.map((stamp) => (
        <CountryStamp key={stamp.code} id={`house-scrap-stamp-${stamp.code}${id}`} code={stamp.code} ink={stamp.ink} rotate={stamp.rotate} worn={false} className='block h-auto w-full' />
      ))}
    </span>
  );
}

/**
 * Our own advert drawn as a page of the scrapbook (styles/scrapbook.css, components/scrapbook/
 * ScrapbookEntry.jsx, the user's design; 29 Dec 2026, the user's wish for the feature adverts: "try
 * a different style. i cant have every set the same"): a page of card (`paper`: kraft, chalk,
 * corners or postcard, the scrapbook's four) punched for the ring binder, "From My Planet View"
 * typed over its hook in the scrapbook's handwriting and its pen swoosh, then the scrapbook's note
 * card clipped on: "Good to know", what you get (`info`), its points (each after a tick in the
 * card's accent) and its facts typed in rows (`facts`, `{ label, value }`), as a sight's are; the
 * button under it; its picture (`art`) beside the words on a wide screen, between the hook and
 * the card on a phone, the button last; a doodle in its top corner, as the scrapbook's pages have
 * (`doodle`, one of its doodles). The same words on a phone. One link, as HouseCardFrame's, telling analytics only which card.
 */
function HouseCardScrap({ cardKey, to, label, paper = 'kraft', doodle = 'plane', hook, info, art = null, points = [], facts = [], cta, onOpen = null }) {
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
      data-house-look='scrap'
      data-scrap-design=''
      data-paper={paper}
      className='scrap-page grid w-full text-left'
    >
      <BinderRings />
      <Doodle name={doodle} className='scrap-corner-doodle' pen={1.5} />
      <span
        aria-hidden='true'
        className="grid gap-5 [grid-template-areas:'title'_'art'_'card'_'cta'] sm:grid-cols-[minmax(0,1fr)_13rem] sm:gap-x-8 sm:[grid-template-areas:'title_art'_'card_art'_'cta_art']"
      >
          <span className='grid gap-1 [grid-area:title]'>
            <span data-house-kicker='' className='font-(family-name:--typed) text-xs uppercase tracking-widest'>
              From My Planet View
            </span>
            <span data-house-hook='' className='scrap-title'>
              {hook}
            </span>
            <Doodle name='swoosh' className='scrap-swoosh' pen={2.2} />
          </span>
          <span className='scrap-about w-full [grid-area:card]'>
            {paper === 'kraft' ? <Doodle name='clip' className='scrap-clip' /> : null}
            <span className='scrap-about-words'>
              <span className='scrap-about-heading'>Good to know</span>
              <span data-house-info='' className='scrap-about-text'>
                {info}
              </span>
              {points.length ? (
                <span data-house-points='' className='grid gap-1.5 text-sm leading-snug'>
                  {points.map((point) => (
                    <span key={point} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-2'>
                      <FiCheck className='translate-y-0.5 text-(--accent)' />
                      <span>{point}</span>
                    </span>
                  ))}
                </span>
              ) : null}
              {facts.length ? (
                <dl data-house-facts='' className='scrap-facts'>
                  {facts.map((fact) => (
                    <div key={fact.label}>
                      <dt>{fact.label}</dt>
                      <dd>{fact.value}</dd>
                    </div>
                  ))}
                </dl>
              ) : null}
            </span>
          </span>
          <span data-house-cta='' className='btn-atlas grid-flow-col gap-2 justify-self-start [grid-area:cta] [--btn-leading:1.25rem] [--btn-pad-x:1rem] [--btn-pad-y:0.4rem] [--btn-size:0.9rem] sm:[--btn-pad-x:1.75rem] sm:[--btn-size:1rem]'>
            <span>{cta}</span>
            <PlaneArrow />
          </span>
        <ScrapArt art={art} />
      </span>
    </Link>
  );
}

export default HouseCardScrap;
