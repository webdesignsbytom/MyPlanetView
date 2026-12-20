import React from 'react';
// Hooks
import useLandmarks from '@/hooks/useLandmarks';
// Components
import MapPanel from '@/components/map/MapPanel';
import LandmarkAbout from '@/components/landmarks/LandmarkAbout';
// Utils
import { landmarkOfModel } from '@/utils/map/landmarkModelInfo';

/**
 * A little 3D landmark model pressed on a country's own map (CountryMapView; 24 Nov 2026, the
 * user's wishes), or chosen from its list: a panel in the middle of the screen over the dimmed
 * map (the whole screen less a margin on phones), the model's name in its title strip, so a long
 * one wraps there. Two columns from `lg` (one above the other on smaller screens):
 *   - the model alone, big, in the middle of its column;
 *   - about the place: Wikipedia's words, its facts and an editor's "Been here" tick, a first
 *     stamp celebrated with this very model (LandmarkAbout, which the country ticket's landmark
 *     cards open too: LandmarkDialog, 15 Dec 2026).
 * Escape, its close stamp or a press on the dimmed map shuts it; focus is on its title as it
 * opens (MapPanel). CountryMapView keys it by model, so a new one starts afresh.
 */
function LandmarkModelCard({ model, stateName = null, countryName = null, onClose }) {
  const { landmarks } = useLandmarks(null);
  const landmark = landmarkOfModel(landmarks, model);

  return (
    <div
      data-landmark-card={model.id}
      data-map-scrim=''
      className='absolute inset-0 z-30 grid bg-scrim p-3 nophone:place-items-center nophone:px-6 nophone:py-6'
      // A press on the dimmed map round it shuts it, as the map's other panels
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <MapPanel title={model.name} onClose={onClose} large>
        <LandmarkAbout
          name={model.name}
          model={model}
          landmark={landmark}
          stateName={stateName}
          countryName={countryName}
          pictureProps={{ 'data-landmark-model-picture': '' }}
          // As wide as it can be up to 15rem (20rem from lg), its height following (20 Dec 2026, the
          // user's wish: a tall model, Big Ben, came out thin at a fixed height)
          picture={
            <img
              src={model.images[320]}
              alt=''
              width={Math.round(320 * model.aspect)}
              height={320}
              decoding='async'
              draggable='false'
              className='h-auto w-full max-w-60 select-none object-contain lg:max-w-80'
            />
          }
        />
      </MapPanel>
    </div>
  );
}

export default LandmarkModelCard;
