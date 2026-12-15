import React from 'react';
// Icons
import { FaFolderOpen } from 'react-icons/fa';
// Components
import LoadingSpinner from '@/components/utils/LoadingSpinner';

/**
 * The photo album's folders (docs/API.md "Photo folders"; 15 Dec 2026, the user's wish): one card
 * each, its first photo, its name and "12 photos · 2015", pressed to open it (`onOpen(folder)`).
 * `folders` from utils/photos/photoFolders.js (countryFolders, tripFolders).
 */
function PhotoFolderGrid({ folders, loading = false, error = null, emptyText, onOpen, label }) {
  if (loading && !folders.length) {
    return (
      <div className='grid place-items-center py-4' role='status'>
        <LoadingSpinner />
        <span className='sr-only'>Loading the folders…</span>
      </div>
    );
  }
  if (error && !folders.length) {
    return (
      <p role='alert' className='text-sm text-status-critical'>
        {error}
      </p>
    );
  }
  if (!folders.length) return <p className='text-sm opacity-80'>{emptyText}</p>;
  return (
    <ul aria-label={label} className='grid grid-cols-2 gap-3 md:grid-cols-[repeat(auto-fill,minmax(11rem,1fr))]'>
      {folders.map((folder) => (
        <li key={folder.key} className='grid'>
          <button
            type='button'
            onClick={() => onOpen(folder)}
            data-photo-folder={folder.key}
            className='grid content-start gap-1 rounded-md p-1 text-left hover:bg-paper-cream focus-visible:outline-2'
          >
            {folder.cover?.thumbUrl ? (
              <img src={folder.cover.thumbUrl} alt='' loading='lazy' className='aspect-square w-full rounded-md bg-field object-cover' />
            ) : (
              <span aria-hidden='true' className='grid aspect-square w-full place-items-center rounded-md bg-field text-3xl opacity-60'>
                <FaFolderOpen />
              </span>
            )}
            <span className='truncate font-semibold leading-tight'>{folder.title}</span>
            <span className='truncate text-xs opacity-80'>{folder.line}</span>
          </button>
        </li>
      ))}
    </ul>
  );
}

export default PhotoFolderGrid;
