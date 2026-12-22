import React from 'react';
// Components
import PanelEmptyState from '@/components/map/PanelEmptyState';
import { useAtlasLook } from '@/components/site/siteLook';

/**
 * A page's own loading card while what it shows is on its way (21 Dec 2026, the user's wish: no
 * plain spinner outside a button): the photo album's loading page (PanelEmptyState `busy`, a dashed
 * ring turning round a stamp with `icon`, over faint passport stamps) in the site's gold-edged card,
 * as the trip page's (components/trips/TripLoading.jsx). A status: `title` says what's loading.
 * `shape` is PanelEmptyState's (`page` to start with); anything else (data-*) goes on the card.
 */
function PageLoading({ icon, title, shape = 'page', className = '', ...rest }) {
  const atlas = useAtlasLook();
  return (
    <div className={`${atlas ? 'atlas-card' : 'ticket-edge bg-paper-cream'} grid w-full p-5 ${className}`} {...rest}>
      <PanelEmptyState busy shape={shape} icon={icon} title={title} />
    </div>
  );
}

export default PageLoading;
