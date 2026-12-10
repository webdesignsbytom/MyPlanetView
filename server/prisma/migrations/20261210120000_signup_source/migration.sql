-- How each account found us (docs/API.md "Where sign-ups come from"; 10 Dec 2026, job 3)
-- AlterTable
ALTER TABLE "profile" ADD COLUMN     "signupSource" VARCHAR(40);
