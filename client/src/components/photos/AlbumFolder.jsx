import React, { useMemo, useState } from 'react';
// Icons
import { FaArrowLeft } from 'react-icons/fa';
// Components
import AlbumList from './AlbumList';
import PressedChoices from './PressedChoices';
// Utils
import { countryName } from '@/utils/map/countries';
import { countryTripFolders, folderFilters } from '@/utils/photos/photoFolders';
import { MAP_PHOTOS } from '@/utils/map/mapPhotoLists';

const ALL = 'all';
const countryOf = (photo) => (photo.countryCode ? countryName(photo.countryCode) : 'No country yet');

/**
 * One of the photo album's folders open (docs/API.md "Photo folders"): a country's photos, with a
 * choice of its trips' smaller albums when it has more than one way in ("Vietnam 2012", "Vietnam
 * 2020", "Not on a trip"; 15 Dec 2026, the user's wish), or a trip's photos with each one's
 * country under it. `onBack` returns to the folders (`backLabel`).
 */
function AlbumFolder({ folder, source, groups, trips, backLabel, onBack, version = 0 }) {
  // A country's trips (the unplaced photos can't be narrowed to "no country" by trip: they stay whole)
  const choices = useMemo(() => (folder.kind === 'country' ? countryTripFolders(groups, folder.code, trips) : []), [folder, groups, trips]);
  const [chosen, setChosen] = useState(ALL);
  const chosenFolder = choices.find((tripFolder) => tripFolder.key === chosen) ?? null;
  const base = { ...source, ...MAP_PHOTOS };
  const filters = chosenFolder
    ? folderFilters(base, chosenFolder, { country: folder.code ?? undefined })
    : folderFilters(base, folder);

  return (
    <div className='grid gap-3' data-album-folder={folder.key}>
      <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3'>
        <button type='button' onClick={onBack} className='grid grid-flow-col items-center gap-1 text-sm font-medium underline underline-offset-2'>
          <FaArrowLeft aria-hidden='true' />
          <span>{backLabel}</span>
        </button>
        <div className='grid'>
          <h3 className='truncate text-lg font-semibold leading-tight'>{folder.title}</h3>
          <p className='truncate text-xs opacity-80'>{folder.line}</p>
        </div>
      </div>
      {choices.length ? (
        <PressedChoices
          label={`${folder.title}’s trips`}
          name='country-trip'
          className='grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-4'
          value={chosen}
          onChange={setChosen}
          options={[
            { key: ALL, label: `Every photo (${folder.count})` },
            ...choices.map((tripFolder) => ({ key: tripFolder.key, label: `${tripFolder.title} (${tripFolder.count})` })),
          ]}
        />
      ) : null}
      <AlbumList
        key={JSON.stringify(filters)}
        filters={filters}
        version={version}
        caption={folder.kind === 'trip' ? countryOf : null}
        emptyText='No photos here yet.'
      />
    </div>
  );
}

export default AlbumFolder;
