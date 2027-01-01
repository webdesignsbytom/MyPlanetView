import React, { Suspense, lazy, useState } from 'react';
// Icons
import { FaChevronDown, FaEllipsisH, FaFilm, FaFolderOpen, FaPlay, FaPlus } from 'react-icons/fa';
// Components
import MapIconButton from '@/components/map/MapIconButton';
import AlbumMenu from './AlbumMenu';
// Utils
import { myOr } from '@/utils/map/mapOwnerWords';

// The dialogs come when they're first wanted
const ShowMakerDialog = lazy(() => import('@/components/shows/ShowMakerDialog'));
const SavedShowsDialog = lazy(() => import('@/components/shows/SavedShowsDialog'));

// The header's buttons with their words: the atlas's burgundy pill, and the raised navy one,
// small (as Life's One Shots' Share)
const SIZE = '[--btn-size:0.95rem] [--btn-leading:1.25rem] [--btn-pad-y:0.45rem] [--btn-pad-x:1rem]';
export const ALBUM_PILL = `btn-atlas grid-flow-col items-center gap-2 whitespace-nowrap ${SIZE}`;
export const ALBUM_QUIET_PILL = `btn-paper grid-flow-col items-center gap-2 whitespace-nowrap ${SIZE}`;
// An icon alone, round, as MapIconButton's
const ROUND_QUIET = 'btn-paper grid size-9 place-items-center rounded-full text-center [--btn-pad-x:0] [--btn-pad-y:0] [--btn-leading:1] [--btn-size:1.0625rem]';
const ROUND_QUIET_SMALL = 'btn-paper grid size-8 place-items-center rounded-full text-center [--btn-pad-x:0] [--btn-pad-y:0] [--btn-leading:1] [--btn-size:0.875rem]';

/**
 * The photo album's buttons, on its header's row (17 Dec 2026, the user's redesign): "Play my
 * world" (`onPlay`, once there are photos: `canPlay`), "Add photos" (an editor's: `onAddPhotos`)
 * and, for the map's editors (`showMapId`), "Slideshows": a list with "Make a slideshow" (of photos
 * chosen from `source`, the whole album) and "Saved slideshows". With room (`labelled`) each has
 * its words, as drawn on a wide screen; else round buttons with icons alone, named for screen
 * readers and in their tooltips, the slideshows behind "…" (a phone, a laptop); `small` on a
 * phone, so they fit beside the album's name.
 * `whose` (utils/map/mapOwnerWords.js): a visitor plays the owner's world, "Play Riley’s world"
 * (2 Jan 2027, the browser test run's finding 38); null, the map's own people's "Play my world".
 */
function AlbumActions({ labelled = false, small = false, canPlay = false, onPlay = null, whose = null, onAddPhotos = null, showMapId = null, source }) {
  const [dialog, setDialog] = useState(null);
  const playLabel = `Play ${myOr(whose)} world`;
  const slideshows = showMapId
    ? [
        { key: 'make', label: 'Make a slideshow', icon: <FaFilm />, onSelect: () => setDialog('make') },
        { key: 'saved', label: 'Saved slideshows', icon: <FaFolderOpen />, onSelect: () => setDialog('saved') },
      ]
    : [];

  return (
    <div className={`grid grid-flow-col items-center ${small ? 'gap-1.5' : 'gap-2'}`} data-album-actions=''>
      {canPlay ? (
        labelled ? (
          <button type='button' onClick={() => onPlay()} className={ALBUM_PILL}>
            <FaPlay aria-hidden='true' className='text-sm' />
            {/* An owner's long name is cut short, never pushing the album's name off its row */}
            <span className='max-w-56 truncate'>{playLabel}</span>
          </button>
        ) : (
          <MapIconButton label={playLabel} small={small} onClick={() => onPlay()}>
            <FaPlay aria-hidden='true' className='translate-x-px' />
          </MapIconButton>
        )
      ) : null}
      {onAddPhotos ? (
        labelled ? (
          <button type='button' onClick={onAddPhotos} className={ALBUM_PILL}>
            <FaPlus aria-hidden='true' className='text-sm' />
            <span>Add photos</span>
          </button>
        ) : (
          <MapIconButton label='Add photos' small={small} onClick={onAddPhotos}>
            <FaPlus aria-hidden='true' />
          </MapIconButton>
        )
      ) : null}
      {slideshows.length ? (
        labelled ? (
          <AlbumMenu
            name='slideshows'
            label='Slideshows'
            buttonClass={ALBUM_QUIET_PILL}
            items={slideshows}
            button={
              <>
                <FaFilm aria-hidden='true' className='text-sm' />
                <span>Slideshows</span>
                <FaChevronDown aria-hidden='true' className='text-xs' />
              </>
            }
          />
        ) : (
          <AlbumMenu name='slideshows' label='Slideshows' title='Slideshows' buttonClass={small ? ROUND_QUIET_SMALL : ROUND_QUIET} items={slideshows} button={<FaEllipsisH aria-hidden='true' />} />
        )
      ) : null}

      {dialog === 'make' ? (
        <Suspense fallback={null}>
          <ShowMakerDialog mapId={showMapId} source={source} onClose={() => setDialog(null)} />
        </Suspense>
      ) : dialog === 'saved' ? (
        <Suspense fallback={null}>
          <SavedShowsDialog mapId={showMapId} onClose={() => setDialog(null)} />
        </Suspense>
      ) : null}
    </div>
  );
}

export default AlbumActions;
