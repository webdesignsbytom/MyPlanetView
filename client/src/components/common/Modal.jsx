import React, { useId } from 'react';
// Hooks
import useModalA11y from '@/hooks/useModalA11y';
// Components
import PaperStripHeader from './PaperStripHeader';
import CloseStamp from './CloseStamp';
import { useAtlasLook } from '@/components/site/siteLook';

// A centred dialog over a dimmed page, as travel paperwork (the map panels' look): cream
// paper in the ticket edge, a parchment title strip and a round close stamp. Focus is
// trapped inside, Escape closes it, and a press on the dimmed page outside closes it. `wide`
// for the photo viewer and the Travel Desk. It's never taller than the screen: the title
// strip and its close stamp stay put and the body scrolls inside the dialog. (The dimmed
// page used to scroll instead, and a press on its scrollbar counted as one outside the
// dialog, closing it.) `fill` (the photo viewer): on phones it takes the map panels' box,
// the whole screen but for 0.75rem all round, as a country's ticket does (17 Nov 2026, the
// user's wish). `closeOutside` false (a form whose words would be lost: the bucket list's tick)
// leaves it open when the dimmed page is pressed, so only its close stamp or Escape shuts it
// (14 Dec 2026, the user's report: reaching for the scrollbar, a press just outside lost the
// form). In the atlas look (every page's since 4 Dec 2026, the map's too) it's the atlas
// card, as the map's panels (MapPanel): the gold-edged navy panel and the atlas's form fields.
// `bare` (the photo viewer; 15 Dec 2026, the user's wish: "get rid of the top row entirely …
// just make the close button be in the top right"): no title strip, the title kept for screen
// readers, and the close stamp alone in the top right corner, over the body, which leaves it room
// (its first row). `widest` (the photo viewer too): 72rem, room for a big picture. `roomy` (the
// share dialog, 17 Dec 2026, the user's design): 42rem, room for its picture of the map beside its
// name, with `plainTitle` (PaperStripHeader's: the title bigger, in cream, not in capitals).
// (`split`, the share dialog's top kept put while its rows scrolled on their own, 17 Dec 2026, went
// on 21 Dec 2026, the user's wish: "i dont like the section at the bottom having a scroll bar. the
// whole component should scroll instead. except the header fixed at the top", as every dialog does.)
// `fixedBody` (the share dialog's loading stamp, the same day: "the loading container … should be
// the same shape and size as the open modal"): the body's one row, as Tailwind classes
// (`grid-rows-[minmax(0,32rem)]`): that tall, less where the screen is shorter, never scrolling.
// `fit` (the photo viewer, with `bare`; 17 Dec 2026, the user's wishes: "we need to stop having all
// this empty space", "i dont like containers changing size once open"): no width of its own, so it's
// exactly as big as what's in it (the photo viewer's photo area, a fixed size from the screen's),
// on a phone the whole screen, square-cornered, with no room round it (29 Dec 2026, the user's wish:
// "full screen size as well so you cant see any of the panels behind them"), and 1rem inside it all round (0.75rem over and under on a
// phone held sideways), so the row of buttons under the photo has as much room under it as over it
// ("the buttons are not evenly aligned vertically"); its close stamp sits inside the photo area's
// top right corner, 0.5rem in from it.
// `hero` (Life's One Shots' dialog; 18 Dec 2026, the user's design): a function given the title's
// id that draws the dialog's top, a picture across its whole width with the title in it (an h2
// with that id). No title strip: the body starts with it, edge to edge, and it scrolls away with
// the body; the close stamp stays in the dialog's top right corner over it.
// `planner` (the trip planner, 23 Dec 2026, the user's wish: "slightly wider on large screens"): narrow's
// 28rem, 36rem from a laptop's width up, and always the same height (52rem, or the screen's): the
// steps change what's inside, never the card (the user: "fix them all to the size of the first one"),
// the second row of its body (the form) filling what the cover leaves.
// `narrow` (earlier the trip planner; 19 Dec 2026, the user's design): 28rem, a tall card as drawn.
const WIDTHS = { narrow: 'max-w-md', planner: 'max-w-md lg:max-w-xl', usual: 'max-w-lg', roomy: 'max-w-2xl', wide: 'max-w-4xl', widest: 'max-w-6xl' };

function Modal({
  title,
  onClose,
  children,
  wide = false,
  widest = false,
  roomy = false,
  narrow = false,
  planner = false,
  plainTitle = false,
  fixedBody = null,
  fill = false,
  // On a phone (with `fill`, the dialog the screen's height) its body's content at least as tall
  // as the body, so a last row can sit at the bottom (the year in travel's Back and Next; 22 Dec
  // 2026, the user's wish). A 1fr row, never minmax(100%, auto): that one stayed the body's height
  // and a taller slide ran past it, its bottom padding left behind ("i cant scroll down all the way")
  stretchBody = false,
  // `phoneFull` (the year in travel; 29 Dec 2026, the user's wish: "these two need to be made full
  // screen on phones like we did with the others"): on a phone the whole screen, square-cornered,
  // with no room round it, as `fit` is; with `fill`, the screen's height too
  phoneFull = false,
  fit = false,
  closeOutside = true,
  bare = false,
  hero = null,
}) {
  const titleId = useId();
  const dialogRef = useModalA11y(onClose);
  const atlas = useAtlasLook();

  return (
    <div
      className={`fixed inset-0 z-50 grid grid-rows-[minmax(0,1fr)] place-items-center bg-scrim ${fit || phoneFull ? 'nophone:px-4 nophone:py-6' : fill ? 'p-3 nophone:px-4 nophone:py-6' : 'px-4 py-6'}`}
      onMouseDown={(e) => {
        if (closeOutside && e.target === e.currentTarget) onClose();
      }}
    >
      <div
        ref={dialogRef}
        role='dialog'
        aria-modal='true'
        aria-labelledby={titleId}
        data-atlas-card={atlas ? '' : undefined}
        className={`${atlas ? 'atlas-card atlas-fields' : 'ticket-edge rounded-lg bg-paper-cream'} relative grid max-h-full ${bare || hero ? 'grid-rows-[minmax(0,1fr)]' : 'grid-rows-[auto_minmax(0,1fr)]'} overflow-hidden text-colour4 ${
          fit ? 'max-w-full' : `w-full ${WIDTHS[widest ? 'widest' : wide ? 'wide' : roomy ? 'roomy' : planner ? 'planner' : narrow ? 'narrow' : 'usual']}`
        } ${fill ? 'phone:h-full' : ''} ${fit || phoneFull ? 'phone:rounded-none' : ''} ${planner ? 'h-[min(100%,52rem)]' : ''}`}
      >
        {hero ? (
          // On the dialog, not in the body, so it stays in its corner while the body scrolls
          // (18 Dec 2026, the user's wish: "the close button should be fixed at the top in that
          // position so it stays when we scroll"); first in the dialog, so it takes the focus
          <div className='absolute right-3 top-3 z-10 grid' data-modal-close=''>
            <CloseStamp label='Close' onClick={onClose} />
          </div>
        ) : bare ? (
          <>
            {/* First in the dialog, so it's what takes the focus as it opens */}
            <div className={`absolute z-10 grid ${fit ? 'right-6 top-6 sideways:top-5' : 'right-4 top-4'}`} data-modal-close=''>
              <CloseStamp label='Close' onClick={onClose} />
            </div>
            <h2 id={titleId} className='sr-only'>
              {title}
            </h2>
          </>
        ) : (
          <PaperStripHeader titleId={titleId} title={title} onClose={onClose} closeLabel='Close' plainTitle={plainTitle} />
        )}
        {/* One column as wide as the body (its scrollbar left out): an implicit column grew to
            its content, and the photo viewer's buttons ran onto the dialog's edge (19 Nov 2026, the audit) */}
        {/* A bare one's top as far down as its close stamp's (top-4): the photo viewer's picture
            starts level with it (15 Dec 2026, the user's wish) */}
        <div
          className={`grid min-h-0 min-w-0 grid-cols-[minmax(0,1fr)] gap-4 ${fit ? 'px-4 pb-4' : 'px-5 pb-6'} sideways:pb-3 ${hero ? 'pt-0' : `sideways:pt-3 ${bare ? 'pt-4' : 'pt-5'}`} ${
            fixedBody
              ? `overflow-hidden ${fixedBody}`
              : `content-start overflow-y-auto overscroll-contain ${planner ? 'grid-rows-[auto_1fr]' : ''} ${stretchBody ? 'phone:grid-rows-[1fr]' : ''}`
          }`}
          data-modal-body=''
        >
          {hero ? (
            // Edge to edge: out over the body's padding at both sides
            <div className='relative -mx-5 grid' data-modal-hero=''>
              {hero(titleId)}
            </div>
          ) : null}
          {children}
        </div>
      </div>
    </div>
  );
}

export default Modal;
