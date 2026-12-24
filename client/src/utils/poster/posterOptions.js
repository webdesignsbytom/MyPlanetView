// What goes on a map's poster (MapPosterDialog, drawn on its ticket: utils/pictures/ticketPictures.js),
// from what the map page already has.
import { countsAsVisited } from '@/utils/map/visitStatus';
import { worldShare } from '@/utils/map/travelStatWords';

const plural = (n, one, many) => `${(n ?? 0).toLocaleString('en-GB')} ${n === 1 ? one : many}`;

/** "8 countries · 2 continents · 3.5% of the world". */
export function posterSubtitle(stats) {
  if (!stats) return '';
  const parts = [plural(stats.countries, 'country', 'countries'), plural(stats.continents, 'continent', 'continents')];
  const share = worldShare(stats.countries, stats.countriesInWorld);
  if (stats.countries && share) parts.push(`${share} of the world`);
  return parts.join(' · ');
}

/** A safe file name from the map's name: "charlie-alex-s-travels". */
export const posterFileBase = (name) =>
  String(name || 'my-map')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 60) || 'my-map';

/**
 * A map's poster: its name, its numbers (`stats`) and the line of them under the name, the places
 * visited or lived in, whether the UK is split, and the file's name.
 */
export function mapPosterOptions(map) {
  return {
    title: map.name,
    subtitle: posterSubtitle(map.stats),
    stats: map.stats ?? null,
    highlight: (map.visits || []).filter((visit) => countsAsVisited(visit.status)).map((visit) => visit.countryCode),
    splitUk: Boolean(map.splitUk),
    fileBase: posterFileBase(map.name),
  };
}
