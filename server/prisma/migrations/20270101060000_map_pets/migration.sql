-- Pets on the passport (1 Jan 2027, the user's wish: "Add a pet to the passport"; docs/API.md
-- "Passport"): a page of their own in the map's passport, and nowhere else on the site.
-- CreateEnum
CREATE TYPE "PetAnimal" AS ENUM ('DOG', 'CAT', 'RABBIT', 'GUINEA_PIG', 'HAMSTER', 'FERRET', 'BIRD', 'HORSE', 'TORTOISE', 'OTHER');

-- CreateTable
CREATE TABLE "map_pet" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "animal" "PetAnimal" NOT NULL,
    "breed" TEXT,
    "birthDate" DATE,
    "birthCountryCode" CHAR(2),
    "homeCountryCode" CHAR(2),
    "portraitPhotoId" TEXT,
    "portraitPictureId" TEXT,
    "portraitFocusX" DOUBLE PRECISION,
    "portraitFocusY" DOUBLE PRECISION,
    "portraitZoom" DOUBLE PRECISION,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "map_pet_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "map_pet_portraitPictureId_key" ON "map_pet"("portraitPictureId");

-- CreateIndex
CREATE INDEX "map_pet_mapId_createdAt_idx" ON "map_pet"("mapId", "createdAt");

-- CreateIndex
CREATE INDEX "map_pet_portraitPhotoId_idx" ON "map_pet"("portraitPhotoId");

-- AddForeignKey
ALTER TABLE "map_pet" ADD CONSTRAINT "map_pet_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_pet" ADD CONSTRAINT "map_pet_birthCountryCode_fkey" FOREIGN KEY ("birthCountryCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_pet" ADD CONSTRAINT "map_pet_homeCountryCode_fkey" FOREIGN KEY ("homeCountryCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_pet" ADD CONSTRAINT "map_pet_portraitPhotoId_fkey" FOREIGN KEY ("portraitPhotoId") REFERENCES "photo"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_pet" ADD CONSTRAINT "map_pet_portraitPictureId_fkey" FOREIGN KEY ("portraitPictureId") REFERENCES "media_item"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- Checks Prisma can't express, as the traveller's: a date of birth from 1900 (not in the future
-- is checked in code), and a passport photo's crop inside the photo, an uploaded picture or one
-- of the map's photos but never both, an uploaded one always with its crop
ALTER TABLE "map_pet" ADD CONSTRAINT "map_pet_birth_date" CHECK ("birthDate" IS NULL OR "birthDate" >= DATE '1900-01-01');
ALTER TABLE "map_pet" ADD CONSTRAINT "map_pet_portrait" CHECK (
  ("portraitFocusX" IS NULL OR "portraitFocusX" BETWEEN 0 AND 1)
  AND ("portraitFocusY" IS NULL OR "portraitFocusY" BETWEEN 0 AND 1)
  AND ("portraitZoom" IS NULL OR "portraitZoom" BETWEEN 1 AND 4)
);
ALTER TABLE "map_pet" ADD CONSTRAINT "map_pet_portrait_picture" CHECK (
  ("portraitPictureId" IS NULL OR "portraitPhotoId" IS NULL)
  AND ("portraitPictureId" IS NULL OR ("portraitFocusX" IS NOT NULL AND "portraitFocusY" IS NOT NULL AND "portraitZoom" IS NOT NULL))
);
