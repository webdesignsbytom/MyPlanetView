-- The monthly photo themes deleted (19 Dec 2026, the user's wish: "delete it completely"; they
-- were switched off on 14 Dec 2026). What counted them goes first: the theme badges awarded
-- (themes-3, themes-6, themes-12) and any friends challenge counting theme photos (its
-- entries cascade with it), then the two tables, then THEME_PHOTOS from the challenges'
-- measures. The tables' own CHECKs and indexes go with them.

-- The theme badges awarded
DELETE FROM "badge_award" WHERE "badgeKey" LIKE 'themes-%';

-- Friends challenges counting theme photos
DELETE FROM "friend_challenge" WHERE "measure" = 'THEME_PHOTOS';

-- The themes and their entries
DROP TABLE "photo_theme_entry";
DROP TABLE "photo_theme";

-- AlterEnum: THEME_PHOTOS taken out of the challenges' measures
CREATE TYPE "ChallengeMeasure_new" AS ENUM ('NEW_COUNTRIES', 'COUNTRIES', 'LANDMARKS');
ALTER TABLE "friend_challenge" ALTER COLUMN "measure" TYPE "ChallengeMeasure_new" USING ("measure"::text::"ChallengeMeasure_new");
ALTER TYPE "ChallengeMeasure" RENAME TO "ChallengeMeasure_old";
ALTER TYPE "ChallengeMeasure_new" RENAME TO "ChallengeMeasure";
DROP TYPE "ChallengeMeasure_old";
