-- AlterTable
ALTER TABLE "photo" ADD COLUMN     "contentHash" CHAR(64);

-- CreateIndex
CREATE INDEX "photo_mapId_contentHash_idx" ON "photo"("mapId", "contentHash");


-- A photo's hash is a SHA-256 in lower-case hex, or none (the server's utils/contentHash.js
-- checks it too; 2 Jan 2027, the browser test run's finding 33)
ALTER TABLE "photo" ADD CONSTRAINT "photo_content_hash" CHECK ("contentHash" IS NULL OR "contentHash" ~ '^[0-9a-f]{64}$');
