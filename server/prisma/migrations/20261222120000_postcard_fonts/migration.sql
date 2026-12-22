-- AlterTable
ALTER TABLE "postcard" ADD COLUMN     "frontFont" TEXT NOT NULL DEFAULT 'block',
ADD COLUMN     "messageFont" TEXT NOT NULL DEFAULT 'script',
ADD COLUMN     "frontLines" TEXT[] DEFAULT ARRAY[]::TEXT[];
