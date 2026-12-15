-- Goa is just part of India (15 Dec 2026, the user's wish): it was a region (XG, kind REGION,
-- utils/regionPlaces.js) with its own visit, and India's state IN-GA was that visit. Every map's
-- Goa moves onto India, then the place itself goes. Nothing else changes the schema, and on an
-- empty database (CI, a fresh one) every statement does nothing.

-- India gets Goa's visit: a new one where the map had none, else the higher status (lived over
-- visited over want to go), the earlier first visit and Goa's note after its own
INSERT INTO "country_visit" ("mapId", "countryCode", "status", "source", "firstVisitedOn", "notes", "createdAt", "updatedAt")
SELECT "mapId", 'IN', "status", "source", "firstVisitedOn", LEFT('Goa: ' || "notes", 1000), "createdAt", CURRENT_TIMESTAMP
FROM "country_visit"
WHERE "countryCode" = 'XG'
ON CONFLICT ("mapId", "countryCode") DO UPDATE SET
  "status" = CASE
    WHEN (CASE EXCLUDED."status" WHEN 'LIVED' THEN 2 WHEN 'VISITED' THEN 1 ELSE 0 END)
       > (CASE "country_visit"."status" WHEN 'LIVED' THEN 2 WHEN 'VISITED' THEN 1 ELSE 0 END)
    THEN EXCLUDED."status" ELSE "country_visit"."status" END,
  "firstVisitedOn" = CASE
    WHEN EXCLUDED."firstVisitedOn" IS NOT NULL
     AND ("country_visit"."firstVisitedOn" IS NULL OR EXCLUDED."firstVisitedOn" < "country_visit"."firstVisitedOn")
    THEN EXCLUDED."firstVisitedOn" ELSE "country_visit"."firstVisitedOn" END,
  "notes" = CASE
    WHEN EXCLUDED."notes" IS NULL THEN "country_visit"."notes"
    WHEN "country_visit"."notes" IS NULL THEN EXCLUDED."notes"
    ELSE LEFT("country_visit"."notes" || ' ' || EXCLUDED."notes", 1000) END,
  "updatedAt" = CURRENT_TIMESTAMP;

-- India's state map: the Goa state keeps the status Goa had (it was Goa's own visit)
INSERT INTO "subdivision_visit" ("mapId", "subdivisionCode", "countryCode", "status", "createdAt", "updatedAt")
SELECT "mapId", 'IN-GA', 'IN', "status", "createdAt", CURRENT_TIMESTAMP
FROM "country_visit"
WHERE "countryCode" = 'XG'
ON CONFLICT ("mapId", "subdivisionCode") DO NOTHING;

DELETE FROM "country_visit" WHERE "countryCode" = 'XG';

-- Strings tied to Goa are tied to India (one between Goa and India goes, a pair the map already
-- has is kept once), the codes in order (map_string_order)
INSERT INTO "map_string" ("id", "mapId", "kind", "fromCode", "toCode", "createdById", "createdAt")
SELECT gen_random_uuid()::text, s."mapId", s."kind", LEAST(o."code", 'IN'), GREATEST(o."code", 'IN'), s."createdById", s."createdAt"
FROM "map_string" s
CROSS JOIN LATERAL (SELECT CASE WHEN s."fromCode" = 'XG' THEN s."toCode" ELSE s."fromCode" END AS "code") o
WHERE (s."fromCode" = 'XG' OR s."toCode" = 'XG') AND o."code" NOT IN ('XG', 'IN')
ON CONFLICT ("mapId", "kind", "fromCode", "toCode") DO NOTHING;

DELETE FROM "map_string" WHERE "fromCode" = 'XG' OR "toCode" = 'XG';

-- A goal's list of places: India in Goa's place, once
UPDATE "goal"
SET "countryCodes" = CASE WHEN 'IN' = ANY ("countryCodes") THEN array_remove("countryCodes", 'XG') ELSE array_replace("countryCodes", 'XG', 'IN') END
WHERE 'XG' = ANY ("countryCodes");

-- A map design's colour for Goa goes (it had India's to start with)
UPDATE "map_design" SET "countryColours" = "countryColours" - 'XG' WHERE ("countryColours" -> 'XG') IS NOT NULL;

-- Anything else that named Goa names India (regions' photos, stops, moments and the rest were
-- already their country's; this is only so nothing still points at the place)
UPDATE "postcard" SET "countryCode" = 'IN' WHERE "countryCode" = 'XG';
UPDATE "subdivision_visit" SET "countryCode" = 'IN' WHERE "countryCode" = 'XG';
UPDATE "trip_stop" SET "countryCode" = 'IN' WHERE "countryCode" = 'XG';
UPDATE "photo" SET "countryCode" = 'IN' WHERE "countryCode" = 'XG';
UPDATE "moment" SET "countryCode" = 'IN' WHERE "countryCode" = 'XG';
UPDATE "bucket_item" SET "countryCode" = 'IN' WHERE "countryCode" = 'XG';
UPDATE "one_shot" SET "countryCode" = 'IN' WHERE "countryCode" = 'XG';
UPDATE "map_pin" SET "countryCode" = 'IN' WHERE "countryCode" = 'XG';
UPDATE "affiliate_offer" SET "countryCode" = 'IN' WHERE "countryCode" = 'XG';
UPDATE "landmark" SET "countryCode" = 'IN' WHERE "countryCode" = 'XG';
UPDATE "travel_map" SET "homeCountryCode" = 'IN' WHERE "homeCountryCode" = 'XG';
UPDATE "profile" SET "homeCountryCode" = 'IN' WHERE "homeCountryCode" = 'XG';
UPDATE "traveller" SET "birthCountryCode" = 'IN' WHERE "birthCountryCode" = 'XG';
UPDATE "traveller" SET "favouriteCountryCode" = 'IN' WHERE "favouriteCountryCode" = 'XG';
UPDATE "traveller" SET "nationalityCode" = 'IN' WHERE "nationalityCode" = 'XG';
UPDATE "traveller" SET "homeCountryCode" = 'IN' WHERE "homeCountryCode" = 'XG';

-- The place itself (the seed and db:reference no longer have it)
DELETE FROM "country" WHERE "code" = 'XG';
