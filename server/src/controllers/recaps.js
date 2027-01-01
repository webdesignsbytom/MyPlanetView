// "Your year in travel" (docs/API.md "Year in travel"; 21 Nov 2026, the user's wish): one
// calendar year of a map, or any range up to a year (8 Dec 2026, the user's wish: the year since
// a birthday), for anyone on it (never through a share link), counting what they may see: the
// owner and editors hidden photos and moments too, others never.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse } from '../utils/responses/responses.js';
import { canEdit, canView } from '../utils/access.js';
import { RECAP_HIGHLIGHTS, buildRecap, flightsOf, momentListOf, parseRecapRange, parseRecapYear, stampsOf, tripsInRange, yearRange } from '../utils/recaps.js';
import {
  countYearOneShots,
  findRecapYears,
  findTripsForRecap,
  findYearFlights,
  findYearHighlightPhotos,
  findYearMoments,
  findYearPhotoGroups,
  findYearStamps,
  findYearTicks,
} from '../domain/recaps.js';
import { landmarkPlace } from '../utils/ukNations.js';
import { findCompletedTripsForStats, findMapStatsRow, findMapTravellers, findMapVisitsForStats } from '../domain/maps.js';
import { findFlightsForDistance } from '../domain/flights.js';
import { DISPLAY_LIST_SELECT } from '../domain/photos.js';
import { continentsByCode, placePositions } from './helpers/countries.js';
import { photoListItem } from './helpers/views.js';
import { badRequest, handler, loadMap, notFound } from './helpers/travel.js';
import { distanceTravelledKm } from '../utils/tripDistance.js';
import { homeOf } from '../utils/travelStats.js';
import { COUNTED_VISIT_STATUSES } from '../utils/travelValidation.js';

const D = DOMAINS.maps;

// The recap of one range (`{ from, to }`) of a map, as `role` sees it; a calendar `year` when it's one
async function recapOf(map, role, range, year = null) {
  const includeHidden = canEdit(role);
  const query = { ...range, includeHidden };
  const [photoGroups, visits, trips, moments, stampRows, tickRows, flightRows, oneShots, continentByCode, completedTrips, allFlights, travellers, statsRow, positions] = await Promise.all([
    findYearPhotoGroups(map.id, query),
    // Every visit: the range's first visits for its places, and all of them for the distance
    findMapVisitsForStats(map.id),
    findTripsForRecap(map.id),
    findYearMoments(map.id, query),
    findYearStamps(map.id, query),
    // The landmarks ticked "been here" on a day in the range (2 Jan 2027, the user: "so it can
    // count them"): stamps with the photos' (each landmark once), and places been to that year
    findYearTicks(map.id, range),
    findYearFlights(map.id, range),
    countYearOneShots(map.id, range),
    continentsByCode(),
    // The distance travelled, as every page counts it (2 Jan 2027, the user: "all stats should
    // match and be correct"): the map's completed trips, its flights, its home and its pins
    findCompletedTripsForStats(map.id),
    findFlightsForDistance(map.id),
    findMapTravellers(map.id),
    findMapStatsRow(map.id),
    placePositions(),
  ]);
  const rangeTrips = tripsInRange(trips, range);
  const splitUk = Boolean(map.splitUk);
  const { photoCountries, ...recap } = buildRecap({
    ...(year ? { year } : { range }),
    splitUk,
    photoGroups,
    visits,
    trips: rangeTrips,
    moments,
    ticks: tickRows.map((row) => ({ countryCode: landmarkPlace(row.landmark, splitUk), beenOn: row.beenOn })),
    continentByCode,
  });
  // A photo from each country it has photos of, most photographed first
  const highlightRows = await findYearHighlightPhotos(map.id, {
    ...query,
    countryCodes: photoCountries.slice(0, RECAP_HIGHLIGHTS),
    select: DISPLAY_LIST_SELECT,
  });
  const highlights = await Promise.all(highlightRows.map((photo) => photoListItem(photo, role)));
  // The flight log's and Life's One Shots' share of the year, for its numbers. The distance
  // travelled is the statistics' rule kept to the range (utils/tripDistance.js): its trips' legs,
  // its flights, each journey once, and home and back to places no trip or flight reached, first
  // visited in it. `tripDistanceKm`, the part not flown, stays for a page loaded before the change
  const homeCountryCode = homeOf({ homeCountryCode: statsRow?.homeCountryCode ?? null, ownerId: statsRow?.ownerId ?? null, travellers });
  const counted = visits.filter((visit) => COUNTED_VISIT_STATUSES.includes(visit.status));
  const distanceKm = distanceTravelledKm({ trips: completedTrips, flights: allFlights, visits: counted, positions, homeCountryCode }, range);
  const flights = flightsOf(flightRows);
  return {
    ...recap,
    stamps: stampsOf([...stampRows, ...tickRows.map((row) => ({ landmarkId: row.landmarkId, name: row.landmark.name, countryCode: row.landmark.countryCode }))]),
    momentList: momentListOf(moments),
    flights,
    oneShots,
    distanceKm,
    tripDistanceKm: Math.max(0, distanceKm - flights.distanceKm),
    highlights,
  };
}

// GET /maps/:mapId/recap/:year -> { recap } (with `years`, every year the map has anything in)
export const getYearRecapHandler = handler(D, 'Get year in travel', async (req, res) => {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (!canView(role)) return notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
  const year = parseRecapYear(req.params.year);
  if (!year) return badRequest(req, res, D, EVENT_MESSAGES.invalidRecapYear);

  const [years, recap] = await Promise.all([findRecapYears(map.id, { includeHidden: canEdit(role) }), recapOf(map, role, yearRange(year), year)]);
  return sendDataResponse(res, 200, { recap: { ...recap, years } });
});

// GET /maps/:mapId/recap?from=YYYY-MM-DD&to=YYYY-MM-DD -> { recap } (`to` not included; its
// `year` null): the birthday's look back, the year since the last one
export const getRangeRecapHandler = handler(D, 'Get travel between days', async (req, res) => {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (!canView(role)) return notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
  const range = parseRecapRange(req.query || {});
  if (!range) return badRequest(req, res, D, EVENT_MESSAGES.invalidRecapRange);
  return sendDataResponse(res, 200, { recap: await recapOf(map, role, range) });
});
