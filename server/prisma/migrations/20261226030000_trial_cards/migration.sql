-- CreateTable
CREATE TABLE "trial_card" (
    "stripeSubscriptionId" TEXT NOT NULL,
    "userId" TEXT,
    "cardHash" VARCHAR(64) NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "refusedAt" TIMESTAMP(3),

    CONSTRAINT "trial_card_pkey" PRIMARY KEY ("stripeSubscriptionId")
);

-- CreateIndex
CREATE INDEX "trial_card_cardHash_idx" ON "trial_card"("cardHash");

-- CreateIndex
CREATE INDEX "trial_card_userId_createdAt_idx" ON "trial_card"("userId", "createdAt" DESC);

-- AddForeignKey
ALTER TABLE "trial_card" ADD CONSTRAINT "trial_card_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- A SHA-256 of the card's fingerprint, in hex: never the fingerprint itself
ALTER TABLE "trial_card" ADD CONSTRAINT "trial_card_hash" CHECK ("cardHash" ~ '^[0-9a-f]{64}$');
