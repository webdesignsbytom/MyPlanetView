-- Special offers (17 Dec 2026, JOBS.md job 22; docs/API.md "Special offers"): one row for each
-- offer emailed to a free member who said yes to them.

-- CreateTable
CREATE TABLE "deal_offer" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "percentOff" INTEGER NOT NULL,
    "sentAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "endsAt" TIMESTAMP(3) NOT NULL,
    "takenAt" TIMESTAMP(3),
    "plan" "Plan",
    "subscriptionRef" TEXT,

    CONSTRAINT "deal_offer_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE INDEX "deal_offer_userId_sentAt_idx" ON "deal_offer"("userId", "sentAt" DESC);

-- AddForeignKey
ALTER TABLE "deal_offer" ADD CONSTRAINT "deal_offer_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- A discount between 1 and 99%, ending after it was sent, and a plan only once taken (a paid one),
-- with the subscription that took it
ALTER TABLE "deal_offer" ADD CONSTRAINT "deal_offer_shape" CHECK (
  "percentOff" BETWEEN 1 AND 99
  AND "endsAt" > "sentAt"
  AND ("takenAt" IS NULL) = ("plan" IS NULL)
  AND ("plan" IS NULL OR "plan" <> 'FREE')
  AND ("subscriptionRef" IS NULL OR "takenAt" IS NOT NULL)
);
