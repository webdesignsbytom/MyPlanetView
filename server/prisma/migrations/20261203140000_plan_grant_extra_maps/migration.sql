-- Extra maps on a complimentary membership (docs/API.md "Plans and billing"; 3 Dec 2026, the
-- user's wish: some people get every map free, some only their main one): each is one more
-- map on the plan while the membership runs, as a paid extra map is.

-- AlterTable
ALTER TABLE "plan_grant" ADD COLUMN     "extraMaps" INTEGER NOT NULL DEFAULT 0;

ALTER TABLE "plan_grant" ADD CONSTRAINT "plan_grant_extra_maps_not_negative"
  CHECK ("extraMaps" >= 0);
