-- Prices in each visitor's currency (19 Dec 2026, JOBS.md job 5; docs/API.md "Prices in your
-- currency"): the currency a subscription is billed in, a friend's reward credit is in, and a
-- person sees prices in until they're billed. Lower case, as Stripe writes them.

-- AlterTable
ALTER TABLE "profile" ADD COLUMN     "currency" VARCHAR(3);

-- AlterTable
ALTER TABLE "subscription" ADD COLUMN     "currency" VARCHAR(3);

-- AlterTable
ALTER TABLE "referral_reward" ADD COLUMN     "currency" VARCHAR(3);

-- Everything before this was in pounds: the subscriptions Stripe has, their credits, and the
-- people already here
UPDATE "subscription" SET "currency" = 'gbp' WHERE "stripeSubscriptionId" IS NOT NULL;
UPDATE "referral_reward" SET "currency" = 'gbp' WHERE "kind" = 'CREDIT';
UPDATE "profile" SET "currency" = 'gbp';

-- Only our five currencies (utils/constants/plans.js CURRENCIES)
ALTER TABLE "subscription" ADD CONSTRAINT "subscription_currency"
  CHECK ("currency" IS NULL OR "currency" IN ('gbp', 'usd', 'eur', 'cad', 'aud'));
ALTER TABLE "referral_reward" ADD CONSTRAINT "referral_reward_currency"
  CHECK ("currency" IS NULL OR "currency" IN ('gbp', 'usd', 'eur', 'cad', 'aud'));
ALTER TABLE "profile" ADD CONSTRAINT "profile_currency"
  CHECK ("currency" IS NULL OR "currency" IN ('gbp', 'usd', 'eur', 'cad', 'aud'));
