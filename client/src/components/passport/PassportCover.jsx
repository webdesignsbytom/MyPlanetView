import React from 'react';
// Components
import PassportChipMark from './PassportChipMark';
import PassportCrest from './PassportCrest';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Utils
import { passportCover } from '@/utils/passport/passportBook';

/**
 * The passport's cover, closed, as a real one: pebbled leather (by the owner's plan, `map.plan`:
 * Economy burgundy, Business navy, First Class black) foil-stamped in a book serif with the
 * site's name, the crest, "Passport", the map's name as a personalised line, the class it
 * travels in and the electronic passport's mark. A crease runs beside the spine. Business adds
 * a frame pressed blind into the leather, First Class a double one in foil. The leather and foil
 * colours come from the book's passport-* class. On wide screens it's one page wide, the shape
 * of a passport, and opens on its own spine. On a phone it fills the book's height (19 Dec 2026:
 * the book is as tall as its first page needs, as far as the screen allows), keeping a passport's
 * shape where the book is shorter than that, narrower and in the middle. `picture` (the map's welcome, 19 Dec 2026): a closed
 * passport on its own, hidden from screen readers, the shape of a passport at every width with
 * a book's rounded corners, its title no heading.
 */
function PassportCover({ map, headingId, picture = false }) {
  const cover = passportCover(map.plan);
  const Root = picture ? 'div' : 'section';
  const Title = picture ? 'p' : 'h2';
  return (
    <Root
      aria-labelledby={picture ? undefined : headingId}
      aria-hidden={picture ? 'true' : undefined}
      data-cover={map.plan?.id || 'FREE'}
      className={`passport-board relative grid aspect-[88/125] grid-rows-[auto_minmax(0,1fr)_auto] justify-items-center pb-7 pl-11 pr-8 pt-10 text-center font-passport ${
        picture ? 'w-full rounded-l-[0.25rem] rounded-r-[0.75rem]' : 'h-full max-w-full md:aspect-auto md:w-1/2'
      }`}
    >
      {/* The spine's rounded edge, and the hinge crease pressed in beside it */}
      <span aria-hidden='true' className='pointer-events-none absolute inset-y-0 left-0 w-5 bg-[linear-gradient(to_right,var(--cover-shade),transparent)]' />
      <span aria-hidden='true' className='pointer-events-none absolute inset-y-0 left-5 w-[3px] bg-[linear-gradient(to_right,var(--cover-shade),var(--cover-sheen))]' />
      {cover.frame === 'blind' ? (
        <span
          aria-hidden='true'
          className='pointer-events-none absolute inset-y-4 left-9 right-4 border border-[var(--cover-shade)] shadow-[inset_1px_1px_0_var(--cover-sheen),1px_1px_0_var(--cover-sheen)]'
        />
      ) : null}
      {cover.frame === 'foil' ? (
        <span
          aria-hidden='true'
          className='foil-raise pointer-events-none absolute inset-y-4 left-9 right-4 border-2 border-[var(--foil)] outline outline-1 outline-offset-[3px] outline-[var(--foil)]'
        />
      ) : null}

      <p className='foil-text pl-[0.45em] text-sm font-bold uppercase tracking-3xl'>{CompanyName}</p>

      <div className='grid content-center justify-items-center gap-5'>
        <PassportCrest className='w-[min(66%,14rem)]' />
        <Title id={picture ? undefined : headingId} className='foil-text pl-[0.3em] text-3xl font-bold uppercase leading-none tracking-2xl sm:text-4xl'>
          Passport
        </Title>
      </div>

      <div className='grid justify-items-center gap-2.5'>
        <p className='foil-text max-w-full text-balance break-words pl-[0.2em] text-sm font-bold uppercase tracking-xl'>{map.name}</p>
        <p className='foil-text pl-[0.45em] text-2xs font-bold uppercase tracking-3xl'>{cover.label}</p>
        <PassportChipMark className='foil-raise w-10 text-[var(--foil)]' />
      </div>
    </Root>
  );
}

export default PassportCover;
