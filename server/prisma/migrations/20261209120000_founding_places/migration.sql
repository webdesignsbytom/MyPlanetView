-- The founding members' price for the first 500 (docs/API.md "Founding members' price"; job 14,
-- 9 Dec 2026): one place per account, counted under a lock (domain/foundingPlaces.js)

-- CreateTable
CREATE TABLE "founding_place" (
    "id" TEXT NOT NULL,
    "userId" TEXT,
    "subscriptionRef" TEXT,
    "claimedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "holdUntil" TIMESTAMP(3),
    "paidAt" TIMESTAMP(3),
    "endedAt" TIMESTAMP(3),

    CONSTRAINT "founding_place_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "founding_place_userId_key" ON "founding_place"("userId");

-- AddForeignKey
ALTER TABLE "founding_place" ADD CONSTRAINT "founding_place_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- Only a place paid for ends (its price gone, still counted); an unpaid one is given back
-- (deleted) instead
ALTER TABLE "founding_place" ADD CONSTRAINT "founding_place_ended_after_paid" CHECK ("endedAt" IS NULL OR "paidAt" IS NOT NULL);
