-- AlterTable
ALTER TABLE "subscription_run" ADD COLUMN     "chargedAt" TIMESTAMP(3);

-- CreateTable
CREATE TABLE "plan_refund" (
    "id" TEXT NOT NULL,
    "userId" TEXT,
    "stripeSubscriptionId" TEXT NOT NULL,
    "cardHash" VARCHAR(64),
    "amount" INTEGER,
    "currency" VARCHAR(3),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "refundedAt" TIMESTAMP(3),

    CONSTRAINT "plan_refund_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "plan_refund_userId_key" ON "plan_refund"("userId");

-- CreateIndex
CREATE UNIQUE INDEX "plan_refund_stripeSubscriptionId_key" ON "plan_refund"("stripeSubscriptionId");

-- CreateIndex
CREATE INDEX "plan_refund_cardHash_idx" ON "plan_refund"("cardHash");

-- CreateIndex
CREATE INDEX "subscription_run_chargedAt_idx" ON "subscription_run"("chargedAt");

-- AddForeignKey
ALTER TABLE "plan_refund" ADD CONSTRAINT "plan_refund_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- A subscription's first payment: until now only paidAt (a paid plan) was kept
UPDATE "subscription_run" SET "chargedAt" = "paidAt" WHERE "paidAt" IS NOT NULL;

-- An amount and currency only once refunded
ALTER TABLE "plan_refund" ADD CONSTRAINT "plan_refund_shape" CHECK (
  ("refundedAt" IS NULL AND "amount" IS NULL AND "currency" IS NULL)
  OR ("refundedAt" IS NOT NULL AND "amount" >= 0 AND "currency" IS NOT NULL)
);
