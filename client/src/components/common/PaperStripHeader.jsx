import React from 'react';
// Components
import CloseStamp from './CloseStamp';
import { useAtlasLook } from '@/components/site/siteLook';
// Utils
import { CAP_CENTRED } from '@/utils/layout/capCentred';

// The header of a map panel or dialog: an aged-parchment strip with the title in the
// travel face over a dashed perforation, and the round close stamp. `headingRef` lets
// the panel move focus to the heading when it opens. `headingLevel` (default 2) for a
// card nested under another heading, such as a trip's stop form under "Stops".
// In the atlas look (every page but the map until 4 Dec 2026, then the map's panels too) it's
// the atlas card's header: the title in gold capitals on the lighter paper (`paper-aged`, as a
// country's ticket's header; 19 Dec 2026), the gold rule under it.
// `actions`: buttons between the title and the close stamp (Life's One Shots' list and Share,
// 17 Dec 2026, the user's redesign), on the title's row. `actionsGrow`: they take the row's room
// and the title only its own (the photo album's dropdown, search and buttons; the same day).
// `plainTitle` (the share dialog, 17 Dec 2026, the user's design): in the atlas look, the title
// bigger, in cream, as written rather than in capitals.
// A title with no line under it is centred on its row by its letters, not its line box, which
// left the capitals high beside the close stamp (CAP_CENTRED; 21 Dec 2026, the user's rule:
// "single lines of text in headers get centered vertically").
// `compact`: on a phone the title a size smaller and the buttons closer, so a row of round
// buttons fits beside it (the photo album's; 17 Dec 2026).
// `slimSideways`: on a phone on its side, half the height (less padding, a smaller title and
// close stamp), for the slideshow (29 Dec 2026, the user's wish: "make the top and bottom rows
// wiht the buttons half the height so we have more room for the images").
// `icon` and `subtitle` (a country map's list, 18 Dec 2026, the user's design): a picture
// before the title, and a line in italics under it (`subtitleId` its id, for the panel's
// description); in the atlas look the title is then bold cream, as written.
function PaperStripHeader({
  titleId,
  title,
  headingRef,
  onClose,
  closeLabel,
  headingLevel = 2,
  actions = null,
  actionsGrow = false,
  plainTitle = false,
  compact = false,
  slimSideways = false,
  icon = null,
  subtitle = null,
  subtitleId,
}) {
  const atlas = useAtlasLook();
  const Heading = `h${headingLevel}`;
  // The title with its picture and its line under it, when it has them
  const withLead = (heading) =>
    icon || subtitle ? (
      <div className={`grid min-w-0 items-center gap-3 ${icon ? 'grid-cols-[auto_minmax(0,1fr)]' : ''}`} data-panel-title-lead=''>
        {icon}
        <div className='grid min-w-0'>
          {heading}
          {subtitle ? (
            <p id={subtitleId} className={`italic leading-snug ${atlas ? 'text-base text-atlas-cream/85' : 'text-sm text-poster-ink'}`}>
              {subtitle}
            </p>
          ) : null}
        </div>
      </div>
    ) : (
      heading
    );
  const lead = Boolean(icon || subtitle);
  const close = <CloseStamp label={closeLabel} onClick={onClose} smallSideways={slimSideways} />;
  const centred = subtitle ? '' : CAP_CENTRED;
  const columns = actions ? (actionsGrow ? 'grid-cols-[auto_minmax(0,1fr)_auto]' : 'grid-cols-[minmax(0,1fr)_auto_auto]') : 'grid-cols-rev';
  const tools = actions ? (
    <div className={`grid grid-flow-col items-center gap-2 ${actionsGrow ? 'min-w-0' : ''} ${compact ? 'phone:gap-1.5' : ''}`} data-panel-actions=''>
      {actions}
    </div>
  ) : null;
  // In the atlas look the title's row is on the lighter paper, the gold rule under it, as a
  // country's ticket is headed (19 Dec 2026, the user's wish: "All the menu panels that open need
  // this"), so every map panel and dialog
  if (atlas) {
    return (
      <header className='grid' data-panel-header=''>
        <div className={`paper-aged grid ${columns} items-center gap-x-3 py-4 pl-5 pr-4 ${slimSideways ? 'sideways:py-0' : 'sideways:py-2'}`} data-panel-header-strip=''>
          {withLead(
            <Heading
              id={titleId}
              ref={headingRef}
              tabIndex={headingRef ? -1 : undefined}
              className={`min-w-0 break-words leading-tight focus:outline-none ${
                lead
                  ? 'text-2xl font-bold text-atlas-cream sm:text-3xl sideways:text-2xl'
                  : plainTitle
                    ? 'text-2xl text-atlas-cream sm:text-3xl sideways:text-2xl'
                    : `text-2xl uppercase tracking-wide text-atlas-title ${slimSideways ? 'sideways:text-base' : 'sideways:text-xl'}`
              } ${compact ? 'phone:text-xl' : ''} ${centred}`}
              data-plain-title={plainTitle || lead ? '' : undefined}
            >
              {title}
            </Heading>,
          )}
          {tools}
          {close}
        </div>
        <span aria-hidden='true' className='atlas-rule mx-5 h-px' />
      </header>
    );
  }
  return (
    <header className={`paper-aged grid ${columns} items-center gap-3 border-b-2 border-dashed border-poster-brown py-3 pl-5 pr-4 text-poster-ink ${slimSideways ? 'sideways:py-0' : 'sideways:py-1.5'}`}>
      {withLead(
        <Heading
          id={titleId}
          ref={headingRef}
          tabIndex={headingRef ? -1 : undefined}
          className={`min-w-0 break-words font-travel text-2xl uppercase leading-tight tracking-wide text-poster-red-deep focus:outline-none ${slimSideways ? 'sideways:text-base' : 'sideways:text-xl'} ${compact ? 'phone:text-xl' : ''} ${centred}`}
        >
          {title}
        </Heading>,
      )}
      {tools}
      {close}
    </header>
  );
}

export default PaperStripHeader;
