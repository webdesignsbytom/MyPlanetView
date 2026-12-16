import React from 'react';
// Components
import MapPanel from './MapPanel';
import PanelEmptyState from './PanelEmptyState';
import { useAtlasLook } from '@/components/site/siteLook';
// Utils
import { panelLoading } from '@/utils/map/panelLoading';

/**
 * Stands in for a map panel whose code is still on its way (a slow connection), or couldn't be
 * fetched (`failed`). Loading, it's the photo album's loading page (16 Dec 2026, the user's wish:
 * it was a square cream card with a spinner): a rounded panel card (the atlas card, as MapPanel)
 * with passport stamps faint behind a dashed ring turning round the panel's icon (`panel`, the
 * map page's panel id; utils/map/panelLoading.js, the camera for a panel with none), as wide as
 * a panel on wide screens and filling a phone's. Loading takes no focus, so the real panel
 * still knows what opened it.
 */
function MapPanelFallback({ failed = false, panel = null, onClose }) {
  const atlas = useAtlasLook();
  if (failed) {
    return (
      <MapPanel title='Not opened' onClose={onClose}>
        <p role='alert' className='text-sm'>
          This couldn’t be opened. Check your connection, then reload the page.
        </p>
      </MapPanel>
    );
  }
  const { Icon, title } = panelLoading(panel);
  return (
    <div
      data-panel-loading={panel ?? ''}
      className={`${atlas ? 'atlas-card' : 'ticket-edge bg-paper-cream'} pointer-events-auto grid h-full w-full overflow-hidden p-5 nophone:h-auto nophone:w-[28.5rem] nophone:max-w-full`}
    >
      <PanelEmptyState busy icon={<Icon />} title={title} />
    </div>
  );
}

export default MapPanelFallback;
