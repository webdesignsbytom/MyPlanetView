-- Each traveller's own home, and a passport photo uploaded for them alone (11 Dec 2026, the
-- user's report and wish: the passport's Home was the map's, else the owner's birthplace, the
-- same for everyone; and "i should also be allowed to upload one", not only one of the map's
-- photos). docs/API.md "Passport".

-- AlterTable
ALTER TABLE "traveller" ADD COLUMN     "homeCountryCode" CHAR(2),
ADD COLUMN     "portraitPictureId" TEXT;

-- CreateIndex
CREATE UNIQUE INDEX "traveller_portraitPictureId_key" ON "traveller"("portraitPictureId");

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_homeCountryCode_fkey" FOREIGN KEY ("homeCountryCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_portraitPictureId_fkey" FOREIGN KEY ("portraitPictureId") REFERENCES "media_item"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- The uploaded picture or a map photo, never both, and the crop with an uploaded one (as
-- traveller_portrait asks it with a map photo)
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_portrait_picture" CHECK (
  ("portraitPictureId" IS NULL OR "portraitPhotoId" IS NULL)
  AND ("portraitPictureId" IS NULL OR ("portraitFocusX" IS NOT NULL AND "portraitFocusY" IS NOT NULL AND "portraitZoom" IS NOT NULL))
);
