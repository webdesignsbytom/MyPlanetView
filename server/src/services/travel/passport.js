// The passport (docs/API.md, "Passport"): a cover, a page for each traveller (the owner and
// co-owners first: passportTravellerOrder), then each pet's (1 Jan 2027), a page per country in the order they were first
// visited, each with its landmark stamps and the landmarks still to stamp, and the totals. One
// passport per map, everyone on it in the one book (29 Nov 2026, the user's decision: "you dont
// get individual passports for everyone in the family map, they all share one"; each traveller's
// own passport, 21 Nov 2026, went).
import { canEdit, canManage } from '../../utils/access.js';
import { isSpecialPlace } from '../../utils/specialPlaces.js';
import { isRegion } from '../../utils/regionPlaces.js';
import { COUNTED_VISIT_STATUSES, toDateOnly } from '../../utils/travelValidation.js';
import { signPhotoUrl } from '../s3/mediaService.js';
import {
  findLandmarkCovers,
  findLandmarkMoments,
  findLandmarksInCountries,
  findPassportMap,
  findCoOwnerUserIds,
  findPassportTravellers,
  findThumbKeys,
  findTravellerTrips,
  findVisitsForPassport,
} from '../../domain/passport.js';
import { findPassportPets } from '../../domain/pets.js';
import { loadMapFacts } from './achievements.js';
import { countedCountryCodes, landmarkPlace, placeOnMap } from '../../utils/ukNations.js';
import { loadMapPlan } from './plans.js';
import { planOf } from '../../utils/constants/plans.js';
import { earliestOf, passportPageOrder } from '../../utils/passportOrder.js';
import { passportTravellerOrder, travellingSince } from '../../utils/travellerPassport.js';
import { isPassportColour, isPassportLettering } from '../../utils/passportCovers.js';
import { isScrapbookDesign } from '../../utils/scrapbookDesigns.js';
import { homeOf, travelExtras } from '../../utils/travelStats.js';
import { unMembersVisited } from '../../utils/unMembers.js';
import { capitalCounts } from '../../utils/capitals.js';
import { findCompletedTripsForStats } from '../../domain/maps.js';
import { findFlightsForDistance } from '../../domain/flights.js';
import { placePositions } from '../../controllers/helpers/countries.js';

/**
 * The passport photo a traveller's page shows (25 Nov 2026): a picture uploaded for it alone
 * (11 Dec 2026; signed, for everyone who can open the passport, as the map's photos are), or the
 * map photo chosen for it, each with its crop (the DISPLAY copy signed, as a photo's; a hidden one
 * for editors only), else the picture on their own account (a linked traveller's), else null
 * (their initials).
 * -> `{ source: 'UPLOAD'|'MAP'|'ACCOUNT', photoId, url, width, height, focusX, focusY, zoom }` or null
 */
async function portraitOf(row, editor) {
  const crop = { focusX: row.portraitFocusX ?? 0.5, focusY: row.portraitFocusY ?? 0.5, zoom: row.portraitZoom ?? 1 };
  if (row.portraitPicture?.key) {
    return { source: 'UPLOAD', photoId: null, url: await signPhotoUrl(row.portraitPicture.key), width: null, height: null, ...crop };
  }
  const photo = row.portraitPhoto;
  const key = photo?.variants?.[0]?.media?.key;
  if (photo && key && photo.kind === 'PHOTO' && (editor || !photo.hidden)) {
    return {
      source: 'MAP',
      photoId: photo.id,
      url: await signPhotoUrl(key),
      width: photo.width ?? null,
      height: photo.height ?? null,
      ...crop,
    };
  }
  if (row.user?.image) return { source: 'ACCOUNT', photoId: null, url: row.user.image, width: null, height: null, focusX: 0.5, focusY: 0.5, zoom: 1 };
  return null;
}

/**
 * A traveller as their passport page shows them (docs/API.md "Passport"; 25 Nov 2026, the
 * user's wish: "improve passport page for user avatars and info"): their photo (portraitOf),
 * where they were born and their favourite country, the date of birth for editors only (as the
 * map's reply), the day they were added to the map (the "date of issue"), when they started
 * travelling (`since`: their first trip that isn't still planned) and their signature. Never
 * the account they're linked to.
 */
export async function passportTravellerView(row, { editor, since = null }) {
  return {
    id: row.id,
    name: row.name,
    // The passport's Surname (27 Nov 2026)
    lastName: row.lastName ?? null,
    // The passport's Nationality (27 Nov 2026)
    nationalityCode: row.nationalityCode ?? null,
    birthCountryCode: row.birthCountryCode ?? null,
    favouriteCountryCode: row.favouriteCountryCode ?? null,
    // Their own home, the passport's Home (11 Dec 2026: it was the map's, the same for everyone)
    homeCountryCode: row.homeCountryCode ?? null,
    ...(editor ? { birthDate: toDateOnly(row.birthDate) } : {}),
    issuedOn: toDateOnly(row.createdAt),
    travellingSince: toDateOnly(since),
    photo: await portraitOf(row, editor),
    signature: row.signature ?? null,
  };
}

/**
 * A pet as its passport page shows it (1 Jan 2027, the user's wish: "Add a pet to the passport";
 * docs/API.md "Passport"): its photo (portraitOf: uploaded for it or one of the map's, else
 * null, its initials), name, what animal it is and its breed, where it was born and its home,
 * the date of birth for editors only (as a traveller's), and the day it was added to the map
 * (the "date of issue"). The paw print where people sign is the site's own drawing.
 */
export async function passportPetView(row, { editor }) {
  return {
    id: row.id,
    name: row.name,
    animal: row.animal,
    breed: row.breed ?? null,
    birthCountryCode: row.birthCountryCode ?? null,
    homeCountryCode: row.homeCountryCode ?? null,
    ...(editor ? { birthDate: toDateOnly(row.birthDate) } : {}),
    issuedOn: toDateOnly(row.createdAt),
    photo: await portraitOf(row, editor),
  };
}

/** Each traveller's first trip that isn't still planned: Map travellerId -> Date. */
export async function travellingSinceByTraveller(mapId) {
  const byTraveller = new Map();
  for (const row of await findTravellerTrips(mapId)) {
    if (!byTraveller.has(row.travellerId)) byTraveller.set(row.travellerId, []);
    byTraveller.get(row.travellerId).push(row.trip);
  }
  return new Map([...byTraveller].map(([id, trips]) => [id, travellingSince(trips)]));
}

/**
 * The whole passport, as `role` may see it: below editor, hidden photos neither stamp nor
 * show, and a stamp whose chosen photo is hidden shows its earliest visible one instead.
 * -> null when the map is gone
 */
export async function buildPassport(mapId, role) {
  const editor = canEdit(role);
  const [map, travellers, pets, coOwnerIds, visits, covers, mapPlan, since, facts, completedTrips, positions, flightRows] = await Promise.all([
    findPassportMap(mapId),
    findPassportTravellers(mapId),
    findPassportPets(mapId),
    findCoOwnerUserIds(mapId),
    findVisitsForPassport(mapId),
    findLandmarkCovers(mapId),
    loadMapPlan(mapId),
    travellingSinceByTraveller(mapId),
    loadMapFacts(mapId, { includeHidden: editor }),
    // The back page's travel stats (16 Dec 2026), counted as the map's statistics count them
    findCompletedTripsForStats(mapId),
    placePositions(),
    // The flight log: counted, and its part of the distance (2 Jan 2027: one rule on every page)
    findFlightsForDistance(mapId),
  ]);
  if (!map) return null;
  const flights = flightRows.length;

  // The pages: every country marked visited or lived, plus any with a stamp
  const visitByCode = new Map(visits.map((v) => [v.countryCode, v]));
  const codes = new Set([...facts.visited, ...facts.stamps.map((s) => s.countryCode)]);
  // The first visit: the earlier of its first photo and the first visit as set (the UK lived in
  // since 1990 enters then, not with its first photo)
  const enteredOn = (code) => earliestOf(facts.firstPhotoAt.get(code), visitByCode.get(code)?.firstVisitedOn);
  // In the order visited, an undated place on the day it was marked (24 Nov 2026, the user's wish)
  const ordered = passportPageOrder(codes, { enteredOn, markedAt: (code) => visitByCode.get(code)?.createdAt ?? null });

  // Each stamp's photo: the chosen one (unless it's hidden from this caller), else the
  // earliest confirmed one the caller can see
  const coverOf = new Map(covers.filter((c) => editor || !c.hidden).map((c) => [c.landmarkId, c.photoId]));
  const chosenOf = new Map(covers.map((c) => [c.landmarkId, c.photoId]));
  // A landmark ticked "been here" with no photo has none (null)
  const photoOf = (stamp) => coverOf.get(stamp.landmarkId) ?? stamp.photoId;
  const [thumbKeys, moments] = await Promise.all([
    findThumbKeys([...new Set(facts.stamps.map(photoOf).filter(Boolean))]),
    findLandmarkMoments(mapId, [...new Set(facts.stamps.map((s) => s.landmarkId))], { includeHidden: editor }),
  ]);
  // The moments that happened at each stamped landmark
  const momentsAt = new Map();
  for (const moment of moments) {
    if (!momentsAt.has(moment.landmarkId)) momentsAt.set(moment.landmarkId, []);
    momentsAt.get(moment.landmarkId).push({
      id: moment.id,
      title: moment.title,
      kind: moment.kind,
      happenedOn: toDateOnly(moment.happenedOn),
      datePrecision: moment.datePrecision,
    });
  }
  const thumbUrl = async (photoId) => (thumbKeys.has(photoId) ? signPhotoUrl(thumbKeys.get(photoId)) : null);

  const stampsByCountry = new Map();
  for (const stamp of facts.stamps) {
    if (!stampsByCountry.has(stamp.countryCode)) stampsByCountry.set(stamp.countryCode, []);
    stampsByCountry.get(stamp.countryCode).push(stamp);
  }
  // Each page's landmarks: on a map that splits the UK, a nation's are the UK landmarks in it
  const landmarksByCountry = new Map();
  const landmarkCodes = [...new Set(ordered.map((code) => placeOnMap(code, false)))];
  for (const landmark of await findLandmarksInCountries(landmarkCodes)) {
    const place = landmarkPlace(landmark, facts.splitUk);
    if (!landmarksByCountry.has(place)) landmarksByCountry.set(place, []);
    landmarksByCountry.get(place).push(landmark);
  }

  const pages = await Promise.all(
    ordered.map(async (code) => {
      const stamps = (stampsByCountry.get(code) ?? []).sort((a, b) => a.firstShotAt - b.firstShotAt || a.name.localeCompare(b.name));
      const stamped = new Set(stamps.map((s) => s.landmarkId));
      return {
        countryCode: code,
        // VISITED or LIVED; null on a page that has only stamps (even if marked "want to go")
        status: COUNTED_VISIT_STATUSES.includes(visitByCode.get(code)?.status) ? visitByCode.get(code).status : null,
        enteredOn: toDateOnly(enteredOn(code)),
        stamps: await Promise.all(
          stamps.map(async (stamp) => ({
            landmarkId: stamp.landmarkId,
            name: stamp.name,
            isUnesco: stamp.isUnesco,
            stampedOn: toDateOnly(stamp.firstShotAt),
            photoCount: stamp.photoCount,
            // Ticked "been here" with no photo (23 Nov 2026): a stamp with no picture
            ticked: stamp.ticked,
            photo: photoOf(stamp) ? { id: photoOf(stamp), thumbUrl: await thumbUrl(photoOf(stamp)) } : null,
            // The map's moments at this landmark (hidden ones for editors only)
            moments: momentsAt.get(stamp.landmarkId) ?? [],
            // Editors: whether someone picked the photo (else it's the earliest)
            ...(editor ? { photoChosen: chosenOf.has(stamp.landmarkId) } : {}),
          }))
        ),
        toStamp: (landmarksByCountry.get(code) ?? [])
          .filter((l) => !stamped.has(l.id))
          .map((l) => ({ id: l.id, name: l.name, isUnesco: l.isUnesco })),
      };
    })
  );

  // Regions (Bali, Tasmania) have their own visa page, but count only as their own total. The
  // countries are counted as the map's statistics count them (2 Jan 2027, the browser test run:
  // on a map split into the UK's nations, the UK marked before them was counted beside them, one
  // country too many): each nation once, the UK only while none is marked (countedCountryCodes);
  // every page stays
  const counted = [...facts.visited];
  const countries = countedCountryCodes(counted.filter((code) => !isSpecialPlace(code)), facts.splitUk);
  const homeCountryCode = homeOf({ homeCountryCode: map.homeCountryCode, ownerId: map.ownerId, travellers });
  // The days away and the distance, as the map's statistics count them (utils/mapStats.js)
  const extras = travelExtras({ completedTrips, visitedCodes: counted, positions, homeCountryCode, flights: flightRows });
  return {
    // The owner's plan picks the cover (Economy, Business, First Class), as it picks every rule
    map: {
      id: map.id,
      name: map.name,
      groupType: map.groupType,
      ownerName: map.owner?.name ?? null,
      plan: { id: planOf(mapPlan?.plan).id, name: planOf(mapPlan?.plan).name },
      // The map's home, for the statistics (the map's, else the owner's traveller's home or
      // birthplace: utils/travelStats.js); each traveller's page shows their own (11 Dec 2026)
      homeCountryCode,
      // Whether the caller may change the travellers' photos and signatures (the map's editors)
      canEdit: editor,
      // The cover's colour (26 Nov 2026) and lettering (27 Nov 2026; null: the plan's own), and
      // whether the caller may choose them (the owner and co-owners, as the map's style)
      passportColour: isPassportColour(map.passportColour) ? map.passportColour : null,
      passportLettering: isPassportLettering(map.passportLettering) ? map.passportLettering : null,
      canChooseCover: canManage(role),
      // The scrapbook's book (24 Dec 2026; null: not chosen yet) and whether the caller may
      // choose it, as the cover
      scrapbookDesign: isScrapbookDesign(map.scrapbookDesign) ? map.scrapbookDesign : null,
      canChooseScrapbook: canManage(role),
    },
    // Each traveller's page (passportTravellerView), the owner and co-owners first, never the
    // account they're linked to
    travellers: await Promise.all(
      passportTravellerOrder(travellers, [map.ownerId, ...coOwnerIds]).map((row) => passportTravellerView(row, { editor, since: since.get(row.id) ?? null })),
    ),
    // Each pet's page after them (1 Jan 2027, the user's wish), in the order they were added
    pets: await Promise.all(pets.map((row) => passportPetView(row, { editor }))),
    pages,
    totals: {
      countries: countries.length,
      specialPlaces: counted.filter(isSpecialPlace).length,
      regions: counted.filter(isRegion).length,
      continents: new Set(counted.filter((code) => !isRegion(code)).map((code) => facts.continentByCode.get(code)).filter(Boolean)).size,
      landmarks: facts.stamps.length,
      unesco: facts.stamps.filter((s) => s.isUnesco).length,
      // More travel stats on the back page (16 Dec 2026, the user's wish): the UN's 193 member
      // states been to, the capital cities ticked, the flights logged, and the days away and
      // distance on the completed trips (home and back to every other place visited too)
      unCountries: unMembersVisited(counted).length,
      capitals: capitalCounts(facts.capitals).capitals,
      flights,
      daysAway: extras.daysAway,
      distanceKm: extras.distanceKm,
    },
  };
}
