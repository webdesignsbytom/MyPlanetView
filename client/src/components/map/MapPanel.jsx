import React, { useId } from 'react';
// Hooks
import useMapPanel from '@/hooks/useMapPanel';
// Components
import PaperStripHeader from '@/components/common/PaperStripHeader';
import { useAtlasLook } from '@/components/site/siteLook';

/**
 * The shell every map overlay uses (stats, settings, the trips...), as travel paperwork:
 * cream paper in the ticket edge, an aged-parchment title strip over a dashed
 * perforation and a round close stamp. The same in every map style. A floating card on
 * wide screens (the map page centres it, as it does the country tickets; the map switcher
 * drops from the title instead), on phones the whole screen below the Menu button; it doesn't block the
 * map. Focus, Escape and giving focus back on closing come from useMapPanel (shared with
 * the country's ticket, CountryTicket). On wide screens it's at most as tall as the map
 * page's panel wrapper, which has a definite height. In the atlas look (the map page's, since
 * 4 Dec 2026, the user's wish: its containers as the rest of the site's) it's the atlas card: the
 * gold-edged navy panel with round corners and the atlas's form fields.
 */
// With a picture beside it (`aside`): on a phone held upright the title, the picture, the body
// and the foot one under another, the body taking the room left; on wide screens and a phone on
// its side the picture the whole height on the left, a gold line down beside it, and the rest
// in a column of a plain panel's width (28.5rem, narrower only when the screen is)
const ASIDE_GRID =
  'grid-rows-[auto_auto_minmax(0,1fr)_auto] nophone:grid-cols-[minmax(0,1fr)_minmax(0,28.5rem)] nophone:grid-rows-[auto_minmax(0,1fr)_auto] ' +
  'sideways:grid-cols-[minmax(0,1fr)_minmax(0,28.5rem)] sideways:grid-rows-[auto_minmax(0,1fr)_auto]';
const BESIDE = 'nophone:col-start-2 sideways:col-start-2';
const ASIDE =
  'grid h-40 min-h-0 border-y border-atlas-gold/40 nophone:col-start-1 nophone:row-span-3 nophone:row-start-1 nophone:h-auto nophone:border-y-0 nophone:border-r ' +
  'sideways:col-start-1 sideways:row-span-3 sideways:row-start-1 sideways:h-auto sideways:border-y-0 sideways:border-r';

function MapPanel({
  title,
  onClose,
  children,
  footer = null,
  actions = null,
  actionsGrow = false,
  compactHeader = false,
  wide = false,
  large = false,
  roomy = false,
  fill = false,
  tall = false,
  broad = false,
  fixedHeight = false,
  fit = false,
  phoneFull = false,
  plainTitle = false,
  scroll = true,
  icon = null,
  subtitle = null,
  closeLabel = null,
  aside = null,
}) {
  const { titleId, headingRef, panelProps } = useMapPanel(onClose);
  const subtitleId = useId();
  const atlas = useAtlasLook();
  // `wide`: the map's Photos panel, Life's One Shots and Settings, 76% of a large screen (16 Nov 2026,
  // the user's wish: five or six photos across, not three; 80% until 25 Nov 2026, the user's
  // wish: 5% narrower). `large`: a landmark model's card on a country's map,
  // 60rem, two columns side by side (24 Nov 2026, the user's wish). `roomy`: 37.5rem, the travel
  // statistics, for three tiles across (15 Dec 2026; Settings' too until its redesign, 18 Dec 2026).
  // The rest are 28.5rem (both 10% wider on 22 Nov 2026, the user's wish: they were 34 and 26).
  // `fill`: its one child is stretched to the panel's height (an empty state filling a phone's
  // panel, PanelEmptyState); elsewhere the content keeps to the top.
  // `tall`: the whole height the map page gives it on wide screens too, whatever it shows, so it
  // never shrinks or grows as its content changes or loads (the photo album and Life's One Shots,
  // TALL_PANELS; 17 Dec 2026, the user's wish). Elsewhere a wide screen's panel is as tall as
  // its content, up to that height; on phones every panel fills the screen.
  // `broad`: Settings, 68rem (18 Dec 2026, the user's wish: 76% of a big screen was "way too
  // wide"), about as wide as the user drew it on a 1536-pixel screen, and no wider on a bigger one.
  // `fixedHeight`: on wide screens one height whatever it shows, 39rem or the room there is
  // (Settings, 18 Dec 2026, the user's design: every part the same size; 37rem until the user's
  // "a little taller so this doesnt need a scrollbar"; utils/map/panelLoading.js SETTINGS_SIZE,
  // its loading card's), and `plainTitle` its
  // title as written, in cream (PaperStripHeader's), as the user drew it.
  // `scroll` false: the body doesn't scroll, its one child takes its whole height, from the
  // header's rule to the panel's foot with no room above or below, and scrolls its own parts with
  // their own room (Life's One Shots' chapter index beside its chapter, the line between them the
  // whole height, 17 Dec 2026, the user's wishes). `actions`: buttons on the title's row, before
  // the close stamp (PaperStripHeader); with `actionsGrow`
  // they take that row's room (the photo album's dropdown and search; 17 Dec 2026); with
  // `compactHeader` a phone's title is a size smaller, to fit its round buttons beside it.
  // `icon` and `subtitle`: a picture before the title and a line in italics under it, the
  // subtitle describing the panel (a country map's list: the country's outline, its name, and
  // "Regions, landmarks & pins"; 18 Dec 2026, the user's design). `closeLabel` names the close
  // stamp, else "Close <title>".
  // `aside`: a picture beside the title and body, the panel's whole height on its left, on wide
  // screens and a phone on its side, and on a phone held upright a strip under the title, the body
  // scrolling under it (the Strings panel's picture of a few countries joined by strings, 19 Dec 2026, the user's design:
  // "a image of a map with a few strings across it inside the panel on the left hand side").
  // The panel is then 56rem wide, its own column 28.5rem as a plain panel's.
  // `fit`: on a phone too only as tall as its content, up to the screen's room, in the middle of
  // the screen, where every other panel fills it (the map switcher, "Your maps", and Feedback: 19
  // Dec 2026, the user's wishes: "can just be the height it needs to be and centered").
  const fitted = fit ? ' phone:h-auto phone:max-h-full phone:self-center' : '';
  // `phoneFull`: on a phone the whole screen, square-cornered, the map page giving it no room round
  // it (the photo album: 29 Dec 2026, the user's wish, "make these 2 container fill the screen to
  // give it that little more space")
  const corners = phoneFull ? ' phone:rounded-none' : '';
  const height = (tall ? 'nophone:h-full' : fixedHeight ? 'nophone:h-[39rem] nophone:max-h-full' : 'nophone:h-auto nophone:max-h-full') + fitted;
  const width = wide
    ? 'nophone:w-full lg:w-[76vw] lg:max-w-full'
    : aside
      ? 'nophone:w-[56rem] nophone:max-w-full'
      : broad
      ? 'nophone:w-[68rem] nophone:max-w-full'
      : large
      ? 'nophone:w-[60rem] nophone:max-w-full'
      : roomy
        ? 'nophone:w-[37.5rem] nophone:max-w-full'
        : 'nophone:w-[28.5rem] nophone:max-w-full';

  const header = (
    <PaperStripHeader
      titleId={titleId}
      title={title}
      headingRef={headingRef}
      onClose={onClose}
      closeLabel={closeLabel ?? `Close ${title}`}
      actions={actions}
      actionsGrow={actionsGrow}
      compact={compactHeader}
      plainTitle={plainTitle}
      icon={icon}
      subtitle={subtitle}
      subtitleId={subtitleId}
    />
  );
  const body = (
    <div className={scroll ? `grid gap-4 overflow-y-auto px-5 py-4 ${fill ? 'content-stretch' : 'content-start'}` : 'grid min-h-0 grid-rows-[minmax(0,1fr)] overflow-hidden px-5'} data-panel-body=''>
      {children}
    </div>
  );
  const foot = footer ? <footer className='border-t-2 border-dashed border-poster-brown/50 px-5 py-3'>{footer}</footer> : <span />;

  return (
    <section
      {...panelProps}
      aria-describedby={subtitle ? subtitleId : undefined}
      data-atlas-card={atlas ? '' : undefined}
      className={`${atlas ? 'atlas-card atlas-fields' : 'ticket-edge bg-paper-cream'} pointer-events-auto grid h-full w-full overflow-hidden text-colour4 ${aside ? ASIDE_GRID : 'grid-rows-a1a'} ${height} ${width}${corners}`}
    >
      {aside ? (
        <>
          <div className={`grid ${BESIDE} nophone:row-start-1 sideways:row-start-1`}>{header}</div>
          <div className={ASIDE} data-panel-aside=''>
            {aside}
          </div>
          {/* The body keeps to its row's height, so it scrolls */}
          <div className={`grid min-h-0 grid-rows-[minmax(0,1fr)] ${BESIDE} nophone:row-start-2 sideways:row-start-2`}>{body}</div>
          <div className={`grid ${BESIDE} nophone:row-start-3 sideways:row-start-3`}>{foot}</div>
        </>
      ) : (
        <>
          {header}
          {body}
          {foot}
        </>
      )}
    </section>
  );
}

export default MapPanel;
