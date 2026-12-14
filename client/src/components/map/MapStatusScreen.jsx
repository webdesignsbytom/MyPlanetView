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

// The full-screen map page while it loads, or when it can't open, on the site's navy, the same in
// every map style and never changing colour (8 Dec 2026, the user's wish: it was the map style's
// sea, animated). Loading, it's the loading bar (LoadingBar) with "Loading" in plain words under it, over passport stamps pressed one after
// another all over it (StampLoading; 17 Nov 2026, the user's wish: no card); when it can't open, a paper card (the map panels'
// travel paperwork, in the atlas look). `children` adds a way out (a btn-poster link).
// `overlay`: a layer of its own over the page instead of the page's <main>: the map's one loading
// screen (MapLoading; 14 Dec 2026, the user's wish), up from the first frame until the map and
// its panels' data are in, each thing it waits on a step under it (MapLoadingStep).
// `inMap`: that layer in the map's place on the page instead of over all of it: a country's own
// map opening (its code, then its states and pins), so the toolbar stays usable (14 Dec 2026, the
// user's wish: the same screen as the map's, it had the sea and no bar).
// `styleId`: the viewer's map style, from the settings this browser kept (Black and white greys
// the page from the start; 19 Nov 2026, the user's wish). The overlay takes the map page's. The card and the words are the
// site's atlas look, as the map page's containers (4 Dec 2026, the user's wish); the stamps keep
// theirs (StampLoading).
// `heading`: loading, the page's own screen has a hidden h1 saying what's opening, so the page
// always has one (23 Nov 2026, the user's wish); the map's name takes its place once it opens.
// The overlay has none: the step under it has the page's h1 (MapLoadingStep), then the map.
// `progress`: the map's jobs as they come in, which fill its loading bar (LoadingBar;
// utils/map/loadingProgress.js); until they start, and without it, the bar creeps on by the clock.
// `card`: when it can't open, a card of its own in place of the paper card (MapCantOpen's look
// for each reason; 9 Dec 2026, the user's wish), on the same navy screen.
function MapStatusScreen({
  loading = false,
  overlay = false,
  inMap = false,
  styleId,
  title,
  message,
  heading = 'Opening the map',
  progress = null,
  card = null,
  children,
}) {
  useAtlasDocument();
  useMapTheme(styleId);
  const Shell = overlay ? 'div' : 'main';
  // data-map-loading: the e2e tests wait for the overlay to go before using the map
  const shellProps = !overlay
    ? { id: 'main-content', tabIndex: -1, role: 'main' }
    : inMap
      ? { 'data-country-map-loading': '' }
      : { 'data-map-loading': '' };
  const place = !overlay ? 'relative min-h-dvh' : inMap ? 'absolute inset-0' : 'fixed inset-0 z-[60]';
  return (
    <Shell
      {...shellProps}
      data-map-style={styleId === undefined ? undefined : mapStyleById(styleId).id}
      className={`grid place-items-center overflow-hidden bg-atlas-night px-4 ${place}`}
    >
      {loading ? (
        // The loading bar with its plane, bullet train and bus (8 Dec 2026, the user's wish) and
        // the word under it ("Loading", no dots), in the middle of the screen (17 Nov 2026), over
        // the stamps landing all over it (18 Nov 2026), with a glow of navy round them so a stamp
        // underneath never hides them
        <>
          {overlay ? null : <h1 className='sr-only'>{heading}</h1>}
          <StampLoading />
          <div className='relative z-10 grid justify-items-center gap-3'>
            <LoadingBar progress={progress} />
            <div role='status'>
              <span className='font-travel text-3xl uppercase tracking-wide text-atlas-cream [text-shadow:0_0_6px_var(--color-atlas-night),0_0_14px_var(--color-atlas-night),0_0_24px_var(--color-atlas-night)] sm:text-4xl'>
                {title || 'Loading'}
              </span>
            </div>
          </div>
        </>
      ) : card ? (
        card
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
