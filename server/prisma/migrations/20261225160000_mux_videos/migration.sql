-- Videos move from Cloudflare Stream to Mux (docs/API.md "Videos"): a video keeps its Mux
-- video (asset) id in "streamUid" and the signed playback id its links use here.

-- AlterTable
ALTER TABLE "photo" ADD COLUMN "streamPlaybackId" TEXT;

-- CHECK: a video has all of these, a photo none. No video rows exist yet (Cloudflare Stream
-- never had its keys), so nothing is deleted here: one that did exist would stop this
-- migration with the CHECK's error rather than go unnoticed
ALTER TABLE "photo" DROP CONSTRAINT "photo_video_stream";
ALTER TABLE "photo" ADD CONSTRAINT "photo_video_stream" CHECK (
  ("kind" = 'VIDEO') = ("streamUid" IS NOT NULL)
  AND ("streamUid" IS NULL) = ("streamPlaybackId" IS NULL)
  AND ("streamUid" IS NULL) = ("videoState" IS NULL)
  AND ("streamUid" IS NULL) = ("videoBytes" IS NULL)
);
