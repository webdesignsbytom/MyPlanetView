// The map's trips page's words (pages/trips/MapTripsPage.jsx; 21 Dec 2026, the user's wish: "a new
// page for all trips"). Pure.
import { MAP_PAGE_URL, mapPath } from '@/utils/constants/routes';
import { plural } from '@/utils/functions/plural';
import { countryName } from '@/utils/map/countries';
import { tripDatesOf } from './tripDates';

// The countries named on a ticket before the rest are counted ("and 2 more")
export const WHERE_NAMED_MAX = 3;

/** Where a trip goes, from its stops' places: "Japan", "Iceland, Norway and Sweden", "Peru, Chile, Bolivia and 2 more". */
export function whereWords(countryCodes) {
  const names = (countryCodes || []).map(countryName);
  if (!names.length) return '';
  if (names.length <= WHERE_NAMED_MAX) return names.length === 1 ? names[0] : `${names.slice(0, -1).join(', ')} and ${names.at(-1)}`;
  return `${names.slice(0, WHERE_NAMED_MAX).join(', ')} and ${names.length - WHERE_NAMED_MAX} more`;
}

/**
 * A trip's ticket's fields, a boarding pass's (`{ key, label, value }`): when, where (only with its
 * places), and its stops and photos; a group trip the viewer isn't on (`canOpen: false`) has only
 * when and where, as the map's trips panel shows it.
 */
export function tripTicketFields(trip) {
  const limited = trip.linked && trip.canOpen === false;
  const where = whereWords(trip.countryCodes);
  return [
    { key: 'when', label: 'When', value: tripDatesOf(trip) || 'No dates yet' },
    ...(where ? [{ key: 'where', label: 'Where', value: where }] : []),
    ...(limited
      ? []
      : [
          { key: 'stops', label: 'Stops', value: String(trip.stopCount ?? 0) },
          { key: 'photos', label: 'Photos', value: String(trip.photoCount ?? 0) },
        ]),
  ];
}

/** The line under the page's title: "15 trips: 4 coming up, 11 past." */
export function tripsSummary(groups) {
  const count = (key) => groups.find((group) => group.key === key)?.trips.length || 0;
  const [coming, past] = [count('coming'), count('past')];
  const total = coming + past;
  if (!total) return 'No trips on this map yet.';
  const parts = [coming ? `${coming} coming up` : null, past ? `${past} past` : null].filter(Boolean);
  return `${plural(total, 'trip')}: ${parts.join(', ')}.`;
}

/**
 * The page's closing banner back to the map (components/trips/TripsBackToMap.jsx; 21 Dec 2026, the
 * user's wish: "add the back to map cta at the bottom"): to the map whose trips these are, or /map
 * for your own map's page (/trips). A link's description is where it goes: AppLink names it "Go to
 * <description>".
 */
export function tripsBackToMapWords(map, { ownMap = false } = {}) {
  const mapName = map?.name || 'the map';
  return {
    title: 'Back to the map',
    text: `See where these trips went on ${mapName}.`,
    link: { to: ownMap || !map?.id ? MAP_PAGE_URL : mapPath(map.id), label: 'Back to the map', description: mapName },
  };
}
