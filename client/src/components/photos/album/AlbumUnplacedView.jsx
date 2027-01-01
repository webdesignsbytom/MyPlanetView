import React from 'react';
// Icons
import { FaGlobeEurope } from 'react-icons/fa';
// Components
import AlbumEmpty from '@/components/photos/AlbumEmpty';
import AlbumGallery from './AlbumGallery';
// Utils
import { MAP_PHOTOS } from '@/utils/map/mapPhotoLists';
import { UNPLACED_TITLE, photoCountWords } from '@/utils/photos/photoFolders';
import { photoPlace } from '@/utils/photos/albumLayout';

const ALL_PLACED = <AlbumEmpty name='unplaced' icon={<FaGlobeEurope />} title='Every photo has a country now' text='Photos with no country show here until you give them one.' />;
const HOW = 'These photos have no country yet, so they aren’t on the map: the file had no location and none was chosen, or the location is out at sea. Open one and choose Edit to give it a country.';

/**
 * The photo album's "Unplaced photos" (2 Jan 2027, the browser test run's finding 16; the user:
 * "add a section on the album for unplaced"): the map's photos with no country, in their own
 * order as the "Unplaced photos" panel has them, under their name and how many (`count`, the photo
 * folders'), with what they are and how to place them. A photo pressed opens in the map's photo
 * viewer (`onPlace`, the map page's), where Edit gives it a country and it leaves this list; the
 * rest is any album gallery's (`gallery`: choosing, the slideshow, tags, our adverts).
 */
function AlbumUnplacedView({ source, count = null, version = 0, onPlace, gallery }) {
  return (
    <div className='grid min-h-0 grid-rows-[minmax(0,1fr)]' data-album-unplaced=''>
      <AlbumGallery
        {...gallery}
        filters={{ ...source, ...MAP_PHOTOS, unplaced: true }}
        sortKind='gallery'
        // No country to say: its landmark, if it has one
        caption={(photo) => photoPlace(photo, { country: false })}
        version={version}
        title={UNPLACED_TITLE}
        sub={count ? photoCountWords(count) : null}
        empty={ALL_PLACED}
        onOpen={onPlace}
        beforeGrid={count === 0 ? null : <p className='text-sm' data-album-unplaced-how=''>{HOW}</p>}
      />
    </div>
  );
}

export default AlbumUnplacedView;
