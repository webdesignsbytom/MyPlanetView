// "Your year in travel" (docs/API.md "Year in travel"; 21 Nov 2026, the user's wish): one
// calendar year of a map, or any range up to a year (8 Dec 2026, the user's wish: the year since
// a birthday), for anyone on it (never through a share link), counting what they may see: the
// owner and editors hidden photos and moments too, others never.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse } from '../utils/responses/responses.js';
import { canEdit, canView } from '../utils/access.js';
import { RECAP_HIGHLIGHTS, buildRecap, momentListOf, parseRecapRange, parseRecapYear, stampsOf, tripsInRange, yearRange } from '../utils/recaps.js';
import {
  findDatedVisits,
  findRecapYears,
  findTripsForRecap,
  findYearHighlightPhotos,
  findYearMoments,
  findYearPhotoGroups,
  findYearStamps,
} from '../domain/recaps.js';
import { DISPLAY_LIST_SELECT } from '../domain/photos.js';
import { continentsByCode } from './helpers/countries.js';
import { photoListItem } from './helpers/views.js';
import { badRequest, handler, loadMap, notFound } from './helpers/travel.js';

const D = DOMAINS.maps;

// The recap of one range (`{ from, to }`) of a map, as `role` sees it; a calendar `year` when it's one
async function recapOf(map, role, range, year = null) {
  const includeHidden = canEdit(role);
  const query = { ...range, includeHidden };
  const [photoGroups, visits, trips, moments, stampRows, continentByCode] = await Promise.all([
    findYearPhotoGroups(map.id, query),
    findDatedVisits(map.id),
    findTripsForRecap(map.id),
    findYearMoments(map.id, query),
    findYearStamps(map.id, query),
    continentsByCode(),
  ]);
  const { photoCountries, ...recap } = buildRecap({
    ...(year ? { year } : { range }),
    splitUk: Boolean(map.splitUk),
    photoGroups,
    visits,
    trips: tripsInRange(trips, range),
    moments,
    continentByCode,
  });
  // A photo from each country it has photos of, most photographed first
  const highlightRows = await findYearHighlightPhotos(map.id, {
    ...query,
    countryCodes: photoCountries.slice(0, RECAP_HIGHLIGHTS),
    select: DISPLAY_LIST_SELECT,
  });
  const highlights = await Promise.all(highlightRows.map((photo) => photoListItem(photo, role)));
  return { ...recap, stamps: stampsOf(stampRows), momentList: momentListOf(moments), highlights };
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
