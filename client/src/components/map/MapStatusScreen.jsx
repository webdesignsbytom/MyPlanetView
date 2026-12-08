import React from 'react';
import { Link } from 'react-router-dom';
// Constants
import { HOME_PAGE_URL } from '@/utils/constants/routes';
// Hooks
import useMapTheme from '@/hooks/useMapTheme';
import { useAtlasDocument } from '@/components/site/siteLook';
// Utils
import { mapStyleById } from '@/utils/map/mapStyles';
// Components
import StampLoading from './StampLoading';
import LoadingBar from './LoadingBar';

// The full-screen map page while it loads, or when it can't open, on the sea. Loading, it's
// "Loading" in plain words and the loading bar (LoadingBar) over passport stamps pressed one after
// another all over it (StampLoading; 17 Nov 2026, the user's wish: no card); when it can't open, a paper card (the map panels'
// travel paperwork, in the atlas look). `children` adds a way out (a btn-poster link).
// `overlay`: over the map page while its panels' data loads (MapExperience), a layer of its
// own instead of the page's <main>.
// `styleId`: the viewer's map style, from the settings this browser kept, so the page's own
// screen is in the style from the start, not the animated sea's until the map arrives (19 Nov
// 2026, the user's wish). The overlay takes the map page's. The card and the words are the
// site's atlas look, as the map page's containers (4 Dec 2026, the user's wish); the stamps keep
// theirs (StampLoading).
// `heading`: loading, the page's own screen has a hidden h1 saying what's opening, so the page
// always has one (23 Nov 2026, the user's wish); the map's name takes its place once it opens.
// The overlay has none: the map page under it already has its h1.
// `progress`: the overlay's jobs as they come in, which fill its loading bar (LoadingBar;
// MapExperience's store); the page's own screen has none, and its bar creeps on by the clock.
function MapStatusScreen({ loading = false, overlay = false, styleId, title, message, heading = 'Opening the map', progress = null, children }) {
  useAtlasDocument();
  useMapTheme(styleId);
  const Shell = overlay ? 'div' : 'main';
  // data-map-loading: the e2e tests wait for the overlay to go before using the map
  const shellProps = overlay ? { 'data-map-loading': '' } : { id: 'main-content', tabIndex: -1, role: 'main' };
  return (
    <Shell
      {...shellProps}
      data-map-style={styleId === undefined ? undefined : mapStyleById(styleId).id}
      className={`grid place-items-center overflow-hidden bg-map-sea px-4 animate-ocean motion-reduce:animate-none ${
        overlay ? 'fixed inset-0 z-[60]' : 'relative min-h-dvh'
      }`}
    >
      {loading ? (
        // The word in the middle of the screen (17 Nov 2026, the user's wish; "Loading", no
        // dots, 8 Dec 2026), over the stamps landing all over it (18 Nov 2026), with a glow of
        // sea round it so a stamp underneath never hides it; under it the loading bar with its
        // plane, train and bus (8 Dec 2026, the user's wish)
        <>
          {overlay ? null : <h1 className='sr-only'>{heading}</h1>}
          <StampLoading />
          <div className='relative z-10 grid justify-items-center gap-2'>
            <div role='status'>
              <span className='font-travel text-3xl uppercase tracking-wide text-map-sea-ink [text-shadow:0_0_6px_var(--color-map-sea),0_0_14px_var(--color-map-sea),0_0_24px_var(--color-map-sea)] sm:text-4xl'>
                {title || 'Loading'}
              </span>
            </div>
            <LoadingBar progress={progress} />
          </div>
        </>
      ) : (
        <div className='ticket-edge grid w-full max-w-md overflow-hidden bg-paper-cream text-center text-colour4'>
          <div className='paper-aged border-b-2 border-dashed border-poster-brown px-6 pb-4 pt-5'>
            <h1 className='font-travel text-3xl uppercase leading-tight tracking-wide text-poster-red-deep'>{title}</h1>
          </div>
          <div className='grid justify-items-center gap-4 px-6 py-6'>
            {message ? <p>{message}</p> : null}
            {children || (
              <Link to={HOME_PAGE_URL} className='btn-poster'>
                Back to the home page
              </Link>
            )}
          </div>
        </div>
      )}
    </Shell>
  );
}

export default MapStatusScreen;
