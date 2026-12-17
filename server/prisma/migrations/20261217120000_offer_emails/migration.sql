-- Special offers emails (17 Dec 2026, docs/API.md "Emails"): off unless the person says yes,
-- with when and where they last answered (the consent record; utils/offerEmails.js).

-- AlterTable
ALTER TABLE "profile" ADD COLUMN     "offerEmails" BOOLEAN NOT NULL DEFAULT false,
ADD COLUMN     "offerEmailsAt" TIMESTAMP(3),
ADD COLUMN     "offerEmailsVia" VARCHAR(20);

-- An answer has both its time and its way, from the ways the code knows
ALTER TABLE "profile" ADD CONSTRAINT "profile_offer_emails_answer" CHECK (
  ("offerEmailsAt" IS NULL) = ("offerEmailsVia" IS NULL)
  AND ("offerEmailsVia" IS NULL OR "offerEmailsVia" IN ('sign-up', 'account', 'unsubscribe'))
);
