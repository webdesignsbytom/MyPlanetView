import React from 'react';
// Hooks
import useMapPanel from '@/hooks/useMapPanel';
// Components
import CloseStamp from '@/components/common/CloseStamp';
import { useAtlasLook } from '@/components/site/siteLook';

// Where the perforation meets the ticket's top and bottom edges: half-circle punches,
// clipped by the ticket, in the poster red of the home page's frame (as the sign-in
// pages' TravelTicket notches are), whatever the map style. Their left edge sits on the
// stub's width (6.5rem on phones, 15rem from md up) less half a punch.
const PUNCH = 'pointer-events-none absolute h-5 w-5 rounded-full left-[5.875rem] nophone:left-[14.375rem]';
// In the atlas look, the boarding pass's punches (BoardingPassStub): the page's leather with a
// gold rim
const PUNCH_LOOK = { atlas: 'border border-atlas-gold atlas-leather', poster: 'border-2 border-poster-brown bg-poster-red' };

// The header's layout. On phones and tablets the action and the close stamp share the
// kicker's row, and the name has the whole width under them (23 Nov 2026, the user's wish:
// a long name ran under them). From lg they stand beside the name, in the middle of the
// header's height (18 Nov 2026, the user's wish). A phone held sideways hides the kicker, so
// there they stand beside the name too, keeping that header slim.
const HEADER_AREAS =
  "[grid-template-areas:'kicker_actions'_'title_title'_'subtitle_subtitle'] lg:[grid-template-areas:'kicker_actions'_'title_actions'_'subtitle_actions'] sideways:[grid-template-areas:'title_actions'_'subtitle_actions']";
// With the poster in the header (a phone held upright, which has no stub: 19 Dec 2026, the
// user's design), the same rows beside it, and the status line under the subtitle
const POSTER_HEADER_AREAS = "[grid-template-areas:'kicker_actions'_'title_title'_'subtitle_subtitle'_'status_status']";

/**
 * A country's card on the map, styled as a boarding pass like the sign-in pages'
 * TravelTicket: the `stub` (the country's poster, CountryTicketStub) on the left behind a
 * dashed perforation, an aged-parchment header with a `kicker` line and the country's
 * name in the travel face, and the content on cream paper. With no stub it's the same
 * ticket in one piece (the country list, CountryListPanel). Behaves like every map panel
 * (useMapPanel): a non-modal dialog named by its heading, focus to the heading on
 * opening, Escape closes, "Close <title>" stamp. The map page centres it on wide
 * screens; on phones it fills the screen below the Menu button, the stub still on the left.
 * In the atlas look (the map page's since 4 Dec 2026, the user's wish) it's the atlas boarding
 * pass (BoardingPass): the gold-edged navy card, the kicker in small gold capitals, the name in
 * gold capitals over a gold rule.
 */
// `action`: a button in the header's row, before the close stamp ("Open country": CountryPanel);
// `subtitle`: a line under the title ("2 of 51 states visited");
// `titleLang`: the title's language when it isn't the page's (a country's own name, 日本: the
// viewer's setting `ownCountryNames`, 13 Dec 2026), with `closeName`, the English one, for the
// close stamp's label ("Close Japan");
// `poster` (with no `stub`: a phone held upright, 19 Dec 2026, the user's design): the poster at
// the header's left, its kicker, name and subtitle beside it, then `status`, a line under them
// ("Visited | First went 4 Feb 2012": CountryTicketStatus)
function CountryTicket({ title, titleLang = null, closeName = null, kicker, subtitle = null, stub = null, poster = null, status = null, action = null, onClose, children }) {
  const { titleId, headingRef, panelProps } = useMapPanel(onClose);
  const atlas = useAtlasLook();
  const punch = `${PUNCH} ${atlas ? PUNCH_LOOK.atlas : PUNCH_LOOK.poster}`;
  const columns = stub ? 'grid-cols-[6.5rem_minmax(0,1fr)] nophone:grid-cols-[15rem_minmax(0,1fr)]' : 'grid-cols-1';
  // A country's ticket is wider than the list's (16 Nov 2026): its forms (notes, moments)
  // set fields side by side; 5% wider again where the screen has room (25 Dec 2026)
  const width = stub ? 'nophone:w-[min(58.8rem,calc(100vw_-_12rem))]' : 'nophone:w-[min(46rem,calc(100vw_-_12rem))]';
  // On a phone, while a form that needs the room is open (marked `data-ticket-form`: a
  // moment's), the stub steps aside and the content takes the ticket's whole width
  const formTakesStub = 'phone:group-has-[[data-ticket-form]]:hidden';
  // A country's header is on the lighter paper at every size, as the phone's (19 Dec 2026, the
  // user's wish), and so is the country list's, as every panel's (the same day: "All the menu
  // panels that open need this")
  const headerLook = atlas ? 'paper-aged' : 'paper-aged border-b-2 border-dashed border-poster-brown text-poster-ink';

  // The header's rows: the kicker and the buttons, the name, the subtitle (and with a poster, the
  // status line)
  const rows = (
    <>
      {kicker ? (
        <div
          className={`[grid-area:kicker] sideways:hidden ${
            atlas ? 'text-2xs uppercase tracking-xl text-atlas-gold' : 'font-travel text-sm uppercase tracking-xl text-poster-brown'
          }`}
        >
          {kicker}
        </div>
      ) : null}
      {/* The name a size smaller on phones and tablets (23 Nov 2026, the user's wish). The
          rows a little closer together (16 Dec 2026, the user's wish): the name 2px under the
          kicker, the subtitle 4px under the name */}
      <h2
        id={titleId}
        ref={headingRef}
        tabIndex={-1}
        lang={titleLang || undefined}
        className={`break-words pt-0.5 text-2xl uppercase leading-none [grid-area:title] focus:outline-none md:text-3xl lg:text-4xl sideways:pt-0 sideways:text-xl ${
          atlas
            ? 'font-bold tracking-wider text-atlas-title [text-shadow:0_2px_8px_var(--atlas-shadow)]'
            : '-rotate-1 font-travel text-poster-red text-stroke-poster'
        }`}
      >
        {title}
      </h2>
      {subtitle ? <div className='pt-1 text-sm font-medium [grid-area:subtitle]'>{subtitle}</div> : null}
      {poster && status ? (
        <div className='pt-0.5 [grid-area:status]' data-ticket-status-row=''>
          {status}
        </div>
      ) : null}
      {/* The action and the close stamp in one row, lined up on each other's middles */}
      <div className='grid grid-flow-col items-center gap-3 [grid-area:actions]' data-ticket-actions=''>
        {action}
        <CloseStamp label={`Close ${closeName || title}`} onClick={onClose} smallUntilLg />
      </div>
    </>
  );

  return (
    <section
      {...panelProps}
      data-atlas-card={atlas ? '' : undefined}
      className={`${atlas ? 'atlas-card atlas-fields' : 'ticket-edge rounded-lg bg-paper-cream'} group pointer-events-auto relative grid h-full w-full ${columns} grid-rows-[minmax(0,1fr)] overflow-hidden text-colour4 nophone:h-auto nophone:max-h-full ${width} ${
        stub ? 'phone:has-[[data-ticket-form]]:grid-cols-1' : ''
      }`}
    >
      {stub ? <div className={`contents ${formTakesStub}`}>{stub}</div> : null}
      <div className={`grid min-h-0 min-w-0 ${atlas ? 'grid-rows-[auto_auto_minmax(0,1fr)]' : 'grid-rows-[auto_minmax(0,1fr)]'}`}>
        {/* Slimmer on a phone held sideways (under 500px tall), where it took a third of the
            screen and left room for a row or two of the list (19 Nov 2026, the audit). With a
            poster (a phone held upright), the poster at the left and the rows beside it, from
            its top */}
        {poster ? (
          // On the lighter paper of the phone menu's statistics (19 Dec 2026, the user's wish), in
          // the atlas look too, its gold rule under it as ever
          <header
            className={`paper-aged grid grid-cols-[5.5rem_minmax(0,1fr)] items-start gap-x-3 py-4 pl-4 pr-4 ${atlas ? '' : 'border-b-2 border-dashed border-poster-brown text-poster-ink'}`}
            data-ticket-header-poster=''
          >
            <div className='grid'>{poster}</div>
            <div className={`grid min-w-0 grid-cols-[minmax(0,1fr)_auto] items-center gap-x-3 ${POSTER_HEADER_AREAS}`}>{rows}</div>
          </header>
        ) : (
          <header className={`grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-3 py-4 pl-5 pr-4 sideways:py-2 ${headerLook} ${HEADER_AREAS}`}>
            {rows}
          </header>
        )}
        {atlas ? <span aria-hidden='true' className='atlas-rule mx-5 h-px' /> : null}
        {/* The one part that scrolls: the header and stub stay put (data-ticket-scroll, which
            CountryPanel's "Go to the landmarks" scrolls alone) */}
        <div className='grid content-start gap-4 overflow-y-auto px-5 py-4' data-ticket-scroll=''>
          {children}
        </div>
      </div>
      {stub ? (
        <>
          <span aria-hidden='true' className={`${punch} -top-2.5 ${formTakesStub}`} />
          <span aria-hidden='true' className={`${punch} -bottom-2.5 ${formTakesStub}`} />
        </>
      ) : null}
    </section>
  );
}

export default CountryTicket;
