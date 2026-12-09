-- Creator payouts (docs/API.md "Creator payouts"; job 6, 9 Dec 2026): the creator's own account
-- on a promo code, and one bounty per follower who pays (utils/creatorBounties.js)

-- AlterTable
ALTER TABLE "promo_code" ADD COLUMN     "creatorId" TEXT;

-- CreateTable
CREATE TABLE "creator_bounty" (
    "id" TEXT NOT NULL,
    "promoCodeId" TEXT NOT NULL,
    "followerId" TEXT,
    "plan" "Plan" NOT NULL,
    "monthlyPayments" INTEGER NOT NULL DEFAULT 0,
    "yearlyPayments" INTEGER NOT NULL DEFAULT 0,
    "invoiceIds" TEXT[] DEFAULT ARRAY[]::TEXT[],
    "paymentIntentIds" TEXT[] DEFAULT ARRAY[]::TEXT[],
    "cardFingerprint" TEXT,
    "lastPaymentAt" TIMESTAMP(3),
    "earnedAt" TIMESTAMP(3),
    "payableAt" TIMESTAMP(3),
    "amountCents" INTEGER,
    "currency" TEXT NOT NULL DEFAULT 'usd',
    "heldAt" TIMESTAMP(3),
    "holdReason" TEXT,
    "paidAt" TIMESTAMP(3),
    "paidNote" TEXT,
    "paidById" TEXT,
    "cancelledAt" TIMESTAMP(3),
    "cancelReason" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "creator_bounty_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "creator_bounty_followerId_key" ON "creator_bounty"("followerId");

-- CreateIndex
CREATE INDEX "creator_bounty_promoCodeId_createdAt_idx" ON "creator_bounty"("promoCodeId", "createdAt");

-- CreateIndex
CREATE INDEX "creator_bounty_paidById_idx" ON "creator_bounty"("paidById");

-- CreateIndex
CREATE INDEX "promo_code_creatorId_idx" ON "promo_code"("creatorId");

-- AddForeignKey
ALTER TABLE "promo_code" ADD CONSTRAINT "promo_code_creatorId_fkey" FOREIGN KEY ("creatorId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "creator_bounty" ADD CONSTRAINT "creator_bounty_promoCodeId_fkey" FOREIGN KEY ("promoCodeId") REFERENCES "promo_code"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "creator_bounty" ADD CONSTRAINT "creator_bounty_followerId_fkey" FOREIGN KEY ("followerId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "creator_bounty" ADD CONSTRAINT "creator_bounty_paidById_fkey" FOREIGN KEY ("paidById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- A bounty's shape: a paid plan; payments counted from 0; earned, payable and its amount together
-- (a positive amount); paid only once earned, and never both paid and cancelled; a reason with
-- every cancellation and hold
ALTER TABLE "creator_bounty" ADD CONSTRAINT "creator_bounty_shape" CHECK (
  "plan" IN ('REGULAR', 'PREMIUM')
  AND "monthlyPayments" >= 0 AND "yearlyPayments" >= 0
  AND ("earnedAt" IS NULL) = ("payableAt" IS NULL)
  AND ("earnedAt" IS NULL) = ("amountCents" IS NULL)
  AND ("amountCents" IS NULL OR "amountCents" > 0)
  AND ("paidAt" IS NULL OR "earnedAt" IS NOT NULL)
  AND ("paidAt" IS NULL OR "cancelledAt" IS NULL)
  AND ("cancelledAt" IS NULL) = ("cancelReason" IS NULL)
  AND ("heldAt" IS NULL OR "holdReason" IS NOT NULL)
);
