-- The capital cities checklist (docs/API.md "Capital cities"; 10 Dec 2026, docs/JOBS.md job 19):
-- a capital ticked "been here" on a map, by its Wikidata item, checked in code against the list.

-- CreateTable
CREATE TABLE "capital_visit" (
    "mapId" TEXT NOT NULL,
    "capitalKey" TEXT NOT NULL,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "capital_visit_pkey" PRIMARY KEY ("mapId","capitalKey")
);

-- CreateIndex
CREATE INDEX "capital_visit_createdById_idx" ON "capital_visit"("createdById");

-- AddForeignKey
ALTER TABLE "capital_visit" ADD CONSTRAINT "capital_visit_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "capital_visit" ADD CONSTRAINT "capital_visit_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- A capital's key is its Wikidata item
ALTER TABLE "capital_visit" ADD CONSTRAINT "capital_visit_key" CHECK ("capitalKey" ~ '^Q[1-9][0-9]*$');
