-- The bucket list (docs/API.md "Bucket list"; 10 Dec 2026, the user's wish): a map's own list
-- of things to do, each ticked off by a moment of the kind BUCKET_LIST

-- AlterTable
ALTER TABLE "moment" ADD COLUMN     "bucketItemId" TEXT;

-- CreateTable
CREATE TABLE "bucket_item" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "title" TEXT NOT NULL,
    "notes" TEXT,
    "countryCode" CHAR(2),
    "landmarkId" TEXT,
    "position" INTEGER NOT NULL,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "bucket_item_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE INDEX "bucket_item_mapId_position_idx" ON "bucket_item"("mapId", "position");

-- CreateIndex
CREATE INDEX "bucket_item_countryCode_idx" ON "bucket_item"("countryCode");

-- CreateIndex
CREATE INDEX "bucket_item_landmarkId_idx" ON "bucket_item"("landmarkId");

-- CreateIndex
CREATE INDEX "bucket_item_createdById_idx" ON "bucket_item"("createdById");

-- CreateIndex
CREATE UNIQUE INDEX "moment_bucketItemId_key" ON "moment"("bucketItemId");

-- AddForeignKey
ALTER TABLE "moment" ADD CONSTRAINT "moment_bucketItemId_fkey" FOREIGN KEY ("bucketItemId") REFERENCES "bucket_item"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "bucket_item" ADD CONSTRAINT "bucket_item_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "bucket_item" ADD CONSTRAINT "bucket_item_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "bucket_item" ADD CONSTRAINT "bucket_item_landmarkId_fkey" FOREIGN KEY ("landmarkId") REFERENCES "landmark"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "bucket_item" ADD CONSTRAINT "bucket_item_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- A moment is a bucket list item's tick exactly when its kind is BUCKET_LIST (Prisma can't say it)
ALTER TABLE "moment" ADD CONSTRAINT "moment_bucket_kind" CHECK (("bucketItemId" IS NOT NULL) = ("kind" = 'BUCKET_LIST'));

-- A title of 1 to 120 characters (cleaned in code)
ALTER TABLE "bucket_item" ADD CONSTRAINT "bucket_item_title" CHECK (char_length("title") BETWEEN 1 AND 120);
