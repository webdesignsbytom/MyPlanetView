-- Free trials take a card (7 Dec 2026, the user): a trial is a Stripe subscription in its
-- trial, so a trial row no longer points at a complimentary membership. Memberships given by
-- trials before this run to their end as they are.
-- DropForeignKey
ALTER TABLE "plan_trial" DROP CONSTRAINT "plan_trial_grantId_fkey";

-- DropIndex
DROP INDEX "plan_trial_grantId_key";

-- AlterTable
ALTER TABLE "plan_trial" DROP COLUMN "grantId";
