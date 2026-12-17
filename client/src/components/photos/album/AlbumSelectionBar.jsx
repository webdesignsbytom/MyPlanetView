import React from 'react';
// Icons
import { FaFilm, FaPlay, FaTag } from 'react-icons/fa';
// Utils
import { chosenWords } from '@/utils/photos/albumLayout';
import { ALBUM_PILL, ALBUM_QUIET_PILL } from './AlbumActions';

/**
 * What to do with the photos chosen in the photo album (17 Dec 2026, the user's redesign: its
 * select button): how many, then "Play these" (`onPlay`), "Make a slideshow" of them (the map's
 * editors: `onMakeShow`), "Tag them" (its editors: `onTag`), each only once one is chosen, then
 * "Choose all" (the photos loaded so far), "Clear" and "Done" (stop choosing). `note` says why a
 * photo couldn't be chosen (the most at once).
 */
function AlbumSelectionBar({ count, onPlay = null, onMakeShow = null, onTag = null, onChooseAll, onClear, onDone, note = null }) {
  const some = count > 0;
  return (
    <div className='grid gap-2 rounded-lg border border-atlas-gold-muted bg-atlas-deep/60 px-3 py-2.5' data-album-selection={count}>
      <div className='grid items-center gap-2 lg:grid-cols-[auto_minmax(0,1fr)_auto]'>
        <p role='status' className='font-semibold text-atlas-cream'>
          {some ? chosenWords(count) : 'Press photos to choose them'}
        </p>
        <div className='grid grid-flow-row justify-start gap-2 sm:grid-flow-col sm:auto-cols-max'>
          {some && onPlay ? (
            <button type='button' onClick={onPlay} className={ALBUM_PILL}>
              <FaPlay aria-hidden='true' className='text-sm' />
              <span>Play these</span>
            </button>
          ) : null}
          {some && onMakeShow ? (
            <button type='button' onClick={onMakeShow} className={ALBUM_QUIET_PILL}>
              <FaFilm aria-hidden='true' className='text-sm' />
              <span>Make a slideshow</span>
            </button>
          ) : null}
          {some && onTag ? (
            <button type='button' onClick={onTag} className={ALBUM_QUIET_PILL}>
              <FaTag aria-hidden='true' className='text-sm' />
              <span>Tag them</span>
            </button>
          ) : null}
        </div>
        <div className='grid grid-flow-col justify-start gap-3 text-sm'>
          <button type='button' onClick={onChooseAll} className='cursor-pointer font-medium underline underline-offset-2'>
            Choose all
          </button>
          {some ? (
            <button type='button' onClick={onClear} className='cursor-pointer font-medium underline underline-offset-2'>
              Clear
            </button>
          ) : null}
          <button type='button' onClick={onDone} className='cursor-pointer font-medium underline underline-offset-2'>
            Done
          </button>
        </div>
      </div>
      {note ? (
        <p role='alert' className='text-sm text-atlas-alert'>
          {note}
        </p>
      ) : null}
    </div>
  );
}

export default AlbumSelectionBar;
