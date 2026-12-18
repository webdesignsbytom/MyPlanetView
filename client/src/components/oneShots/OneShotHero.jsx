import React from 'react';
// Icons
import { FaCheck } from 'react-icons/fa';
// Components
import OneShotPicture from './OneShotPicture';

const CREDIT_LINK = 'underline underline-offset-2 hover:text-(--atlas-gold)';
// Words over a photo keep a soft dark edge, so they read on a light one too
const ON_PHOTO = '[text-shadow:0_1px_4px_var(--photo-stage)]';

/**
 * The top of a Life's One Shots dialog (18 Dec 2026, the user's design), across the dialog
 * (Modal's `hero`): its picture, the map's own photo of it once its tick has one (`ownPhoto`,
 * named `ownAlt`), else its Commons photo (`photo`); over its top, on a shade fading into it, its
 * name (the dialog's title, `titleId`), its list and group in gold (`kicker`), and whether it's
 * ticked: an empty ring and `notYetText` ("Not yet seen"), or the burgundy seal with its gold tick and
 * `tickText` ("Seen: June 2013, in Ireland"). The Commons photo's credit, which its licence asks
 * for, over its foot, and a gold line along it. Room is left on the right for the dialog's close
 * stamp.
 */
function OneShotHero({ titleId, name, kicker, ticked, tickText, notYetText = 'Not yet seen', photo, ownPhoto = null, ownAlt = '', ownCount = 0 }) {
  return (
    <div className='relative grid aspect-[4/3] grid-rows-[auto_minmax(0,1fr)_auto] overflow-hidden bg-photo-stage text-(--atlas-cream)' data-one-shot-hero='' data-one-shot-own-photos={ownPhoto ? ownCount : undefined}>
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
        <p className='mt-1 grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 text-sm' data-one-shot-tick={ticked ? '' : undefined} data-one-shot-not-ticked={ticked ? undefined : ''}>
          {ticked ? (
            // The card's seal (OneShotCard): the "Tick it" button's burgundy, its tick gold
            <span aria-hidden='true' className='atlas-seal grid size-5 place-items-center text-[0.6rem]'>
              <FaCheck />
            </span>
          ) : (
            <span aria-hidden='true' className='size-4 rounded-full border-2 border-(--atlas-cream)' />
          )}
          <span>{ticked ? tickText : notYetText}</span>
        </p>
      </div>

      {!ownPhoto && photo ? (
        <p className={`relative row-start-3 bg-linear-to-t from-photo-stage/80 to-transparent px-5 pt-6 pb-2 text-xs leading-snug [overflow-wrap:anywhere] ${ON_PHOTO}`}>
          Photo:{' '}
          <a href={photo.source} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
            {photo.author}
          </a>
          {photo.licence ? ', ' : null}
          {photo.licence && photo.licenceUrl ? (
            <a href={photo.licenceUrl} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
              {photo.licence}
            </a>
          ) : (
            photo.licence
          )}
        </p>
      ) : null}
      {/* A gold line along the picture's foot, with no gap under it (18 Dec 2026, the user's wish) */}
      <div aria-hidden='true' className='atlas-rule absolute inset-x-0 bottom-0 h-px' data-one-shot-hero-rule='' />
    </div>
  );
}

export default OneShotHero;
