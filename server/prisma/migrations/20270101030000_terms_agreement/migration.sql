-- The sign-up form's terms box (utils/termsAgreement.js): when it was ticked, and the terms' version
ALTER TABLE "profile" ADD COLUMN     "termsAgreedAt" TIMESTAMP(3),
ADD COLUMN     "termsVersion" VARCHAR(20);
