import React from 'react';
// Icons
import { FaCamera } from 'react-icons/fa';
// Components
import GuideSection from './GuideSection';
import GuidePhoto from './GuidePhoto';
// Utils
import { landmarkGuidePhoto } from '@/utils/countries/guidePhotos';

// 800 -> "800 m", 20000 -> "20 km"
const distance = (metres) => (metres >= 1000 ? `${Math.round(metres / 100) / 10} km` : `${metres} m`);

// A little tilt each, one way then the other, as prints laid on a table
const TILTS = ['-rotate-1', 'rotate-1'];

/**
 * The country's landmarks (content/countries/landmarks.generated.js: its well-known ones,
 * then its World Heritage Sites, nine at most), on the page's ground (19 Dec 2026, the guides'
 * new look): each its photo as a deckle-edged print (credited), its kind, its name, and what the
 * map does with it: a photo taken near it gets the landmark suggested.
 */
function CountryLandmarks({ named, landmarks }) {
  if (!landmarks.length) return null;

  return (
    <GuideSection id='country-landmarks-heading' kicker='Places to see' title={`Landmarks in ${named}`}>
      <ul className='ground-inset grid gap-x-10 gap-y-14 md:grid-cols-2 xl:grid-cols-3'>
        {landmarks.map((landmark, index) => {
          const photo = landmarkGuidePhoto(landmark);
          return (
            <li key={landmark.wikidataId} className='grid content-start gap-3' data-guide-landmark={landmark.slug}>
              {photo ? <GuidePhoto photo={photo} look='deckle' tilt={TILTS[index % 2]} /> : null}
              <div className='grid gap-2'>
                <p className='guide-muted text-xs font-semibold uppercase tracking-xl'>{landmark.category}</p>
                <h3 className='text-2xl font-bold leading-tight text-ground-title'>{landmark.name}</h3>
                <p className='guide-muted grid grid-cols-[auto_minmax(0,1fr)] items-start gap-2.5 leading-relaxed'>
                  <FaCamera aria-hidden='true' className='translate-y-1 text-ground-gold' />
                  <span>
                    Add a photo taken within {distance(landmark.matchRadiusM)} of it, with its location saved, and your map
                    suggests this landmark for it.
                  </span>
                </p>
              </div>
            </li>
          );
        })}
      </ul>
    </GuideSection>
  );
}

export default CountryLandmarks;
