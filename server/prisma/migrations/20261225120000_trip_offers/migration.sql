-- CreateEnum
CREATE TYPE "TripOfferStatus" AS ENUM ('PENDING', 'ACCEPTED', 'DECLINED');

-- AlterTable
ALTER TABLE "travel_copy_request" ALTER COLUMN "travellerId" DROP NOT NULL;

-- CreateTable
CREATE TABLE "trip_offer" (
    "id" TEXT NOT NULL,
    "tripId" TEXT NOT NULL,
    "offeredById" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "name" TEXT,
    "tokenHash" TEXT NOT NULL,
    "expiresAt" TIMESTAMP(3) NOT NULL,
    "status" "TripOfferStatus" NOT NULL DEFAULT 'PENDING',
    "acceptedById" TEXT,
    "copyId" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "decidedAt" TIMESTAMP(3),

    CONSTRAINT "trip_offer_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "trip_offer_tokenHash_key" ON "trip_offer"("tokenHash");

-- CreateIndex
CREATE UNIQUE INDEX "trip_offer_copyId_key" ON "trip_offer"("copyId");

-- CreateIndex
CREATE INDEX "trip_offer_tripId_status_idx" ON "trip_offer"("tripId", "status");

-- CreateIndex
CREATE INDEX "trip_offer_email_status_idx" ON "trip_offer"("email", "status");

-- CreateIndex
CREATE INDEX "trip_offer_offeredById_idx" ON "trip_offer"("offeredById");

-- CreateIndex
CREATE INDEX "trip_offer_acceptedById_idx" ON "trip_offer"("acceptedById");

-- AddForeignKey
ALTER TABLE "trip_offer" ADD CONSTRAINT "trip_offer_tripId_fkey" FOREIGN KEY ("tripId") REFERENCES "trip"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_offer" ADD CONSTRAINT "trip_offer_offeredById_fkey" FOREIGN KEY ("offeredById") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_offer" ADD CONSTRAINT "trip_offer_acceptedById_fkey" FOREIGN KEY ("acceptedById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_offer" ADD CONSTRAINT "trip_offer_copyId_fkey" FOREIGN KEY ("copyId") REFERENCES "travel_copy_request"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- CHECK: an offer's address is stored lower-cased, and the name it was sent to is short
ALTER TABLE "trip_offer" ADD CONSTRAINT "trip_offer_email_lower" CHECK ("email" = lower("email"));
ALTER TABLE "trip_offer" ADD CONSTRAINT "trip_offer_name_length" CHECK ("name" IS NULL OR char_length("name") BETWEEN 1 AND 60);
