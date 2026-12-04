import React from 'react';
// Components
import CloseStamp from './CloseStamp';
import { useAtlasLook } from '@/components/site/siteLook';

// The header of a map panel or dialog: an aged-parchment strip with the title in the
// travel face over a dashed perforation, and the round close stamp. `headingRef` lets
// the panel move focus to the heading when it opens. `headingLevel` (default 2) for a
// card nested under another heading, such as a trip's stop form under "Stops".
// In the atlas look (every page but the map until 4 Dec 2026, then the map's panels too) it's
// the atlas card's header, as PaperCard's: the title in gold capitals over a gold rule.
function PaperStripHeader({ titleId, title, headingRef, onClose, closeLabel, headingLevel = 2 }) {
  const atlas = useAtlasLook();
  const Heading = `h${headingLevel}`;
  if (atlas) {
    return (
      <header className='grid grid-cols-rev items-center gap-x-3 gap-y-3 pl-5 pr-4 pt-4 sideways:gap-y-1.5 sideways:pt-1.5'>
        <Heading
          id={titleId}
          ref={headingRef}
          tabIndex={headingRef ? -1 : undefined}
          className='min-w-0 break-words text-2xl uppercase leading-tight tracking-wide text-atlas-title focus:outline-none sideways:text-xl'
        >
          {title}
        </Heading>
        <CloseStamp label={closeLabel} onClick={onClose} />
        <span aria-hidden='true' className='atlas-rule col-span-2 h-px' />
      </header>
    );
  }
  return (
    <header className='paper-aged grid grid-cols-rev items-center gap-3 border-b-2 border-dashed border-poster-brown py-3 pl-5 pr-4 text-poster-ink sideways:py-1.5'>
      <Heading
        id={titleId}
        ref={headingRef}
        tabIndex={headingRef ? -1 : undefined}
        className='min-w-0 break-words font-travel text-2xl uppercase leading-tight tracking-wide text-poster-red-deep focus:outline-none sideways:text-xl'
      >
        {title}
      </Heading>
      <CloseStamp label={closeLabel} onClick={onClose} />
    </header>
  );
}

export default PaperStripHeader;
