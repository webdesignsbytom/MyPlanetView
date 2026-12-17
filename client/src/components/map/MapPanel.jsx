import React from 'react';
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
function MapPanel({ title, onClose, children, footer = null, actions = null, actionsGrow = false, compactHeader = false, wide = false, large = false, roomy = false, fill = false, tall = false, scroll = true }) {
  const { titleId, headingRef, panelProps } = useMapPanel(onClose);
  const atlas = useAtlasLook();
  // `wide`: the map's Photos panel and Life's One Shots, 76% of a large screen (16 Nov 2026,
  // the user's wish: five or six photos across, not three; 80% until 25 Nov 2026, the user's
  // wish: 5% narrower). `large`: a landmark model's card on a country's map,
  // 60rem, two columns side by side (24 Nov 2026, the user's wish). `roomy`: Settings, 37.5rem,
  // so fields side by side (a traveller's two countries) have room for long names (17 Nov 2026);
  // the travel statistics too, for three tiles across (15 Dec 2026).
  // The rest are 28.5rem (both 10% wider on 22 Nov 2026, the user's wish: they were 34 and 26).
  // `fill`: its one child is stretched to the panel's height (an empty state filling a phone's
  // panel, PanelEmptyState); elsewhere the content keeps to the top.
  // `tall`: the whole height the map page gives it on wide screens too, whatever it shows, so it
  // never shrinks or grows as its content changes or loads (the photo album and Life's One Shots,
  // TALL_PANELS; 17 Dec 2026, the user's wish). Elsewhere a wide screen's panel is as tall as
  // its content, up to that height; on phones every panel fills the screen.
  // `scroll` false: the body doesn't scroll, its one child takes its whole height, from the
  // header's rule to the panel's foot with no room above or below, and scrolls its own parts with
  // their own room (Life's One Shots' chapter index beside its chapter, the line between them the
  // whole height, 17 Dec 2026, the user's wishes). `actions`: buttons on the title's row, before
  // the close stamp (PaperStripHeader); with `actionsGrow`
  // they take that row's room (the photo album's dropdown and search; 17 Dec 2026); with
  // `compactHeader` a phone's title is a size smaller, to fit its round buttons beside it.
  const height = tall ? 'nophone:h-full' : 'nophone:h-auto nophone:max-h-full';
  const width = wide
    ? 'nophone:w-full lg:w-[76vw] lg:max-w-full'
    : large
      ? 'nophone:w-[60rem] nophone:max-w-full'
      : roomy
        ? 'nophone:w-[37.5rem] nophone:max-w-full'
        : 'nophone:w-[28.5rem] nophone:max-w-full';

  return (
    <section
      {...panelProps}
      data-atlas-card={atlas ? '' : undefined}
      className={`${atlas ? 'atlas-card atlas-fields' : 'ticket-edge paper-fields bg-paper-cream'} pointer-events-auto grid h-full w-full grid-rows-a1a overflow-hidden text-colour4 ${height} ${width}`}
    >
      <PaperStripHeader titleId={titleId} title={title} headingRef={headingRef} onClose={onClose} closeLabel={`Close ${title}`} actions={actions} actionsGrow={actionsGrow} compact={compactHeader} />
      <div className={scroll ? `grid gap-4 overflow-y-auto px-5 py-4 ${fill ? 'content-stretch' : 'content-start'}` : 'grid min-h-0 grid-rows-[minmax(0,1fr)] overflow-hidden px-5'} data-panel-body=''>
        {children}
      </div>
      {footer ? <footer className='border-t-2 border-dashed border-poster-brown/50 px-5 py-3'>{footer}</footer> : <span />}
    </section>
  );
}

export default MapPanel;
