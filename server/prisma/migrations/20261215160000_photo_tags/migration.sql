-- A photo's tags (docs/API.md "Photos"; 15 Dec 2026, the user's wish: in the photo viewer,
-- "display any image tags and allow people to add new tags"): words as typed, each one line of
-- up to 30 (checked in code, utils/photoTags.js)

-- AlterTable
ALTER TABLE "photo" ADD COLUMN     "tags" TEXT[] DEFAULT ARRAY[]::TEXT[];

-- At most 20 a photo
ALTER TABLE "photo" ADD CONSTRAINT "photo_tags" CHECK (cardinality("tags") <= 20);
