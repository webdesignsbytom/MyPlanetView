// "Your year in travel" (docs/API.md "Year in travel"; 21 Nov 2026, the user's wish): one
// calendar year of a map, or any range up to a year (8 Dec 2026, the user's wish: the year since
// a birthday), for anyone on it (never through a share link), counting what they may see: the
// owner and editors hidden photos and moments too, others never.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse } from '../utils/responses/responses.js';
import { canEdit, canView } from '../utils/access.js';
import { RECAP_HIGHLIGHTS, buildRecap, flightsOf, momentListOf, parseRecapRange, parseRecapYear, stampsOf, tripsInRange, yearRange } from '../utils/recaps.js';
import {
  countYearOneShots,
  findDatedVisits,
  findLandmarkPositions,
  findRecapYears,
  findTripsForRecap,
  findYearFlights,
  findYearHighlightPhotos,
  findYearMoments,
  findYearPhotoGroups,
  findYearStamps,
} from '../domain/recaps.js';
import { DISPLAY_LIST_SELECT } from '../domain/photos.js';
import { continentsByCode } from './helpers/countries.js';
import { photoListItem } from './helpers/views.js';
import { badRequest, handler, loadMap, notFound } from './helpers/travel.js';
import { tripLegsKm } from '../utils/tripDistance.js';

const D = DOMAINS.maps;

// The recap of one range (`{ from, to }`) of a map, as `role` sees it; a calendar `year` when it's one
async function recapOf(map, role, range, year = null) {
  const includeHidden = canEdit(role);
  const query = { ...range, includeHidden };
  const [photoGroups, visits, trips, moments, stampRows, flightRows, oneShots, continentByCode] = await Promise.all([
    findYearPhotoGroups(map.id, query),
    findDatedVisits(map.id),
    findTripsForRecap(map.id),
    findYearMoments(map.id, query),
    findYearStamps(map.id, query),
    findYearFlights(map.id, range),
    countYearOneShots(map.id, range),
    continentsByCode(),
  ]);
  const rangeTrips = tripsInRange(trips, range);
  const { photoCountries, ...recap } = buildRecap({
    ...(year ? { year } : { range }),
    splitUk: Boolean(map.splitUk),
    photoGroups,
    visits,
    trips: rangeTrips,
    moments,
    continentByCode,
  });
  // A photo from each country it has photos of, most photographed first
  // and the landmarks the year's trips stopped at, placing their stops
  const stopLandmarks = [...new Set(rangeTrips.flatMap((trip) => trip.stops.map((stop) => stop.landmarkId).filter(Boolean)))];
  const [highlightRows, landmarkPositions] = await Promise.all([
    findYearHighlightPhotos(map.id, {
      ...query,
      countryCodes: photoCountries.slice(0, RECAP_HIGHLIGHTS),
      select: DISPLAY_LIST_SELECT,
    }),
    findLandmarkPositions(stopLandmarks),
  ]);
  const highlights = await Promise.all(highlightRows.map((photo) => photoListItem(photo, role)));
  // The flight log's and Life's One Shots' share of the year, for its numbers, and the km between
  // its trips' stops the flight log doesn't hold (22 Dec 2026)
  const tripDistanceKm = tripLegsKm({ trips: rangeTrips, flights: flightRows, range, landmarkPositions });
  return { ...recap, stamps: stampsOf(stampRows), momentList: momentListOf(moments), flights: flightsOf(flightRows), oneShots, tripDistanceKm, highlights };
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
