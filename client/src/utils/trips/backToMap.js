// The trip page's closing banner's words (components/trips/TripBackToMap.jsx; 20 Dec 2026). A link's
// description is where it goes: AppLink names it "Go to <description>".
import { MAP_PAGE_URL, mapPath } from '@/utils/constants/routes';

/** The banner's words: back to the trip's own map, or to your own when you were added to the trip alone. */
export function backToMapWords(trip) {
  if (trip.canOpenMap && trip.mapId) {
    const mapName = trip.mapName || 'the map';
    return {
      title: 'Back to the map',
      text: `See this trip among the rest of ${mapName}.`,
      link: { to: mapPath(trip.mapId), label: 'Back to the map', description: mapName },
    };
  }
  return {
    title: 'Back to your map',
    text: 'Every trip you’re on can sit on your own map too.',
    link: { to: MAP_PAGE_URL, label: 'Open your map', description: 'your My Planet View map' },
  };
}
