-- Resend's webhook (docs/API.md "Bounces"): the address that bounced for good, and when
-- AlterTable
ALTER TABLE "user" ADD COLUMN     "bouncedEmail" TEXT,
ADD COLUMN     "bouncedEmailAt" TIMESTAMP(3);

-- A spam report turns special offers off too, kept as the answer's way (utils/offerEmails.js
-- OFFER_EMAILS_VIA): the consent record's CHECK gains it
ALTER TABLE "profile" DROP CONSTRAINT "profile_offer_emails_answer";
ALTER TABLE "profile" ADD CONSTRAINT "profile_offer_emails_answer" CHECK (
  ("offerEmailsAt" IS NULL) = ("offerEmailsVia" IS NULL)
  AND ("offerEmailsVia" IS NULL OR "offerEmailsVia" IN ('sign-up', 'account', 'unsubscribe', 'spam-report'))
);
