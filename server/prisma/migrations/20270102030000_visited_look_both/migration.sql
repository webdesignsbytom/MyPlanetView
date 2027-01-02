-- A new map shows the places been to with a colour and a badge (2 Jan 2027, the user's wish; it
-- was the badge). Maps made before keep the look they have.
-- AlterTable
ALTER TABLE "travel_map" ALTER COLUMN "visitedLook" SET DEFAULT 'BOTH';
