-- An account's role as an enum (25 Dec 2026, the user's wish), in place of TEXT with the
-- "user_role_known" CHECK. Written by hand: Prisma's own diff drops the column and adds it
-- again, which would set every account, the owner's too, back to USER. This converts each
-- row as it is (the CHECK kept them to these three, so every one converts).

-- CreateEnum
CREATE TYPE "Role" AS ENUM ('USER', 'ADMIN', 'DEVELOPER');

-- AlterTable: the enum does the CHECK's work
ALTER TABLE "user" DROP CONSTRAINT IF EXISTS "user_role_known";
ALTER TABLE "user" ALTER COLUMN "role" DROP DEFAULT;
ALTER TABLE "user" ALTER COLUMN "role" TYPE "Role" USING ("role"::"Role");
ALTER TABLE "user" ALTER COLUMN "role" SET DEFAULT 'USER';
