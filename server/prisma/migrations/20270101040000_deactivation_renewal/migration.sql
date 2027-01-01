-- A deactivated account's plan doesn't renew (services/billing/deactivationRenewal.js; 1 Jan 2027,
-- the user's choice): true while the deactivation has the renewal stopped, so the account coming
-- back turns it on again, never a member's own cancel
-- AlterTable
ALTER TABLE "subscription" ADD COLUMN     "stoppedByDeactivation" BOOLEAN NOT NULL DEFAULT false;

-- CreateIndex
CREATE INDEX "subscription_stoppedByDeactivation_idx" ON "subscription"("stoppedByDeactivation");
