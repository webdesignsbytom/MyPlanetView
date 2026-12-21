-- The people who came along on a trip who aren't on the map (docs/API.md "Trips"; 21 Dec 2026,
-- the user's wish: a plus on the trip page's "Who went"): their names as typed, each one line of
-- up to 60 (checked in code), as a moment's people met

-- AlterTable
ALTER TABLE "trip" ADD COLUMN     "companions" TEXT[] DEFAULT ARRAY[]::TEXT[];

-- At most 20 a trip
ALTER TABLE "trip" ADD CONSTRAINT "trip_companions" CHECK (cardinality("companions") <= 20);
