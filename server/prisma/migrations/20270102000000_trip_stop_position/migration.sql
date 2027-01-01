-- A trip stop's exact spot (2 Jan 2027, the user: "yes keep the exact spot for imported stops"):
-- a Polarsteps step's position, which places the stop for the distance travelled before its
-- landmark or town. No data is loaded: stops already imported keep none.

-- AlterTable
ALTER TABLE "trip_stop" ADD COLUMN     "latitude" DOUBLE PRECISION,
ADD COLUMN     "longitude" DOUBLE PRECISION;

-- Checks Prisma can't express, as a photo's: both or neither, each in range
ALTER TABLE "trip_stop" ADD CONSTRAINT "trip_stop_position" CHECK (
  ("latitude" IS NULL) = ("longitude" IS NULL)
  AND ("latitude" IS NULL OR ("latitude" BETWEEN -90 AND 90 AND "longitude" BETWEEN -180 AND 180))
);
