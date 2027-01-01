-- Where a daily job working through a long outside list stopped (the Mux clean-up's place in
-- Mux's list of videos; services/stream/videos.js)
-- CreateTable
CREATE TABLE "cron_cursor" (
    "job" TEXT NOT NULL,
    "cursor" TEXT,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "cron_cursor_pkey" PRIMARY KEY ("job")
);
