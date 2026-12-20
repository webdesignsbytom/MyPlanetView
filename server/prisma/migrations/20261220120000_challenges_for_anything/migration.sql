-- Challenges for almost anything (20 Dec 2026, docs/JOBS.md job 23, the user's wish: "youre
-- supposed to be able to set almost any challenge you want"): more measures counted from the
-- maps, all time (no dates), each person's own results and lists of things to do with a
-- photo as proof, kept standings and "since you last looked", and each person's final place
-- once settled (the win badges). The new enum values aren't used in this transaction.

ALTER TYPE "ChallengeMeasure" ADD VALUE 'WORLD_HERITAGE';
ALTER TYPE "ChallengeMeasure" ADD VALUE 'CAPITALS';
ALTER TYPE "ChallengeMeasure" ADD VALUE 'ONE_SHOTS';
ALTER TYPE "ChallengeMeasure" ADD VALUE 'BUCKET_LIST';
ALTER TYPE "ChallengeMeasure" ADD VALUE 'FLIGHTS';
ALTER TYPE "ChallengeMeasure" ADD VALUE 'DISTANCE';
ALTER TYPE "ChallengeMeasure" ADD VALUE 'DAYS_AWAY';
ALTER TYPE "ChallengeMeasure" ADD VALUE 'OWN_RESULTS';
ALTER TYPE "ChallengeMeasure" ADD VALUE 'CHECKLIST';

-- AlterTable
ALTER TABLE "friend_challenge" ADD COLUMN     "countedAt" TIMESTAMP(3),
ADD COLUMN     "oneShotList" TEXT,
ADD COLUMN     "photosOnly" BOOLEAN NOT NULL DEFAULT false,
ADD COLUMN     "resultName" TEXT,
ADD COLUMN     "settledAt" TIMESTAMP(3),
ALTER COLUMN "startsOn" DROP NOT NULL,
ALTER COLUMN "endsOn" DROP NOT NULL;

-- AlterTable
ALTER TABLE "friend_challenge_entry" ADD COLUMN     "count" INTEGER NOT NULL DEFAULT 0,
ADD COLUMN     "countedAt" TIMESTAMP(3),
ADD COLUMN     "provedCount" INTEGER NOT NULL DEFAULT 0,
ADD COLUMN     "rank" INTEGER,
ADD COLUMN     "reachedAt" TIMESTAMP(3),
ADD COLUMN     "resultSeenAt" TIMESTAMP(3),
ADD COLUMN     "seenAt" TIMESTAMP(3),
ADD COLUMN     "seenCounts" JSONB,
ADD COLUMN     "seenRank" INTEGER;

-- CreateTable
CREATE TABLE "friend_challenge_item" (
    "id" TEXT NOT NULL,
    "challengeId" TEXT NOT NULL,
    "title" TEXT NOT NULL,
    "position" INTEGER NOT NULL,
    "oneShotKey" TEXT,

    CONSTRAINT "friend_challenge_item_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "friend_challenge_proof" (
    "id" TEXT NOT NULL,
    "challengeId" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "photoId" TEXT NOT NULL,
    "itemId" TEXT,
    "amount" INTEGER,
    "note" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "friend_challenge_proof_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "friend_challenge_result" (
    "id" TEXT NOT NULL,
    "challengeId" TEXT,
    "userId" TEXT NOT NULL,
    "mapId" TEXT,
    "rank" INTEGER NOT NULL,
    "count" INTEGER NOT NULL,
    "memberCount" INTEGER NOT NULL,
    "medal" TEXT,
    "title" TEXT NOT NULL,
    "measure" "ChallengeMeasure" NOT NULL,
    "endedOn" DATE NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "friend_challenge_result_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE INDEX "friend_challenge_item_challengeId_position_idx" ON "friend_challenge_item"("challengeId", "position");

-- CreateIndex
CREATE INDEX "friend_challenge_proof_challengeId_createdAt_idx" ON "friend_challenge_proof"("challengeId", "createdAt");

-- CreateIndex
CREATE INDEX "friend_challenge_proof_userId_idx" ON "friend_challenge_proof"("userId");

-- CreateIndex
CREATE INDEX "friend_challenge_proof_photoId_idx" ON "friend_challenge_proof"("photoId");

-- CreateIndex
CREATE INDEX "friend_challenge_proof_itemId_idx" ON "friend_challenge_proof"("itemId");

-- CreateIndex
CREATE UNIQUE INDEX "friend_challenge_proof_challengeId_userId_itemId_key" ON "friend_challenge_proof"("challengeId", "userId", "itemId");

-- CreateIndex
CREATE INDEX "friend_challenge_result_userId_idx" ON "friend_challenge_result"("userId");

-- CreateIndex
CREATE INDEX "friend_challenge_result_mapId_idx" ON "friend_challenge_result"("mapId");

-- CreateIndex
CREATE UNIQUE INDEX "friend_challenge_result_challengeId_userId_key" ON "friend_challenge_result"("challengeId", "userId");

-- CreateIndex
CREATE INDEX "friend_challenge_settledAt_countedAt_idx" ON "friend_challenge"("settledAt", "countedAt");

-- AddForeignKey
ALTER TABLE "friend_challenge_item" ADD CONSTRAINT "friend_challenge_item_challengeId_fkey" FOREIGN KEY ("challengeId") REFERENCES "friend_challenge"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_proof" ADD CONSTRAINT "friend_challenge_proof_challengeId_fkey" FOREIGN KEY ("challengeId") REFERENCES "friend_challenge"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_proof" ADD CONSTRAINT "friend_challenge_proof_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_proof" ADD CONSTRAINT "friend_challenge_proof_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "photo"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_proof" ADD CONSTRAINT "friend_challenge_proof_itemId_fkey" FOREIGN KEY ("itemId") REFERENCES "friend_challenge_item"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_result" ADD CONSTRAINT "friend_challenge_result_challengeId_fkey" FOREIGN KEY ("challengeId") REFERENCES "friend_challenge"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_result" ADD CONSTRAINT "friend_challenge_result_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_result" ADD CONSTRAINT "friend_challenge_result_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- CHECKs Prisma can't express
-- Both days or neither (all time); the old dates_in_order CHECK lets two NULLs through
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_dates_both_or_neither" CHECK (("startsOn" IS NULL) = ("endsOn" IS NULL));
-- A distance target is in km, so up to a million (the code holds each measure to its own limit)
ALTER TABLE "friend_challenge" DROP CONSTRAINT "friend_challenge_target_range";
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_target_range" CHECK ("target" IS NULL OR "target" BETWEEN 1 AND 1000000);
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_result_name" CHECK ("resultName" IS NULL OR char_length("resultName") BETWEEN 1 AND 30);
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_one_shot_list" CHECK ("oneShotList" IS NULL OR "oneShotList" IN ('WILDLIFE', 'WONDERS', 'JOURNEYS'));
ALTER TABLE "friend_challenge_item" ADD CONSTRAINT "friend_challenge_item_title" CHECK (char_length("title") BETWEEN 1 AND 80);
-- A thing done or a result, never both
ALTER TABLE "friend_challenge_proof" ADD CONSTRAINT "friend_challenge_proof_shape" CHECK (
  ("itemId" IS NOT NULL AND "amount" IS NULL) OR ("itemId" IS NULL AND "amount" BETWEEN 1 AND 10000)
);
ALTER TABLE "friend_challenge_proof" ADD CONSTRAINT "friend_challenge_proof_note" CHECK ("note" IS NULL OR char_length("note") <= 200);
ALTER TABLE "friend_challenge_result" ADD CONSTRAINT "friend_challenge_result_medal" CHECK ("medal" IS NULL OR "medal" IN ('GOLD', 'SILVER', 'BRONZE'));
