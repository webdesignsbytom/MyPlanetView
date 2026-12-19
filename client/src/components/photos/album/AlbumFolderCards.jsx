import React from 'react';
// Icons
import { FaFolderOpen } from 'react-icons/fa';

/**
 * The photo album's country or trip albums as cards (17 Dec 2026, the user's redesign): each its
 * first photo as a print in the landmark cards' white frame, straight, never tilted (19 Dec 2026,
 * the user's wish; a thin gold edge with round corners before), upright, its name and
 * "12 photos · 2015" along its foot over a shade,
 * pressed to open it (`onOpen(folder)`); a long name on two lines. Two across on a phone, as many
 * as fit elsewhere. `label` names the list; `folders` from utils/photos/photoFolders.js
 * (countryFolders, tripFolders: a trip's `cardLine`, its year, in place of its days).
 */
function AlbumFolderCards({ folders, onOpen, label }) {
  return (
    <ul aria-label={label} className='grid grid-cols-[repeat(auto-fill,minmax(10.5rem,1fr))] content-start gap-3 phone:grid-cols-2 phone:gap-2.5' data-album-cards=''>
      {folders.map((folder) => (
        <li key={folder.key} className='grid'>
          <button
            type='button'
            onClick={() => onOpen(folder)}
            data-photo-folder={folder.key}
            className='relative grid aspect-[4/5] w-full cursor-pointer overflow-hidden border-4 border-photo-white bg-atlas-field text-left shadow-paper focus-visible:outline-2 phone:aspect-[4/3]'
          >
            {folder.cover?.thumbUrl ? (
              <img src={folder.cover.thumbUrl} alt='' loading='lazy' decoding='async' draggable={false} className='h-full w-full object-cover' />
            ) : (
              <span aria-hidden='true' className='grid h-full w-full place-items-center text-3xl text-atlas-gold/70'>
                <FaFolderOpen />
              </span>
            )}
            <span className='absolute inset-x-0 bottom-0 grid bg-linear-to-t from-photo-stage/85 via-photo-stage/50 to-transparent px-3 pb-2 pt-10'>
              <span className='line-clamp-2 break-words text-lg leading-tight text-atlas-cream'>{folder.title}</span>
              <span className='truncate text-xs text-atlas-cream/85'>{folder.cardLine ?? folder.line}</span>
            </span>
          </button>
        </li>
      ))}
    </ul>
  );
}

export default AlbumFolderCards;
