-- The people met there who aren't on the map (docs/API.md "Moments"; 15 Dec 2026, the user's
-- wish: "the 'with' buttons should only be for adding extra people who you might of met on
-- holiday"): their names as typed, each one line of up to 60 (checked in code)

-- AlterTable
ALTER TABLE "moment" ADD COLUMN     "peopleMet" TEXT[] DEFAULT ARRAY[]::TEXT[];

-- At most 20 a moment
ALTER TABLE "moment" ADD CONSTRAINT "moment_people_met" CHECK (cardinality("peopleMet") <= 20);
