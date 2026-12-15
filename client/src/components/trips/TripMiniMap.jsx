import React, { useMemo } from 'react';
// Hooks
import useMapViewport from '@/hooks/useMapViewport';
import useLandmarks from '@/hooks/useLandmarks';
// Components
import WorldMap from '@/components/map/WorldMap';
import MapBackground from '@/components/map/MapBackground';
import MapZoomControls from '@/components/map/MapZoomControls';
import { useAtlasLook } from '@/components/site/siteLook';
// Utils
import { countryName } from '@/utils/map/countries';
import { mapExtent } from '@/utils/map/projection';
import { isMonoStyle, mapStyleById } from '@/utils/map/mapStyles';
import { isAntarctic } from '@/utils/map/specialPlaces';
import { tripMapBox } from '@/utils/trips/tripMapBox';
import { tripStopMarks } from '@/utils/trips/tripStopSpots';

// The card's shape is the map's: 2000 wide, pole line to pole line (1037.2) with
// Antarctica, the North Pole line to 857 (873.6) without (projection.js mapExtent), so
// zoomed all the way out the whole world fills it
const ASPECT = { true: 'aspect-[2000/1037.2]', false: 'aspect-[2000/873.6]' };

const HINT = 'Drag, or use the arrow keys, to move the map. Plus and minus zoom, as does a double-tap or a pinch; 0 shows the whole trip again.';

// The trip on the world map: its countries coloured in, its stops numbered, labelled and joined,
// each at its own spot (StopMarkers, tripStopMarks: its landmark, a capital or landmark its place
// is named for, else its country's pin, stops on one spot side by side; the landmarks list is
// fetched only for a trip whose stops name a landmark or a place).
// It opens on the countries the trip stops in, all of them in view (tripMapBox), and moves like
// the map page's: drag or a finger to pan, a pinch, a double-tap or the zoom buttons to zoom, the
// arrow keys and plus and minus; the third button (and 0) shows the whole trip again (15 Dec 2026,
// the user's wishes: it was a still picture of the whole world, its stops tiny). The mouse wheel
// still scrolls the page. On an atlas page it's the atlas card, rounded as the cards round it, the
// map's own corners rounded inside it; elsewhere the cream ticket. The zoom buttons sit over the
// map's bottom right corner, under it on a phone, where they'd cover half the map. Antarctica
// follows the viewer's setting, but is always drawn when the trip stops there. The Black and white
// style draws it in greys.
function TripMiniMap({ trip, styleId = 'animated', showAntarctica = true }) {
  const atlas = useAtlasLook();
  const blackAndWhite = isMonoStyle(styleId);
  const stops = useMemo(() => trip.stops || [], [trip.stops]);
  const withAntarctica = showAntarctica || stops.some((stop) => isAntarctic(stop.countryCode));
  const extent = useMemo(() => mapExtent(withAntarctica), [withAntarctica]);
  const home = useMemo(() => tripMapBox(stops), [stops]);
  const viewport = useMapViewport({ wheelZoom: false, extent, home });
  const { landmarks } = useLandmarks(null, { enabled: stops.some((stop) => stop.landmarkId || stop.placeName) });
  const marks = useMemo(() => tripStopMarks(stops, landmarks), [stops, landmarks]);
  const visitsByCode = useMemo(
    () => Object.fromEntries(stops.map((stop) => [stop.countryCode, trip.status === 'COMPLETED' ? 'VISITED' : 'WANT_TO_GO'])),
    [stops, trip.status],
  );
  const route = stops.map((s) => countryName(s.countryCode)).join(', then ');

  return (
    <div
      className={`grid p-3 sm:p-4 ${atlas ? 'atlas-card' : 'ticket-edge rounded-lg bg-paper-cream'}`}
      data-trip-map=''
    >
      <div className='relative grid gap-3'>
        <div
          data-map-style={styleId}
          className={`relative ${ASPECT[withAntarctica]} w-full overflow-hidden rounded-xl border border-poster-brown bg-map-sea ${blackAndWhite ? 'grayscale' : ''}`}
        >
          <MapBackground styleId={styleId} animatedSea={false} />
          <div className='absolute inset-0'>
            <WorldMap
              viewport={viewport}
              seaDepths={!mapStyleById(styleId).background}
              visitsByCode={visitsByCode}
              stopMarks={marks}
              showGrid
              showAntarctica={withAntarctica}
              label={stops.length ? `Route map: ${route}` : `${trip.title}: no stops yet`}
              keyboardHint={HINT}
            />
          </div>
        </div>
        <div className='justify-self-end sm:absolute sm:bottom-3 sm:right-3' data-trip-map-zoom=''>
          <MapZoomControls viewport={viewport} resetLabel={stops.length ? 'Show the whole trip' : 'Show the whole world'} />
        </div>
      </div>
    </div>
  );
}

export default TripMiniMap;
