-- A "been here" tick's day (2 Jan 2027, the user: "start adding dates to these landmarks ... so
-- it can count them": the year in travel couldn't count a tick, as it had no date). The day they
-- were there, not the day it was ticked; none when it isn't known.

-- AlterTable
ALTER TABLE "landmark_visit" ADD COLUMN     "beenOn" DATE;

-- The ticks already made, dated from each map's own photos and trips by the rules a new tick is
-- dated by (server/src/utils/landmarkVisitDay.js), one after another, each only where the one
-- before found nothing. Only the users' own rows are read and changed; no reference data is loaded.
-- A day must be one a visit could have, 1 January 1900 to tomorrow (utils/firstVisits.js visitDay).

-- 1. The earliest day taken of a photo matched to the landmark on the map (a confirmed match or a
--    GPS suggestion, within its radius), by the match's own [mapId, landmarkId] index
UPDATE "landmark_visit" AS lv SET "beenOn" = (
  SELECT MIN(p."takenAt")::date
  FROM "photo_landmark" AS pl
  JOIN "photo" AS p ON p."id" = pl."photoId"
  WHERE pl."mapId" = lv."mapId" AND pl."landmarkId" = lv."landmarkId"
    AND p."takenAt" >= TIMESTAMP '1900-01-01' AND p."takenAt"::date <= CURRENT_DATE + 1
);

-- 2. Else the earliest of the map's completed trips' stops at it (its own trips and those added to
--    it): a stop that is the landmark, or whose exact spot is within the landmark's match radius
--    (the haversine distance, as utils/distance.js), on its arrival, else its trip's start
UPDATE "landmark_visit" AS lv SET "beenOn" = (
  SELECT MIN(COALESCE(s."arriveOn", t."startDate"::date))
  FROM "trip_stop" AS s
  JOIN "trip" AS t ON t."id" = s."tripId"
  JOIN "landmark" AS l ON l."id" = lv."landmarkId"
  WHERE t."status" = 'COMPLETED'
    AND (t."mapId" = lv."mapId" OR EXISTS (SELECT 1 FROM "trip_map" AS tm WHERE tm."tripId" = t."id" AND tm."mapId" = lv."mapId"))
    AND (
      s."landmarkId" = lv."landmarkId"
      OR (
        s."latitude" IS NOT NULL AND s."longitude" IS NOT NULL
        AND 2 * 6371008.8 * asin(least(1, sqrt(
          power(sin(radians(l."latitude" - s."latitude") / 2), 2)
          + cos(radians(s."latitude")) * cos(radians(l."latitude")) * power(sin(radians(l."longitude" - s."longitude") / 2), 2)
        ))) <= l."matchRadiusM"
      )
    )
    AND COALESCE(s."arriveOn", t."startDate"::date) BETWEEN DATE '1900-01-01' AND CURRENT_DATE + 1
)
WHERE lv."beenOn" IS NULL;

-- 3. Else the "First went" of the landmark's country, when it's marked visited (never lived in: the
--    day someone moved there says nothing of when they saw a landmark). A UK landmark on a map that
--    splits the UK is in a nation found from its position, which plain SQL can't tell: left empty
UPDATE "landmark_visit" AS lv SET "beenOn" = v."firstVisitedOn"
FROM "landmark" AS l, "country_visit" AS v, "travel_map" AS m
WHERE lv."beenOn" IS NULL
  AND l."id" = lv."landmarkId"
  AND m."id" = lv."mapId"
  AND v."mapId" = lv."mapId" AND v."countryCode" = l."countryCode"
  AND v."status" = 'VISITED'
  AND v."firstVisitedOn" BETWEEN DATE '1900-01-01' AND CURRENT_DATE + 1
  AND NOT (m."splitUk" AND l."countryCode" = 'GB');
