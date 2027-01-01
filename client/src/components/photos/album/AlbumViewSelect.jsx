import React from 'react';
// Components
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { ALBUM_VIEWS } from '@/utils/photos/photoFolders';

const options = (views) => views.map((view) => ({ value: view.id, label: view.label }));
const OPTIONS = options(ALBUM_VIEWS);

/**
 * How the photo album shows its photos (17 Dec 2026, the user's redesign: a dropdown on its top
 * row, as Life's One Shots' lists): Newest added, By date taken, By country, By trip, Search by tag,
 * and "Unplaced photos (3)" while there are some (`views`, photoFolders.js albumViewChoices; 2 Jan
 * 2027, the browser test run's finding 16).
 */
function AlbumViewSelect({ value, onChange, views = null }) {
  return (
    <div className='grid min-w-0' data-album-view-select=''>
      <PlainOptionSelect ariaLabel='Show the photos' value={value} onChange={(event) => onChange(event.target.value)} options={views ? options(views) : OPTIONS} />
    </div>
  );
}

export default AlbumViewSelect;
