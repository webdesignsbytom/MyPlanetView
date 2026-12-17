import React from 'react';
// Components
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { ALBUM_VIEWS } from '@/utils/photos/photoFolders';

const OPTIONS = ALBUM_VIEWS.map((view) => ({ value: view.id, label: view.label }));

/**
 * How the photo album shows its photos (17 Dec 2026, the user's redesign: a dropdown on its top
 * row, as Life's One Shots' lists): Newest added, By date taken, By country, By trip, Search by tag.
 */
function AlbumViewSelect({ value, onChange }) {
  return (
    <div className='grid min-w-0' data-album-view-select=''>
      <PlainOptionSelect ariaLabel='Show the photos' value={value} onChange={(event) => onChange(event.target.value)} options={OPTIONS} />
    </div>
  );
}

export default AlbumViewSelect;
