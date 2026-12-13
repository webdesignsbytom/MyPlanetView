-- The bin for deleted maps (docs/API.md "Deleting a map"; 14 Dec 2026): when the owner deleted
-- the map, kept 30 days to restore it or for a co-owner to keep it, then deleted for good by the
-- daily clean-up

-- AlterTable
ALTER TABLE "travel_map" ADD COLUMN     "deletedAt" TIMESTAMP(3);

-- CreateIndex
CREATE INDEX "travel_map_deletedAt_idx" ON "travel_map"("deletedAt");

-- The default map is never deleted, so never in the bin
ALTER TABLE "travel_map" ADD CONSTRAINT "travel_map_bin_not_default" CHECK ("deletedAt" IS NULL OR NOT "isDefault");
