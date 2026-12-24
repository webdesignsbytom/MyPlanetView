import React from 'react';
// Components
import OneShotPicture from './OneShotPicture';
import OneShotSeenStamp from './OneShotSeenStamp';
import NewTabHint from '@/components/common/NewTabHint';

const CREDIT_LINK = 'underline underline-offset-2 hover:text-(--atlas-gold)';
// Words over a photo keep a soft dark edge, so they read on a light one too
const ON_PHOTO = '[text-shadow:0_1px_4px_var(--photo-stage)]';

/**
 * The top of a Life's One Shots dialog (18 Dec 2026, the user's design), across the dialog
 * (Modal's `hero`): its picture, the map's own photo of it once its tick has one (`ownPhoto`,
 * named `ownAlt`), else its Commons photo (`photo`); over its top, on a shade fading into it, its
 * name (the dialog's title, `titleId`), its list and group in gold (`kicker`), and, not ticked, an
 * empty ring and `notYetText` ("Not yet seen"). Ticked (22 Dec 2026, the user's pick from the
 * design lab, "Stamped ticket"), the gold stamp (OneShotSeenStamp: `stamp`, its `top`, `bottom`
 * and `word`) says when and where in place of that line, which is written out for a screen reader
 * (`tickText`, "Seen: June 2013, in Ireland"). The Commons photo's credit, which its licence asks
 * for, over its foot, and a gold line along it. `bar` (the tick's photo bar, OneShotPhotoBar)
 * joins under the photo, the stamp hanging over its end where there's room. Room is left on the
 * right for the dialog's close stamp.
 */
function OneShotHero({ titleId, name, kicker, ticked, tickText, notYetText = 'Not yet seen', stamp = null, bar = null, photo, ownPhoto = null, ownAlt = '', ownCount = 0 }) {
  return (
    <div className='grid' data-one-shot-top=''>
      <div className='relative grid'>
        <div
          className='relative grid aspect-[4/3] grid-rows-[auto_minmax(0,1fr)_auto] overflow-hidden bg-photo-stage text-(--atlas-cream)'
          data-one-shot-hero=''
          data-one-shot-own-photos={ownPhoto ? ownCount : undefined}
        >
          {ownPhoto ? (
            <img src={ownPhoto.displayUrl || ownPhoto.thumbUrl} alt={ownAlt} className='absolute inset-0 h-full w-full object-cover' />
          ) : (
            <OneShotPicture photo={photo} className='absolute inset-0 h-full w-full' />
          )}

          <div className={`relative grid content-start gap-1 bg-linear-to-b from-photo-stage/80 via-photo-stage/40 to-transparent pt-4 pr-16 pb-10 pl-5 ${ON_PHOTO}`}>
            <h2 id={titleId} className='font-atlas text-2xl font-bold uppercase leading-tight tracking-wide [overflow-wrap:anywhere]'>
              {name}
            </h2>
            <p className='text-xs font-semibold uppercase tracking-[0.15em] text-(--atlas-gold)'>{kicker}</p>
            {ticked ? (
              <p className='sr-only' data-one-shot-tick=''>
                {tickText}
              </p>
            ) : (
              <p className='mt-1 grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 text-sm' data-one-shot-not-ticked=''>
                <span aria-hidden='true' className='size-4 rounded-full border-2 border-(--atlas-cream)' />
                <span>{notYetText}</span>
              </p>
            )}
          </div>

          {!ownPhoto && photo ? (
            // Clear of the stamp in the corner once ticked
            <p
              className={`relative row-start-3 bg-linear-to-t from-photo-stage/80 to-transparent pt-6 pb-2 pl-5 text-xs leading-snug [overflow-wrap:anywhere] ${ticked ? 'pr-28 nophone:pr-40' : 'pr-5'} ${ON_PHOTO}`}
            >
              Photo:{' '}
              <a href={photo.source} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
                {photo.author}
                <NewTabHint />
              </a>
              {photo.licence ? ', ' : null}
              {photo.licence && photo.licenceUrl ? (
                <a href={photo.licenceUrl} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
                  {photo.licence}
                  <NewTabHint />
                </a>
              ) : (
                photo.licence
              )}
            </p>
          ) : null}
          {/* A gold line along the picture's foot, with no gap under it (18 Dec 2026, the user's wish) */}
          <div aria-hidden='true' className='atlas-rule absolute inset-x-0 bottom-0 h-px' data-one-shot-hero-rule='' />
        </div>
        {ticked && stamp ? (
          <OneShotSeenStamp id={`${String(titleId).replace(/[^\w-]/g, '')}-stamp`} top={stamp.top} bottom={stamp.bottom} word={stamp.word} hang={Boolean(bar)} />
        ) : null}
      </div>
      {bar}
    </div>
  );
}

export default OneShotHero;
