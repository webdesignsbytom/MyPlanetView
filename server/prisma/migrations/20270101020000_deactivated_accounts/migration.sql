-- Deactivated accounts (docs/API.md "Deactivated accounts"; 1 Jan 2027, the user's choice): when an
-- account was deactivated. Signing in within 30 days brings it back; after that the daily clean-up
-- deletes it as "Delete my account" does.

-- AlterTable
ALTER TABLE "user" ADD COLUMN     "deactivatedAt" TIMESTAMP(3);

-- CreateIndex
CREATE INDEX "user_deactivatedAt_idx" ON "user"("deactivatedAt");
