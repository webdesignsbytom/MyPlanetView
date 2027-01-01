import React, { useCallback, useId } from 'react';
import { Link } from 'react-router-dom';
// Icons: Feather's, as the shop's
import { FiCheck } from 'react-icons/fi';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import CountryStamp from '@/components/common/CountryStamp';
import Postmark from '@/components/common/Postmark';
import PassportOfficeStamp from '@/components/passport/PassportOfficeStamp';
import HousePhotos from './HousePhotos';
import HouseTicketFill from './HouseTicketFill';
import { NOTCH, TICKET_THEMES } from './houseTicketLooks';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
// Styles
import '@/styles/stubTicket.css';
import '@/styles/houseTicket.css';

/**
 * The ticket's picture (`art`): little photos, a row of country stamps (`stamps`, each
 * `{ code, ink, rotate }`, CountryStamp's; three across, as big as they read), a postmark (`{ top, bottom, middle }`) or the passport
 * office's stamp, the last two in the look's ink.
 */
function TicketArt({ art, look }) {
  const id = useId();
  if (art.stamps)
    return (
      <span className='grid grid-cols-3 items-center gap-x-6 gap-y-3 px-4 sm:gap-x-10 sm:gap-y-4 sm:px-16' data-house-art='stamps'>
        {art.stamps.map((stamp) => (
          <CountryStamp key={stamp.code} id={`house-stamp-${stamp.code}${id}`} code={stamp.code} ink={stamp.ink} rotate={stamp.rotate} className='block h-auto w-full' />
        ))}
      </span>
    );
  if (art.photos) return <HousePhotos photos={art.photos} className={art.photos.length > 4 ? 'grid-cols-4 gap-3 px-1 py-1 sm:grid-cols-8 sm:gap-4' : 'grid-cols-4 gap-3 px-1 py-1 sm:gap-5 sm:px-10'} />;
  if (art.postmark)
    return (
      <span className='grid justify-items-center' data-house-art='postmark'>
        <Postmark id={`house-postmark${id}`} worn={false} top={art.postmark.top} bottom={art.postmark.bottom} middle={art.postmark.middle} className={`block h-auto w-32 -rotate-6 sm:w-40 ${look.ink}`} />
      </span>
    );
  return (
    <span className='grid justify-items-center' data-house-art='office'>
      <span className='block w-32 -rotate-6 sm:w-40'>
        <PassportOfficeStamp ink={look.ink} />
      </span>
    </span>
  );
}

/**
 * Our own advert drawn as a share card (utils/shareCard/ticketCards.js, /dev/share-cards; 29 Dec
 * 2026, the user's wish: "try another version ... in this style", then "do the rest of that set in
 * the alternating styles of these 3 colour themes"): a ticket in `theme`'s look (TICKET_THEMES) on
 * its ground, the world faint across both; along its top a barcode and `corner` (its class, as the
 * share card's date), "Admit one" on the admit one look, "From My Planet View" over its hook,
 * centred, then what you get (`info`), its picture (`art`), its points (each after a gold tick), the
 * button and, with `amount`, its price ("From" over it, `note` under it); then a perforation
 * punched at both ends and the stub's numbers (`stats`, `{ value, label }`, gold rules between),
 * as the share card's countries, continents and landmarks. The same words on a phone. One link,
 * as HouseCardFrame's, telling analytics only which card.
 */
function NaturalTicket({ cardKey, to, label, theme = 'cream', corner, hook, info, art = null, points = [], cta, amount = null, note = '', stats = [], onOpen = null }) {
  const seen = useCallback(() => trackHouseCardShown(cardKey), [cardKey]);
  const seenRef = useSeenOnce(seen);
  const look = TICKET_THEMES[theme] ?? TICKET_THEMES.cream;
  // A stub with a price ("£47.99") has its numbers a size down, all alike, so they keep clear of
  // the rules and their names stay in line
  const figureSize = stats.some((stat) => stat.value.length > 4) ? 'text-2xl sm:text-4xl' : 'text-3xl sm:text-5xl';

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
      data-house-look={theme}
      className={`relative isolate grid w-full overflow-hidden p-3 sm:p-5 ${look.ground}`}
    >
      <span aria-hidden='true' className={`house-world inset-0 -z-[1] ${look.groundWorld}`} />
      <span aria-hidden='true' className={`${look.ticket} relative isolate grid overflow-hidden text-center`}>
        <span className={`house-world -inset-3 -z-[1] sm:-inset-5 ${look.faceWorld}`} />
        <span className='grid gap-4 px-5 pb-6 pt-5 sm:gap-5 sm:px-10 sm:pb-8 sm:pt-8'>
          <span className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4'>
            <span data-barcode='' className={`atlas-barcode h-6 w-20 sm:h-8 sm:w-32 ${look.barcode}`} />
            <span data-house-corner='' className={`justify-self-end text-xs font-bold uppercase tracking-wide sm:text-sm ${look.corner}`}>
              {corner}
            </span>
          </span>
          <span className='grid justify-items-center gap-1 sm:gap-2'>
            {look.admit ? (
              <span data-house-admit='' className='text-sm font-bold uppercase tracking-xl text-atlas-gold sm:text-base'>
                Admit one
              </span>
            ) : null}
            <span data-house-kicker='' className={`text-2xs font-bold uppercase tracking-xl sm:text-xs ${look.kicker}`}>
              From My Planet View
            </span>
            <span data-house-hook='' className={`text-balance text-2xl font-bold leading-tight sm:text-4xl ${look.title}`}>
              {hook}
            </span>
          </span>
          <span data-house-info='' className='max-w-prose justify-self-center leading-relaxed'>
            {info}
          </span>
          {art ? <TicketArt art={art} look={look} /> : null}
          {points.length ? (
            <span data-house-points='' className='grid gap-x-6 gap-y-1.5 justify-self-center text-left text-sm leading-snug sm:grid-cols-2'>
              {points.map((point) => (
                <span key={point} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-2'>
                  <FiCheck className={`translate-y-0.5 ${look.tick}`} />
                  <span>{point}</span>
                </span>
              ))}
            </span>
          ) : null}
          <span className='grid grid-flow-col items-center justify-center gap-5'>
            <span data-house-cta='' className='btn-atlas grid-flow-col gap-2 [--btn-leading:1.25rem] [--btn-pad-x:1rem] [--btn-pad-y:0.4rem] [--btn-size:0.9rem] sm:[--btn-pad-x:1.75rem] sm:[--btn-size:1rem]'>
              <span>{cta}</span>
              <PlaneArrow />
            </span>
            {amount ? (
              <span className='grid text-left' data-house-price=''>
                <span className={`text-2xs font-bold uppercase tracking-xl ${look.from}`}>From</span>
                <span className={`text-xl font-bold leading-tight ${look.price}`}>{amount}</span>
                <span className={`text-xs ${look.note}`}>{note}</span>
              </span>
            ) : null}
          </span>
        </span>
        {stats.length ? (
          <span data-house-stats='' className={`relative grid grid-cols-3 border-t border-dashed px-2 pb-6 pt-5 sm:border-t-2 sm:px-8 sm:pb-8 sm:pt-6 ${look.line}`}>
            <span className={`${NOTCH} -left-2.5 ${look.notch}`} />
            <span className={`${NOTCH} -right-2.5 ${look.notch}`} />
            {stats.map((stat, at) => (
              <span key={stat.label} className={`grid content-start justify-items-center gap-1 px-1 sm:gap-2 ${at ? 'border-l border-atlas-gold-muted' : ''}`}>
                <span className={`font-bold leading-none ${figureSize} ${look.figure}`}>{stat.value}</span>
                <span className={`text-2xs font-bold uppercase tracking-wide sm:text-xs sm:tracking-xl ${look.label}`}>{stat.label}</span>
              </span>
            ))}
          </span>
        ) : null}
        <span data-ticket-line='' className='stub-ticket-line' />
      </span>
    </Link>
  );
}

/**
 * `fill`: the advert fills its box, whatever its size (HouseTicketFill; docs/adverts/PLACEMENTS.md,
 * the boxes); else it's as tall as its words, at its box's width.
 */
function HouseCardTicket({ fill = false, ...props }) {
  return fill ? <HouseTicketFill {...props} /> : <NaturalTicket {...props} />;
}

export default HouseCardTicket;
