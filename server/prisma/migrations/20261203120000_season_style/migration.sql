-- A seasonal map style (docs/API.md "Seasonal map styles"; 3 Dec 2026, the user's wish: a
-- Christmas map in December and January): the style shown in place of the map's own until the
-- season's last day, and the Christmas map switched round.

-- AlterTable
ALTER TABLE "travel_map" ADD COLUMN     "christmasSwapped" BOOLEAN NOT NULL DEFAULT false,
ADD COLUMN     "seasonStyle" TEXT,
ADD COLUMN     "seasonStyleUntil" DATE;

-- A seasonal style always has its season's last day, and the day never stands alone
ALTER TABLE "travel_map" ADD CONSTRAINT "travel_map_season_style" CHECK (("seasonStyle" IS NULL) = ("seasonStyleUntil" IS NULL));
