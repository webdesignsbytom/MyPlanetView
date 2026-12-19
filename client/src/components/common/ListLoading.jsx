import React from 'react';
// Components
import IconStamp from './IconStamp';

/**
 * A list's own loading stamp, in place of or under what it has so far: the panels' loading stamp
 * (the dashed ring turning round an icon stamp, as PanelEmptyState's), small, with its words under
 * it in the page's lettering. A status. `icon` is the list's (the camera for photos), `words` what's
 * loading ("Loading photos…"); anything else (a class, data-*) goes on its box. The photo album's
 * next page (AlbumLoadingMore, 17 Dec 2026), and the photos and moments of a country's ticket, a
 * trip's page and the unplaced photos (19 Dec 2026, the user's wish: they had "a boring loading
 * spinner").
 */
function ListLoading({ icon, words, className = '', ...rest }) {
  return (
    <div role='status' className={`grid justify-items-center gap-2 py-3 ${className}`} {...rest}>
      <span className='grid w-16'>
        <IconStamp icon={icon} busy />
      </span>
      <p className='-rotate-1 font-travel text-lg uppercase leading-tight tracking-wide text-poster-red-deep'>{words}</p>
    </div>
  );
}

export default ListLoading;
