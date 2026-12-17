import React from 'react';
// Icons
import { FaCameraRetro } from 'react-icons/fa';
import { IoMap } from 'react-icons/io5';
// Components
import MapLoadingLoop from './MapLoadingLoop';
import LoopingBarSample from './LoopingBarSample';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import MapPanelFallback from '@/components/map/MapPanelFallback';
import PassportLoading from '@/components/passport/PassportLoading';
import SavingSpinner from '@/components/map/design/SavingSpinner';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import { PICTURE_LOADING_CLASS } from '@/components/common/AppImage';
import PictureLoading from '@/components/common/PictureLoading';
// Pictures
import worldMap from '@/assets/faq/world-map-480.webp';

const SPINNER_SIZES = [
  { key: 'xs', props: { xs: true }, name: 'Extra small' },
  { key: 'sm', props: {}, name: 'Usual' },
  { key: 'md', props: { md: true }, name: 'Medium' },
  { key: 'lg', props: { lg: true }, name: 'Large' },
];

// The bars that fill and start again (LoopingBarSample)
const BARS = new Set(['upload', 'zip', 'video']);

// The map panels shown still downloading: one with its own icon, one with none (the camera)
const FALLBACK_PANELS = [
  { panel: 'stats', name: 'The statistics, with its own icon' },
  { panel: null, name: 'A panel with no icon of its own: the camera' },
];

// A sample with a caption over it, each in a container of its own (16 Dec 2026, the user's wish:
// never two loading screens in one container)
const captioned = (key, name, children) => (
  <div key={key} className='grid content-start gap-2' data-lab-sample={key}>
    <p className='text-sm text-atlas-muted'>{name}</p>
    {children}
  </div>
);

// What stands on a map panel's ground (the atlas card): everything but the map's own screen and
// the ones drawn as their own containers (LoaderSample)
function lookFor(type) {
  if (BARS.has(type)) return <LoopingBarSample type={type} />;
  if (type === 'spinner') {
    return (
      <ul className='grid grid-cols-2 items-end gap-5 sm:grid-cols-4'>
        {SPINNER_SIZES.map((size) => (
          <li key={size.key} className='grid justify-items-center gap-2 text-sm' data-lab-spinner={size.key}>
            <LoadingSpinner {...size.props} />
            <span>{size.name}</span>
          </li>
        ))}
      </ul>
    );
  }
  if (type === 'saving') {
    return (
      <p className='grid grid-cols-[auto_auto] items-center justify-start gap-2 text-sm font-medium'>
        Names colour
        <SavingSpinner saving />
      </p>
    );
  }
  if (type === 'picture') {
    return (
      // A country poster's look while it loads: blurred and pulsing, the loading stamp with a map
      // over it (AppImage stops both once its picture has loaded, so they're drawn here as it does)
      <div className='relative overflow-hidden rounded-md'>
        <img src={worldMap} alt='' width={480} height={240} className={`block h-auto w-full ${PICTURE_LOADING_CLASS}`} data-lab-picture='' />
        <PictureLoading icon={<IoMap />} />
      </div>
    );
  }
  return null;
}

/**
 * One of the site's loading looks (utils/designLab/loaderOptions.js `LOADER_TYPES`), the site's
 * own component on the ground it's used on, running for ever (dev server only, /dev/design-lab;
 * 16 Dec 2026, the user's wish): the spinners turn by themselves, the bars fill and start again,
 * the map's screen plays a whole load and starts again.
 */
function LoaderSample({ type }) {
  if (type === 'map') return <MapLoadingLoop />;
  if (type === 'album') {
    // The album in its panel's card; the passport in its own card, as on the passport page
    return (
      <div className='grid gap-6'>
        {captioned(
          'album',
          'In a map panel: the photo album',
          <div className='atlas-card grid w-full max-w-[36rem] p-5'>
            <PanelEmptyState busy icon={<FaCameraRetro />} title='Opening the album…' />
          </div>,
        )}
        {captioned('passport', 'On the passport page', <PassportLoading />)}
      </div>
    );
  }
  if (type === 'panelFallback') {
    return <div className='grid gap-6'>{FALLBACK_PANELS.map(({ panel, name }) => captioned(panel ?? 'none', name, <MapPanelFallback panel={panel} />))}</div>;
  }
  return (
    <div className='atlas-card grid w-full max-w-[36rem] p-5'>{lookFor(type)}</div>
  );
}

export default LoaderSample;
