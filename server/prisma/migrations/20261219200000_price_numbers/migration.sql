-- How free trials end, and each subscription's start, first payment and end (docs/JOBS.md job
-- 21; 19 Dec 2026, the user's wish: "Price numbers on the admin overview: members by plan, how
-- free trials end, and cancellations by month"; docs/API.md "Admin").

-- CreateEnum
CREATE TYPE "TrialOutcome" AS ENUM ('PAID', 'CANCELLED');

-- AlterTable
ALTER TABLE "plan_trial" ADD COLUMN     "endedAt" TIMESTAMP(3),
ADD COLUMN     "outcome" "TrialOutcome";

-- CreateTable
CREATE TABLE "subscription_run" (
    "id" TEXT NOT NULL,
    "userId" TEXT,
    "stripeSubscriptionId" TEXT NOT NULL,
    "plan" "Plan" NOT NULL DEFAULT 'FREE',
    "interval" "BillingInterval",
    "startedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "paidAt" TIMESTAMP(3),
    "endedAt" TIMESTAMP(3),
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "subscription_run_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "subscription_run_stripeSubscriptionId_key" ON "subscription_run"("stripeSubscriptionId");

-- CreateIndex
CREATE INDEX "subscription_run_userId_idx" ON "subscription_run"("userId");

-- CreateIndex
CREATE INDEX "subscription_run_paidAt_idx" ON "subscription_run"("paidAt");

-- AddForeignKey
ALTER TABLE "subscription_run" ADD CONSTRAINT "subscription_run_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- A trial's outcome comes with its day, never before the trial started
ALTER TABLE "plan_trial" ADD CONSTRAINT "plan_trial_ended"
  CHECK ((("endedAt" IS NULL) = ("outcome" IS NULL)) AND ("endedAt" IS NULL OR "endedAt" >= "startedAt"));

-- A subscription is paid for and ends after it starts
ALTER TABLE "subscription_run" ADD CONSTRAINT "subscription_run_order"
  CHECK (("paidAt" IS NULL OR "paidAt" >= "startedAt") AND ("endedAt" IS NULL OR "endedAt" >= "startedAt"));

-- The trials already over: ended on their own last day, paid when the account's subscription is
-- on that plan and paying now, else cancelled. The webhook writes the rest from now on.
UPDATE "plan_trial" t
SET "endedAt" = GREATEST(t."endsAt", t."startedAt"),
    "outcome" = CASE
      WHEN EXISTS (
        SELECT 1 FROM "subscription" s
        WHERE s."userId" = t."userId" AND s."plan" = t."plan" AND s."status" IN ('active', 'past_due')
      ) THEN 'PAID'::"TrialOutcome"
      ELSE 'CANCELLED'::"TrialOutcome"
    END
WHERE t."endsAt" <= CURRENT_TIMESTAMP;

-- Each subscription there already: started when its row was made, paid from then while it's
-- paying for a plan now, ended when its row last changed if it has ended (an ended one's plan
-- is no longer known, so it never counts as a member leaving)
INSERT INTO "subscription_run" ("id", "userId", "stripeSubscriptionId", "plan", "interval", "startedAt", "paidAt", "endedAt", "updatedAt")
SELECT
  gen_random_uuid()::text,
  s."userId",
  s."stripeSubscriptionId",
  s."plan",
  s."interval",
  s."createdAt",
  CASE WHEN s."plan" <> 'FREE' AND s."status" IN ('active', 'past_due') THEN s."createdAt" END,
  CASE WHEN s."status" IN ('canceled', 'unpaid', 'incomplete_expired') THEN GREATEST(s."updatedAt", s."createdAt") END,
  CURRENT_TIMESTAMP
FROM "subscription" s
WHERE s."stripeSubscriptionId" IS NOT NULL;
