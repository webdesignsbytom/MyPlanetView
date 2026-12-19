-- Card views for the travel offers: per offer, UTC day and placement, as the clicks are (19 Dec 2026)

-- CreateTable
CREATE TABLE "offer_view_daily" (
    "offerId" TEXT NOT NULL,
    "day" DATE NOT NULL,
    "placement" "OfferPlacement" NOT NULL,
    "count" INTEGER NOT NULL DEFAULT 0,

    CONSTRAINT "offer_view_daily_pkey" PRIMARY KEY ("offerId","day","placement")
);

-- CreateIndex
CREATE INDEX "offer_view_daily_day_idx" ON "offer_view_daily"("day");

-- AddForeignKey
ALTER TABLE "offer_view_daily" ADD CONSTRAINT "offer_view_daily_offerId_fkey" FOREIGN KEY ("offerId") REFERENCES "affiliate_offer"("id") ON DELETE CASCADE ON UPDATE CASCADE;

