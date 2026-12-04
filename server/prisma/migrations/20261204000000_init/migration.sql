-- The whole schema in one migration (4 Dec 2026, the owner's choice, for the live database on
-- french-toast-01): the 43 migrations from 20261117000000_init to 20261203140000_plan_grant_extra_maps, joined in
-- order and otherwise unchanged, each under its old name below. The one change: the enum values
-- 'REGION' (PlaceKind) and 'CO_OWNER' (ShareRole), once added by ALTER TYPE ... ADD VALUE, are in
-- their CREATE TYPE, at the end of the list where ADD VALUE put them, because Postgres can't use an
-- enum value added in the same transaction. Checked on a scratch Postgres 18.6 to build exactly the
-- same tables, types, constraints, indexes and rows as the 43 old migrations.

-- ===================================================================================
-- 20261117000000_init
-- ===================================================================================

-- The whole schema in one migration (17 Nov 2026: the nineteen before it squashed into
-- this one, the user's wish, for a fresh start). Made with `prisma migrate diff --from-empty
-- --to-schema prisma/schema.prisma --script`; the CHECK constraints at the end are added by
-- hand (Prisma can't express them, and leaves them alone on later diffs). Each mirrors a rule
-- the code already enforces. Reference data (countries, the UK's nations, landmarks) comes
-- from the seed or `npm run db:reference`, never from a migration.

-- CreateSchema
CREATE SCHEMA IF NOT EXISTS "public";

-- CreateEnum
CREATE TYPE "Continent" AS ENUM ('AFRICA', 'ANTARCTICA', 'ASIA', 'EUROPE', 'NORTH_AMERICA', 'OCEANIA', 'SOUTH_AMERICA');

-- CreateEnum
CREATE TYPE "PlaceKind" AS ENUM ('COUNTRY', 'SPECIAL', 'NATION', 'REGION');

-- CreateEnum
CREATE TYPE "ShareRole" AS ENUM ('VIEWER', 'EDITOR', 'CO_OWNER');

-- CreateEnum
CREATE TYPE "LinkAccess" AS ENUM ('RESTRICTED', 'ANYONE_WITH_LINK');

-- CreateEnum
CREATE TYPE "TravelGroupType" AS ENUM ('SOLO', 'COUPLE', 'FAMILY');

-- CreateEnum
CREATE TYPE "VisitStatus" AS ENUM ('VISITED', 'LIVED', 'WANT_TO_GO');

-- CreateEnum
CREATE TYPE "VisitSource" AS ENUM ('MANUAL', 'PHOTO', 'TRIP');

-- CreateEnum
CREATE TYPE "TripStatus" AS ENUM ('PLANNED', 'ACTIVE', 'COMPLETED');

-- CreateEnum
CREATE TYPE "PhotoKind" AS ENUM ('PHOTO', 'VIDEO');

-- CreateEnum
CREATE TYPE "VideoState" AS ENUM ('PROCESSING', 'READY', 'FAILED');

-- CreateEnum
CREATE TYPE "PhotoSize" AS ENUM ('THUMB', 'DISPLAY', 'ORIGINAL', 'PRINT');

-- CreateEnum
CREATE TYPE "MatchSource" AS ENUM ('GPS', 'MANUAL');

-- CreateEnum
CREATE TYPE "DatePrecision" AS ENUM ('DAY', 'MONTH', 'YEAR');

-- CreateEnum
CREATE TYPE "MediaKind" AS ENUM ('IMAGE', 'VIDEO', 'FILE');

-- CreateEnum
CREATE TYPE "MediaVisibility" AS ENUM ('PUBLIC', 'PRIVATE');

-- CreateEnum
CREATE TYPE "ChallengeMeasure" AS ENUM ('NEW_COUNTRIES', 'COUNTRIES', 'LANDMARKS', 'THEME_PHOTOS');

-- CreateEnum
CREATE TYPE "GoalKind" AS ENUM ('COUNTRY_COUNT', 'COUNTRY_LIST', 'REGION', 'LANDMARK_COUNT');

-- CreateEnum
CREATE TYPE "OfferKind" AS ENUM ('HOTEL', 'TOUR', 'FLIGHT', 'ESIM', 'INSURANCE', 'LUGGAGE', 'CAR_HIRE', 'OTHER', 'PRINTS');

-- CreateEnum
CREATE TYPE "OfferPlacement" AS ENUM ('GALLERY', 'SLIDESHOW', 'COUNTRY_PAGE', 'TRAVEL_DESK', 'PRINT');

-- CreateEnum
CREATE TYPE "Plan" AS ENUM ('FREE', 'REGULAR', 'PREMIUM');

-- CreateEnum
CREATE TYPE "BillingInterval" AS ENUM ('MONTH', 'YEAR');

-- CreateEnum
CREATE TYPE "AppEventLevel" AS ENUM ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL');

-- CreateEnum
CREATE TYPE "AppEventStatus" AS ENUM ('OPEN', 'ACKNOWLEDGED', 'RESOLVED', 'IGNORED');

-- CreateTable
CREATE TABLE "user" (
    "id" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "emailVerified" BOOLEAN NOT NULL DEFAULT false,
    "image" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,
    "role" TEXT NOT NULL DEFAULT 'USER',
    "isActive" BOOLEAN NOT NULL DEFAULT true,

    CONSTRAINT "user_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "session" (
    "id" TEXT NOT NULL,
    "expiresAt" TIMESTAMP(3) NOT NULL,
    "token" TEXT NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,
    "ipAddress" TEXT,
    "userAgent" TEXT,
    "userId" TEXT NOT NULL,

    CONSTRAINT "session_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "account" (
    "id" TEXT NOT NULL,
    "accountId" TEXT NOT NULL,
    "providerId" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "accessToken" TEXT,
    "refreshToken" TEXT,
    "idToken" TEXT,
    "accessTokenExpiresAt" TIMESTAMP(3),
    "refreshTokenExpiresAt" TIMESTAMP(3),
    "scope" TEXT,
    "password" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "account_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "verification" (
    "id" TEXT NOT NULL,
    "identifier" TEXT NOT NULL,
    "value" TEXT NOT NULL,
    "expiresAt" TIMESTAMP(3) NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "verification_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "profile" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "username" TEXT,
    "homeCountryCode" CHAR(2),
    "mapSettings" JSONB,
    "leavingPlan" JSONB,
    "leavingPlanAt" TIMESTAMP(3),
    "promoCodeId" TEXT,
    "promoTrialUsedAt" TIMESTAMP(3),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "profile_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "country" (
    "code" CHAR(2) NOT NULL,
    "name" TEXT NOT NULL,
    "slug" TEXT NOT NULL,
    "kind" "PlaceKind" NOT NULL DEFAULT 'COUNTRY',
    "continent" "Continent",
    "pinX" DOUBLE PRECISION,
    "pinY" DOUBLE PRECISION,

    CONSTRAINT "country_pkey" PRIMARY KEY ("code")
);

-- CreateTable
CREATE TABLE "landmark" (
    "id" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "slug" TEXT NOT NULL,
    "description" TEXT,
    "wikidataId" TEXT NOT NULL,
    "countryCode" CHAR(2) NOT NULL,
    "latitude" DOUBLE PRECISION NOT NULL,
    "longitude" DOUBLE PRECISION NOT NULL,
    "matchRadiusM" INTEGER NOT NULL DEFAULT 500,
    "pinX" DOUBLE PRECISION,
    "pinY" DOUBLE PRECISION,
    "isUnesco" BOOLEAN NOT NULL DEFAULT false,

    CONSTRAINT "landmark_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "travel_map" (
    "id" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "groupType" "TravelGroupType" NOT NULL DEFAULT 'SOLO',
    "isDefault" BOOLEAN NOT NULL DEFAULT false,
    "ownerId" TEXT NOT NULL,
    "defaultForOwnerId" TEXT,
    "linkAccess" "LinkAccess" NOT NULL DEFAULT 'RESTRICTED',
    "shareCode" TEXT NOT NULL,
    "graceUntil" TIMESTAMP(3),
    "splitUk" BOOLEAN NOT NULL DEFAULT false,
    "ukNationVisits" JSONB,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "travel_map_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "traveller" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "position" INTEGER NOT NULL DEFAULT 0,
    "userId" TEXT,
    "birthCountryCode" CHAR(2),
    "favouriteCountryCode" CHAR(2),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "traveller_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "map_member" (
    "mapId" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "role" "ShareRole" NOT NULL DEFAULT 'VIEWER',
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "map_member_pkey" PRIMARY KEY ("mapId","userId")
);

-- CreateTable
CREATE TABLE "share_invite" (
    "id" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "role" "ShareRole" NOT NULL DEFAULT 'VIEWER',
    "mapId" TEXT,
    "tripId" TEXT,
    "invitedById" TEXT NOT NULL,
    "tokenHash" TEXT NOT NULL,
    "expiresAt" TIMESTAMP(3) NOT NULL,
    "acceptedAt" TIMESTAMP(3),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "share_invite_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "country_visit" (
    "mapId" TEXT NOT NULL,
    "countryCode" CHAR(2) NOT NULL,
    "status" "VisitStatus" NOT NULL DEFAULT 'VISITED',
    "source" "VisitSource" NOT NULL DEFAULT 'MANUAL',
    "firstVisitedOn" DATE,
    "notes" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "country_visit_pkey" PRIMARY KEY ("mapId","countryCode")
);

-- CreateTable
CREATE TABLE "trip" (
    "id" TEXT NOT NULL,
    "title" TEXT NOT NULL,
    "description" TEXT,
    "status" "TripStatus" NOT NULL DEFAULT 'PLANNED',
    "startDate" DATE,
    "endDate" DATE,
    "mapId" TEXT NOT NULL,
    "createdById" TEXT,
    "coverPhotoId" TEXT,
    "linkAccess" "LinkAccess" NOT NULL DEFAULT 'RESTRICTED',
    "shareCode" TEXT NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "trip_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "trip_member" (
    "tripId" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "role" "ShareRole" NOT NULL DEFAULT 'VIEWER',
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "trip_member_pkey" PRIMARY KEY ("tripId","userId")
);

-- CreateTable
CREATE TABLE "trip_map" (
    "tripId" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "addedById" TEXT,
    "addedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "trip_map_pkey" PRIMARY KEY ("tripId","mapId")
);

-- CreateTable
CREATE TABLE "trip_traveller" (
    "tripId" TEXT NOT NULL,
    "travellerId" TEXT NOT NULL,

    CONSTRAINT "trip_traveller_pkey" PRIMARY KEY ("tripId","travellerId")
);

-- CreateTable
CREATE TABLE "trip_stop" (
    "id" TEXT NOT NULL,
    "tripId" TEXT NOT NULL,
    "position" INTEGER NOT NULL,
    "countryCode" CHAR(2) NOT NULL,
    "ukNation" CHAR(2),
    "landmarkId" TEXT,
    "placeName" TEXT,
    "arriveOn" DATE,
    "leaveOn" DATE,
    "notes" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "trip_stop_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "photo" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "uploaderId" TEXT NOT NULL,
    "tripId" TEXT,
    "countryCode" CHAR(2),
    "ukNation" CHAR(2),
    "caption" TEXT,
    "takenAt" TIMESTAMP(3),
    "latitude" DOUBLE PRECISION,
    "longitude" DOUBLE PRECISION,
    "kind" "PhotoKind" NOT NULL DEFAULT 'PHOTO',
    "durationS" INTEGER,
    "streamUid" TEXT,
    "videoState" "VideoState",
    "videoBytes" INTEGER,
    "shotAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "width" INTEGER NOT NULL,
    "height" INTEGER NOT NULL,
    "hidden" BOOLEAN NOT NULL DEFAULT false,
    "countryPosition" DOUBLE PRECISION NOT NULL DEFAULT 0,
    "tripPosition" DOUBLE PRECISION NOT NULL DEFAULT 0,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "photo_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "photo_variant" (
    "photoId" TEXT NOT NULL,
    "size" "PhotoSize" NOT NULL,
    "mediaId" TEXT NOT NULL,
    "width" INTEGER NOT NULL,
    "height" INTEGER NOT NULL,

    CONSTRAINT "photo_variant_pkey" PRIMARY KEY ("photoId","size")
);

-- CreateTable
CREATE TABLE "photo_landmark" (
    "photoId" TEXT NOT NULL,
    "landmarkId" TEXT NOT NULL,
    "source" "MatchSource" NOT NULL,
    "distanceM" INTEGER,
    "confirmed" BOOLEAN NOT NULL DEFAULT false,
    "confirmedAt" TIMESTAMP(3),
    "mapId" TEXT NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "photo_landmark_pkey" PRIMARY KEY ("photoId","landmarkId")
);

-- CreateTable
CREATE TABLE "moment" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "kind" TEXT NOT NULL,
    "title" TEXT NOT NULL,
    "text" TEXT,
    "happenedOn" DATE,
    "datePrecision" "DatePrecision",
    "countryCode" CHAR(2) NOT NULL,
    "ukNation" CHAR(2),
    "landmarkId" TEXT,
    "placeName" TEXT,
    "latitude" DOUBLE PRECISION,
    "longitude" DOUBLE PRECISION,
    "spotShared" BOOLEAN NOT NULL DEFAULT false,
    "tripId" TEXT,
    "hidden" BOOLEAN NOT NULL DEFAULT false,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "moment_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "moment_traveller" (
    "momentId" TEXT NOT NULL,
    "travellerId" TEXT NOT NULL,

    CONSTRAINT "moment_traveller_pkey" PRIMARY KEY ("momentId","travellerId")
);

-- CreateTable
CREATE TABLE "moment_photo" (
    "momentId" TEXT NOT NULL,
    "photoId" TEXT NOT NULL,
    "position" INTEGER NOT NULL DEFAULT 0,

    CONSTRAINT "moment_photo_pkey" PRIMARY KEY ("momentId","photoId")
);

-- CreateTable
CREATE TABLE "media_item" (
    "id" TEXT NOT NULL,
    "key" TEXT NOT NULL,
    "resource" TEXT NOT NULL,
    "kind" "MediaKind" NOT NULL,
    "visibility" "MediaVisibility" NOT NULL,
    "contentType" TEXT NOT NULL,
    "bytes" INTEGER,
    "originalFilename" TEXT,
    "ownerId" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "media_item_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "avatar_media_item" (
    "userId" TEXT NOT NULL,
    "mediaId" TEXT NOT NULL,
    "alt" TEXT,
    "focalX" DOUBLE PRECISION,
    "focalY" DOUBLE PRECISION,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "avatar_media_item_pkey" PRIMARY KEY ("userId")
);

-- CreateTable
CREATE TABLE "contact_form" (
    "id" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "message" TEXT NOT NULL,
    "imageKey" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "contact_form_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "landmark_cover" (
    "mapId" TEXT NOT NULL,
    "landmarkId" TEXT NOT NULL,
    "photoId" TEXT NOT NULL,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "landmark_cover_pkey" PRIMARY KEY ("mapId","landmarkId")
);

-- CreateTable
CREATE TABLE "photo_theme" (
    "id" TEXT NOT NULL,
    "month" DATE NOT NULL,
    "title" TEXT NOT NULL,
    "blurb" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "photo_theme_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "photo_theme_entry" (
    "themeId" TEXT NOT NULL,
    "photoId" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "enteredById" TEXT,
    "enteredAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "photo_theme_entry_pkey" PRIMARY KEY ("themeId","photoId")
);

-- CreateTable
CREATE TABLE "friend_challenge" (
    "id" TEXT NOT NULL,
    "title" TEXT NOT NULL,
    "measure" "ChallengeMeasure" NOT NULL,
    "startsOn" DATE NOT NULL,
    "endsOn" DATE NOT NULL,
    "target" INTEGER,
    "joinCode" TEXT NOT NULL,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "friend_challenge_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "friend_challenge_entry" (
    "challengeId" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "mapId" TEXT,
    "joinedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "friend_challenge_entry_pkey" PRIMARY KEY ("challengeId","userId")
);

-- CreateTable
CREATE TABLE "badge_award" (
    "mapId" TEXT NOT NULL,
    "badgeKey" TEXT NOT NULL,
    "earnedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "badge_award_pkey" PRIMARY KEY ("mapId","badgeKey")
);

-- CreateTable
CREATE TABLE "goal" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "kind" "GoalKind" NOT NULL,
    "title" TEXT,
    "target" INTEGER,
    "countryCodes" TEXT[],
    "region" TEXT,
    "deadline" DATE,
    "achievedAt" TIMESTAMP(3),
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "goal_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "promo_code" (
    "id" TEXT NOT NULL,
    "code" TEXT NOT NULL,
    "label" TEXT NOT NULL,
    "active" BOOLEAN NOT NULL DEFAULT true,
    "maxUses" INTEGER,
    "endsAt" TIMESTAMP(3),
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "promo_code_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "affiliate_offer" (
    "id" TEXT NOT NULL,
    "key" TEXT NOT NULL,
    "partner" TEXT NOT NULL,
    "kind" "OfferKind" NOT NULL,
    "title" TEXT NOT NULL,
    "blurb" TEXT,
    "countryCode" CHAR(2),
    "placements" "OfferPlacement"[],
    "url" TEXT NOT NULL,
    "imageKey" TEXT,
    "weight" INTEGER NOT NULL DEFAULT 1,
    "active" BOOLEAN NOT NULL DEFAULT true,
    "startsAt" TIMESTAMP(3),
    "endsAt" TIMESTAMP(3),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "affiliate_offer_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "offer_click_daily" (
    "offerId" TEXT NOT NULL,
    "day" DATE NOT NULL,
    "placement" "OfferPlacement" NOT NULL,
    "count" INTEGER NOT NULL DEFAULT 0,

    CONSTRAINT "offer_click_daily_pkey" PRIMARY KEY ("offerId","day","placement")
);

-- CreateTable
CREATE TABLE "subscription" (
    "userId" TEXT NOT NULL,
    "stripeCustomerId" TEXT NOT NULL,
    "stripeSubscriptionId" TEXT,
    "plan" "Plan" NOT NULL DEFAULT 'FREE',
    "interval" "BillingInterval",
    "status" TEXT,
    "extraMaps" INTEGER NOT NULL DEFAULT 0,
    "currentPeriodEnd" TIMESTAMP(3),
    "cancelAtPeriodEnd" BOOLEAN NOT NULL DEFAULT false,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "subscription_pkey" PRIMARY KEY ("userId")
);

-- CreateTable
CREATE TABLE "plan_grant" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "plan" "Plan" NOT NULL,
    "startsAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "endsAt" TIMESTAMP(3) NOT NULL,
    "reason" TEXT,
    "grantedById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "plan_grant_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "stripe_event" (
    "id" TEXT NOT NULL,
    "type" TEXT NOT NULL,
    "processedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "stripe_event_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "rate_limit" (
    "key" TEXT NOT NULL,
    "count" INTEGER NOT NULL DEFAULT 0,
    "resetAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "rate_limit_pkey" PRIMARY KEY ("key")
);

-- CreateTable
CREATE TABLE "auth_rate_limit" (
    "id" TEXT NOT NULL,
    "key" TEXT NOT NULL,
    "count" INTEGER NOT NULL,
    "lastRequest" BIGINT NOT NULL,

    CONSTRAINT "auth_rate_limit_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "app_event" (
    "id" TEXT NOT NULL,
    "level" "AppEventLevel" NOT NULL DEFAULT 'INFO',
    "status" "AppEventStatus" NOT NULL DEFAULT 'OPEN',
    "important" BOOLEAN NOT NULL DEFAULT false,
    "domain" TEXT NOT NULL,
    "action" TEXT NOT NULL,
    "message" TEXT NOT NULL,
    "statusCode" INTEGER,
    "path" TEXT,
    "method" TEXT,
    "stack" TEXT,
    "requestId" TEXT,
    "metadata" JSONB,
    "actorId" TEXT,
    "targetId" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "app_event_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "user_email_key" ON "user"("email");

-- CreateIndex
CREATE INDEX "session_userId_idx" ON "session"("userId");

-- CreateIndex
CREATE UNIQUE INDEX "session_token_key" ON "session"("token");

-- CreateIndex
CREATE INDEX "account_userId_idx" ON "account"("userId");

-- CreateIndex
CREATE INDEX "verification_identifier_idx" ON "verification"("identifier");

-- CreateIndex
CREATE UNIQUE INDEX "profile_userId_key" ON "profile"("userId");

-- CreateIndex
CREATE UNIQUE INDEX "profile_username_key" ON "profile"("username");

-- CreateIndex
CREATE INDEX "profile_promoCodeId_idx" ON "profile"("promoCodeId");

-- CreateIndex
CREATE UNIQUE INDEX "country_name_key" ON "country"("name");

-- CreateIndex
CREATE UNIQUE INDEX "country_slug_key" ON "country"("slug");

-- CreateIndex
CREATE UNIQUE INDEX "landmark_slug_key" ON "landmark"("slug");

-- CreateIndex
CREATE UNIQUE INDEX "landmark_wikidataId_key" ON "landmark"("wikidataId");

-- CreateIndex
CREATE INDEX "landmark_countryCode_idx" ON "landmark"("countryCode");

-- CreateIndex
CREATE INDEX "landmark_latitude_longitude_idx" ON "landmark"("latitude", "longitude");

-- CreateIndex
CREATE UNIQUE INDEX "travel_map_defaultForOwnerId_key" ON "travel_map"("defaultForOwnerId");

-- CreateIndex
CREATE UNIQUE INDEX "travel_map_shareCode_key" ON "travel_map"("shareCode");

-- CreateIndex
CREATE INDEX "travel_map_ownerId_idx" ON "travel_map"("ownerId");

-- CreateIndex
CREATE INDEX "traveller_mapId_position_idx" ON "traveller"("mapId", "position");

-- CreateIndex
CREATE INDEX "traveller_userId_idx" ON "traveller"("userId");

-- CreateIndex
CREATE UNIQUE INDEX "traveller_mapId_userId_key" ON "traveller"("mapId", "userId");

-- CreateIndex
CREATE INDEX "map_member_userId_idx" ON "map_member"("userId");

-- CreateIndex
CREATE UNIQUE INDEX "share_invite_tokenHash_key" ON "share_invite"("tokenHash");

-- CreateIndex
CREATE INDEX "share_invite_email_idx" ON "share_invite"("email");

-- CreateIndex
CREATE INDEX "share_invite_mapId_idx" ON "share_invite"("mapId");

-- CreateIndex
CREATE INDEX "share_invite_tripId_idx" ON "share_invite"("tripId");

-- CreateIndex
CREATE INDEX "share_invite_invitedById_idx" ON "share_invite"("invitedById");

-- CreateIndex
CREATE UNIQUE INDEX "trip_shareCode_key" ON "trip"("shareCode");

-- CreateIndex
CREATE INDEX "trip_mapId_startDate_idx" ON "trip"("mapId", "startDate");

-- CreateIndex
CREATE INDEX "trip_coverPhotoId_idx" ON "trip"("coverPhotoId");

-- CreateIndex
CREATE INDEX "trip_createdById_idx" ON "trip"("createdById");

-- CreateIndex
CREATE INDEX "trip_member_userId_idx" ON "trip_member"("userId");

-- CreateIndex
CREATE INDEX "trip_map_mapId_idx" ON "trip_map"("mapId");

-- CreateIndex
CREATE INDEX "trip_map_addedById_idx" ON "trip_map"("addedById");

-- CreateIndex
CREATE INDEX "trip_traveller_travellerId_idx" ON "trip_traveller"("travellerId");

-- CreateIndex
CREATE INDEX "trip_stop_tripId_position_idx" ON "trip_stop"("tripId", "position");

-- CreateIndex
CREATE UNIQUE INDEX "photo_streamUid_key" ON "photo"("streamUid");

-- CreateIndex
CREATE INDEX "photo_mapId_createdAt_id_idx" ON "photo"("mapId", "createdAt" DESC, "id" DESC);

-- CreateIndex
CREATE INDEX "photo_tripId_tripPosition_id_idx" ON "photo"("tripId", "tripPosition", "id");

-- CreateIndex
CREATE INDEX "photo_mapId_countryCode_countryPosition_id_idx" ON "photo"("mapId", "countryCode", "countryPosition", "id");

-- CreateIndex
CREATE INDEX "photo_mapId_shotAt_id_idx" ON "photo"("mapId", "shotAt", "id");

-- CreateIndex
CREATE INDEX "photo_uploaderId_idx" ON "photo"("uploaderId");

-- CreateIndex
CREATE UNIQUE INDEX "photo_variant_mediaId_key" ON "photo_variant"("mediaId");

-- CreateIndex
CREATE INDEX "photo_landmark_landmarkId_idx" ON "photo_landmark"("landmarkId");

-- CreateIndex
CREATE INDEX "photo_landmark_mapId_landmarkId_idx" ON "photo_landmark"("mapId", "landmarkId");

-- CreateIndex
CREATE INDEX "moment_mapId_happenedOn_idx" ON "moment"("mapId", "happenedOn");

-- CreateIndex
CREATE INDEX "moment_mapId_countryCode_happenedOn_idx" ON "moment"("mapId", "countryCode", "happenedOn");

-- CreateIndex
CREATE INDEX "moment_tripId_idx" ON "moment"("tripId");

-- CreateIndex
CREATE INDEX "moment_landmarkId_idx" ON "moment"("landmarkId");

-- CreateIndex
CREATE INDEX "moment_createdById_idx" ON "moment"("createdById");

-- CreateIndex
CREATE INDEX "moment_traveller_travellerId_idx" ON "moment_traveller"("travellerId");

-- CreateIndex
CREATE INDEX "moment_photo_photoId_idx" ON "moment_photo"("photoId");

-- CreateIndex
CREATE UNIQUE INDEX "media_item_key_key" ON "media_item"("key");

-- CreateIndex
CREATE INDEX "media_item_resource_idx" ON "media_item"("resource");

-- CreateIndex
CREATE INDEX "media_item_ownerId_createdAt_idx" ON "media_item"("ownerId", "createdAt");

-- CreateIndex
CREATE UNIQUE INDEX "avatar_media_item_mediaId_key" ON "avatar_media_item"("mediaId");

-- CreateIndex
CREATE INDEX "contact_form_createdAt_idx" ON "contact_form"("createdAt");

-- CreateIndex
CREATE INDEX "contact_form_imageKey_idx" ON "contact_form"("imageKey");

-- CreateIndex
CREATE INDEX "landmark_cover_photoId_landmarkId_idx" ON "landmark_cover"("photoId", "landmarkId");

-- CreateIndex
CREATE INDEX "landmark_cover_landmarkId_idx" ON "landmark_cover"("landmarkId");

-- CreateIndex
CREATE UNIQUE INDEX "photo_theme_month_key" ON "photo_theme"("month");

-- CreateIndex
CREATE INDEX "photo_theme_entry_mapId_themeId_enteredAt_photoId_idx" ON "photo_theme_entry"("mapId", "themeId", "enteredAt" DESC, "photoId" DESC);

-- CreateIndex
CREATE INDEX "photo_theme_entry_photoId_idx" ON "photo_theme_entry"("photoId");

-- CreateIndex
CREATE INDEX "photo_theme_entry_enteredById_idx" ON "photo_theme_entry"("enteredById");

-- CreateIndex
CREATE UNIQUE INDEX "friend_challenge_joinCode_key" ON "friend_challenge"("joinCode");

-- CreateIndex
CREATE INDEX "friend_challenge_createdById_idx" ON "friend_challenge"("createdById");

-- CreateIndex
CREATE INDEX "friend_challenge_entry_userId_idx" ON "friend_challenge_entry"("userId");

-- CreateIndex
CREATE INDEX "friend_challenge_entry_mapId_idx" ON "friend_challenge_entry"("mapId");

-- CreateIndex
CREATE INDEX "goal_mapId_createdAt_idx" ON "goal"("mapId", "createdAt");

-- CreateIndex
CREATE INDEX "goal_createdById_idx" ON "goal"("createdById");

-- CreateIndex
CREATE UNIQUE INDEX "promo_code_code_key" ON "promo_code"("code");

-- CreateIndex
CREATE INDEX "promo_code_createdById_idx" ON "promo_code"("createdById");

-- CreateIndex
CREATE UNIQUE INDEX "affiliate_offer_key_key" ON "affiliate_offer"("key");

-- CreateIndex
CREATE UNIQUE INDEX "subscription_stripeCustomerId_key" ON "subscription"("stripeCustomerId");

-- CreateIndex
CREATE UNIQUE INDEX "subscription_stripeSubscriptionId_key" ON "subscription"("stripeSubscriptionId");

-- CreateIndex
CREATE INDEX "plan_grant_userId_endsAt_idx" ON "plan_grant"("userId", "endsAt");

-- CreateIndex
CREATE INDEX "plan_grant_grantedById_idx" ON "plan_grant"("grantedById");

-- CreateIndex
CREATE INDEX "stripe_event_processedAt_idx" ON "stripe_event"("processedAt");

-- CreateIndex
CREATE INDEX "rate_limit_resetAt_idx" ON "rate_limit"("resetAt");

-- CreateIndex
CREATE UNIQUE INDEX "auth_rate_limit_key_key" ON "auth_rate_limit"("key");

-- CreateIndex
CREATE INDEX "auth_rate_limit_lastRequest_idx" ON "auth_rate_limit"("lastRequest");

-- CreateIndex
CREATE INDEX "app_event_createdAt_idx" ON "app_event"("createdAt");

-- CreateIndex
CREATE INDEX "app_event_level_createdAt_idx" ON "app_event"("level", "createdAt");

-- CreateIndex
CREATE INDEX "app_event_actorId_idx" ON "app_event"("actorId");

-- CreateIndex
CREATE INDEX "app_event_targetId_idx" ON "app_event"("targetId");

-- CreateIndex
CREATE INDEX "app_event_requestId_idx" ON "app_event"("requestId");

-- AddForeignKey
ALTER TABLE "session" ADD CONSTRAINT "session_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "account" ADD CONSTRAINT "account_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "profile" ADD CONSTRAINT "profile_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "profile" ADD CONSTRAINT "profile_homeCountryCode_fkey" FOREIGN KEY ("homeCountryCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "profile" ADD CONSTRAINT "profile_promoCodeId_fkey" FOREIGN KEY ("promoCodeId") REFERENCES "promo_code"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark" ADD CONSTRAINT "landmark_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "travel_map" ADD CONSTRAINT "travel_map_ownerId_fkey" FOREIGN KEY ("ownerId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_birthCountryCode_fkey" FOREIGN KEY ("birthCountryCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_favouriteCountryCode_fkey" FOREIGN KEY ("favouriteCountryCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_member" ADD CONSTRAINT "map_member_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_member" ADD CONSTRAINT "map_member_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "share_invite" ADD CONSTRAINT "share_invite_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "share_invite" ADD CONSTRAINT "share_invite_tripId_fkey" FOREIGN KEY ("tripId") REFERENCES "trip"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "share_invite" ADD CONSTRAINT "share_invite_invitedById_fkey" FOREIGN KEY ("invitedById") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "country_visit" ADD CONSTRAINT "country_visit_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "country_visit" ADD CONSTRAINT "country_visit_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip" ADD CONSTRAINT "trip_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip" ADD CONSTRAINT "trip_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip" ADD CONSTRAINT "trip_coverPhotoId_fkey" FOREIGN KEY ("coverPhotoId") REFERENCES "photo"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_member" ADD CONSTRAINT "trip_member_tripId_fkey" FOREIGN KEY ("tripId") REFERENCES "trip"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_member" ADD CONSTRAINT "trip_member_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_map" ADD CONSTRAINT "trip_map_tripId_fkey" FOREIGN KEY ("tripId") REFERENCES "trip"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_map" ADD CONSTRAINT "trip_map_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_map" ADD CONSTRAINT "trip_map_addedById_fkey" FOREIGN KEY ("addedById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_traveller" ADD CONSTRAINT "trip_traveller_tripId_fkey" FOREIGN KEY ("tripId") REFERENCES "trip"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_traveller" ADD CONSTRAINT "trip_traveller_travellerId_fkey" FOREIGN KEY ("travellerId") REFERENCES "traveller"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_stop" ADD CONSTRAINT "trip_stop_tripId_fkey" FOREIGN KEY ("tripId") REFERENCES "trip"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_stop" ADD CONSTRAINT "trip_stop_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "trip_stop" ADD CONSTRAINT "trip_stop_landmarkId_fkey" FOREIGN KEY ("landmarkId") REFERENCES "landmark"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo" ADD CONSTRAINT "photo_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo" ADD CONSTRAINT "photo_uploaderId_fkey" FOREIGN KEY ("uploaderId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo" ADD CONSTRAINT "photo_tripId_fkey" FOREIGN KEY ("tripId") REFERENCES "trip"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo" ADD CONSTRAINT "photo_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo_variant" ADD CONSTRAINT "photo_variant_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "photo"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo_variant" ADD CONSTRAINT "photo_variant_mediaId_fkey" FOREIGN KEY ("mediaId") REFERENCES "media_item"("id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo_landmark" ADD CONSTRAINT "photo_landmark_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "photo"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo_landmark" ADD CONSTRAINT "photo_landmark_landmarkId_fkey" FOREIGN KEY ("landmarkId") REFERENCES "landmark"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo_landmark" ADD CONSTRAINT "photo_landmark_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "moment" ADD CONSTRAINT "moment_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "moment" ADD CONSTRAINT "moment_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "moment" ADD CONSTRAINT "moment_landmarkId_fkey" FOREIGN KEY ("landmarkId") REFERENCES "landmark"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "moment" ADD CONSTRAINT "moment_tripId_fkey" FOREIGN KEY ("tripId") REFERENCES "trip"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "moment" ADD CONSTRAINT "moment_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "moment_traveller" ADD CONSTRAINT "moment_traveller_momentId_fkey" FOREIGN KEY ("momentId") REFERENCES "moment"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "moment_traveller" ADD CONSTRAINT "moment_traveller_travellerId_fkey" FOREIGN KEY ("travellerId") REFERENCES "traveller"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "moment_photo" ADD CONSTRAINT "moment_photo_momentId_fkey" FOREIGN KEY ("momentId") REFERENCES "moment"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "moment_photo" ADD CONSTRAINT "moment_photo_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "photo"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "media_item" ADD CONSTRAINT "media_item_ownerId_fkey" FOREIGN KEY ("ownerId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "avatar_media_item" ADD CONSTRAINT "avatar_media_item_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "avatar_media_item" ADD CONSTRAINT "avatar_media_item_mediaId_fkey" FOREIGN KEY ("mediaId") REFERENCES "media_item"("id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_cover" ADD CONSTRAINT "landmark_cover_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_cover" ADD CONSTRAINT "landmark_cover_landmarkId_fkey" FOREIGN KEY ("landmarkId") REFERENCES "landmark"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_cover" ADD CONSTRAINT "landmark_cover_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "photo"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_cover" ADD CONSTRAINT "landmark_cover_photoId_landmarkId_fkey" FOREIGN KEY ("photoId", "landmarkId") REFERENCES "photo_landmark"("photoId", "landmarkId") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo_theme_entry" ADD CONSTRAINT "photo_theme_entry_themeId_fkey" FOREIGN KEY ("themeId") REFERENCES "photo_theme"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo_theme_entry" ADD CONSTRAINT "photo_theme_entry_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "photo"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo_theme_entry" ADD CONSTRAINT "photo_theme_entry_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo_theme_entry" ADD CONSTRAINT "photo_theme_entry_enteredById_fkey" FOREIGN KEY ("enteredById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_entry" ADD CONSTRAINT "friend_challenge_entry_challengeId_fkey" FOREIGN KEY ("challengeId") REFERENCES "friend_challenge"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_entry" ADD CONSTRAINT "friend_challenge_entry_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_entry" ADD CONSTRAINT "friend_challenge_entry_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "badge_award" ADD CONSTRAINT "badge_award_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "goal" ADD CONSTRAINT "goal_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "goal" ADD CONSTRAINT "goal_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "promo_code" ADD CONSTRAINT "promo_code_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "affiliate_offer" ADD CONSTRAINT "affiliate_offer_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "offer_click_daily" ADD CONSTRAINT "offer_click_daily_offerId_fkey" FOREIGN KEY ("offerId") REFERENCES "affiliate_offer"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "subscription" ADD CONSTRAINT "subscription_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "plan_grant" ADD CONSTRAINT "plan_grant_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "plan_grant" ADD CONSTRAINT "plan_grant_grantedById_fkey" FOREIGN KEY ("grantedById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "app_event" ADD CONSTRAINT "app_event_actorId_fkey" FOREIGN KEY ("actorId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "app_event" ADD CONSTRAINT "app_event_targetId_fkey" FOREIGN KEY ("targetId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- CHECK constraints (29)

-- Sharing
ALTER TABLE "share_invite" ADD CONSTRAINT "share_invite_one_target" CHECK (("mapId" IS NULL) <> ("tripId" IS NULL));

-- One default map per owner
ALTER TABLE "travel_map" ADD CONSTRAINT "travel_map_default_owner"
  CHECK (
    ("isDefault" AND "defaultForOwnerId" IS NOT NULL AND "defaultForOwnerId" = "ownerId")
    OR (NOT "isDefault" AND "defaultForOwnerId" IS NULL)
  );

-- Trips, photos, landmark matches and roles
ALTER TABLE "trip" ADD CONSTRAINT "trip_dates_in_order"
  CHECK ("startDate" IS NULL OR "endDate" IS NULL OR "endDate" >= "startDate");
ALTER TABLE "trip_stop" ADD CONSTRAINT "trip_stop_dates_in_order"
  CHECK ("arriveOn" IS NULL OR "leaveOn" IS NULL OR "leaveOn" >= "arriveOn");
ALTER TABLE "photo" ADD CONSTRAINT "photo_position_valid"
  CHECK (
    ("latitude" IS NULL AND "longitude" IS NULL)
    OR ("latitude" IS NOT NULL AND "longitude" IS NOT NULL
        AND "latitude" BETWEEN -90 AND 90 AND "longitude" BETWEEN -180 AND 180)
  );
ALTER TABLE "photo_landmark" ADD CONSTRAINT "photo_landmark_manual_confirmed"
  CHECK ("source" <> 'MANUAL' OR "confirmed");
ALTER TABLE "user" ADD CONSTRAINT "user_role_known"
  CHECK ("role" IN ('USER', 'ADMIN', 'DEVELOPER'));

-- Plans and billing
ALTER TABLE "subscription" ADD CONSTRAINT "subscription_extra_maps_not_negative"
  CHECK ("extraMaps" >= 0);

-- Moments
ALTER TABLE "moment" ADD CONSTRAINT "moment_date_and_precision"
  CHECK (("happenedOn" IS NULL) = ("datePrecision" IS NULL));

-- Passport, goals and promo codes
ALTER TABLE "photo_landmark" ADD CONSTRAINT "photo_landmark_confirmed_at"
  CHECK ("confirmed" = ("confirmedAt" IS NOT NULL));
ALTER TABLE "goal" ADD CONSTRAINT "goal_shape" CHECK (
  ("kind" IN ('COUNTRY_COUNT', 'LANDMARK_COUNT') AND "target" > 0 AND "region" IS NULL
     AND cardinality("countryCodes") = 0)
  OR ("kind" = 'COUNTRY_LIST' AND "target" IS NULL AND "region" IS NULL
     AND cardinality("countryCodes") > 0)
  OR ("kind" = 'REGION' AND "target" IS NULL AND "region" IS NOT NULL
     AND cardinality("countryCodes") = 0)
);
ALTER TABLE "promo_code" ADD CONSTRAINT "promo_code_format" CHECK ("code" ~ '^[A-Z0-9]{3,24}$');
ALTER TABLE "promo_code" ADD CONSTRAINT "promo_code_max_uses_positive" CHECK ("maxUses" IS NULL OR "maxUses" > 0);

-- Travel offers
ALTER TABLE "affiliate_offer" ADD CONSTRAINT "affiliate_offer_weight_range" CHECK ("weight" BETWEEN 1 AND 100);
ALTER TABLE "affiliate_offer" ADD CONSTRAINT "affiliate_offer_has_placement" CHECK (cardinality("placements") > 0);
ALTER TABLE "affiliate_offer" ADD CONSTRAINT "affiliate_offer_dates_in_order"
  CHECK ("startsAt" IS NULL OR "endsAt" IS NULL OR "endsAt" >= "startsAt");
ALTER TABLE "offer_click_daily" ADD CONSTRAINT "offer_click_daily_count_not_negative" CHECK ("count" >= 0);

-- Videos
ALTER TABLE "photo" ADD CONSTRAINT "photo_video_duration"
  CHECK (("kind" = 'VIDEO') = ("durationS" IS NOT NULL) AND ("durationS" IS NULL OR "durationS" BETWEEN 1 AND 600));
ALTER TABLE "photo" ADD CONSTRAINT "photo_video_no_location"
  CHECK ("kind" <> 'VIDEO' OR ("latitude" IS NULL AND "longitude" IS NULL));

-- Videos on Cloudflare Stream
ALTER TABLE "photo" ADD CONSTRAINT "photo_video_stream" CHECK (
  ("kind" = 'VIDEO') = ("streamUid" IS NOT NULL)
  AND ("streamUid" IS NULL) = ("videoState" IS NULL)
  AND ("streamUid" IS NULL) = ("videoBytes" IS NULL)
);

-- Monthly photo themes
ALTER TABLE "photo_theme" ADD CONSTRAINT "photo_theme_first_of_month" CHECK (EXTRACT(DAY FROM "month") = 1);
ALTER TABLE "photo_theme" ADD CONSTRAINT "photo_theme_title_length" CHECK (char_length("title") BETWEEN 1 AND 60);

-- Friends challenges
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_dates_in_order" CHECK ("endsOn" - "startsOn" BETWEEN 0 AND 730);
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_target_range" CHECK ("target" IS NULL OR "target" BETWEEN 1 AND 500);
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_title_length" CHECK (char_length("title") BETWEEN 1 AND 80);

-- The UK's nations
ALTER TABLE "trip_stop" ADD CONSTRAINT "trip_stop_uk_nation" CHECK ("ukNation" IS NULL OR "ukNation" IN ('XE', 'XC', 'XW', 'XI'));
ALTER TABLE "photo" ADD CONSTRAINT "photo_uk_nation" CHECK ("ukNation" IS NULL OR "ukNation" IN ('XE', 'XC', 'XW', 'XI'));
ALTER TABLE "moment" ADD CONSTRAINT "moment_uk_nation" CHECK ("ukNation" IS NULL OR "ukNation" IN ('XE', 'XC', 'XW', 'XI'));

-- Moments' spots
ALTER TABLE "moment" ADD CONSTRAINT "moment_spot" CHECK (
  ("latitude" IS NULL) = ("longitude" IS NULL)
  AND ("latitude" IS NULL OR ("latitude" BETWEEN -90 AND 90 AND "longitude" BETWEEN -180 AND 180))
  AND ("latitude" IS NOT NULL OR NOT "spotShared")
);

-- ===================================================================================
-- 20261117130000_forever_promo_codes
-- ===================================================================================

-- Promo codes that give a paid plan for life (the user's own codes, 17 Nov 2026)

-- AlterTable
ALTER TABLE "promo_code" ADD COLUMN     "freePlan" "Plan";

-- Only a paid plan can be given for life (Prisma can't express this)
ALTER TABLE "promo_code" ADD CONSTRAINT "promo_code_free_plan" CHECK ("freePlan" IS NULL OR "freePlan" IN ('REGULAR', 'PREMIUM'));

-- ===================================================================================
-- 20261117210000_null_list_checks
-- ===================================================================================

-- Two CHECKs read a list's length with cardinality(), which is NULL for a NULL list, and a
-- CHECK lets NULL through (the audit, 17 Nov 2026). Both columns are nullable arrays, so a
-- NULL list now counts as an empty one. The code checks both first; this is the backstop.
-- No data changes: every valid row passes the new forms too.

ALTER TABLE "goal" DROP CONSTRAINT "goal_shape";
ALTER TABLE "goal" ADD CONSTRAINT "goal_shape" CHECK (
  ("kind" IN ('COUNTRY_COUNT', 'LANDMARK_COUNT') AND "target" > 0 AND "region" IS NULL
     AND coalesce(cardinality("countryCodes"), 0) = 0)
  OR ("kind" = 'COUNTRY_LIST' AND "target" IS NULL AND "region" IS NULL
     AND coalesce(cardinality("countryCodes"), 0) > 0)
  OR ("kind" = 'REGION' AND "target" IS NULL AND "region" IS NOT NULL
     AND coalesce(cardinality("countryCodes"), 0) = 0)
);

ALTER TABLE "affiliate_offer" DROP CONSTRAINT "affiliate_offer_has_placement";
ALTER TABLE "affiliate_offer" ADD CONSTRAINT "affiliate_offer_has_placement" CHECK (coalesce(cardinality("placements"), 0) > 0);

-- ===================================================================================
-- 20261118000000_split_uk_by_default
-- ===================================================================================

-- New maps show the UK as England, Scotland, Wales and Northern Ireland (18 Nov 2026, the
-- user's wish). Only the default changes: existing maps keep their choice (turning the
-- split on moves a map's UK data, which is the owner's to do in Settings).

-- AlterTable
ALTER TABLE "travel_map" ALTER COLUMN "splitUk" SET DEFAULT true;

-- ===================================================================================
-- 20261118120000_regions
-- ===================================================================================

-- Regions (18 Nov 2026): places that are part of a country, with their own visit (Bali, the
-- Galapagos, Goa, Hawaii, New Caledonia, Tasmania; utils/regionPlaces.js). New Caledonia's row
-- turns REGION, and the others arrive, with the seed or npm run db:reference.

-- AlterEnum
-- (Squash: 'REGION' is in PlaceKind's CREATE TYPE at the top.)

-- ===================================================================================
-- 20261118180000_country_maps
-- ===================================================================================

-- Country maps (18 Nov 2026; docs/API.md "Country maps"): a country opened on its own, with
-- its states visited (subdivision_visit) and its pins, each with its visits and their photos.


-- CreateTable
CREATE TABLE "subdivision_visit" (
    "mapId" TEXT NOT NULL,
    "subdivisionCode" VARCHAR(12) NOT NULL,
    "countryCode" CHAR(2) NOT NULL,
    "status" "VisitStatus" NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,
    CONSTRAINT "subdivision_visit_pkey" PRIMARY KEY ("mapId","subdivisionCode")
);

-- CreateTable
CREATE TABLE "map_pin" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "countryCode" CHAR(2) NOT NULL,
    "name" TEXT NOT NULL,
    "notes" TEXT,
    "latitude" DOUBLE PRECISION NOT NULL,
    "longitude" DOUBLE PRECISION NOT NULL,
    "hidden" BOOLEAN NOT NULL DEFAULT false,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,
    CONSTRAINT "map_pin_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "map_pin_visit" (
    "id" TEXT NOT NULL,
    "pinId" TEXT NOT NULL,
    "visitedOn" DATE,
    "datePrecision" "DatePrecision",
    "notes" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,
    CONSTRAINT "map_pin_visit_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "map_pin_visit_photo" (
    "visitId" TEXT NOT NULL,
    "photoId" TEXT NOT NULL,
    "position" INTEGER NOT NULL DEFAULT 0,
    CONSTRAINT "map_pin_visit_photo_pkey" PRIMARY KEY ("visitId","photoId")
);

-- CreateIndex
CREATE INDEX "subdivision_visit_mapId_countryCode_idx" ON "subdivision_visit"("mapId", "countryCode");

-- CreateIndex
CREATE INDEX "map_pin_mapId_countryCode_idx" ON "map_pin"("mapId", "countryCode");

-- CreateIndex
CREATE INDEX "map_pin_createdById_idx" ON "map_pin"("createdById");

-- CreateIndex
CREATE INDEX "map_pin_visit_pinId_visitedOn_idx" ON "map_pin_visit"("pinId", "visitedOn");

-- CreateIndex
CREATE INDEX "map_pin_visit_photo_photoId_idx" ON "map_pin_visit_photo"("photoId");

-- AddForeignKey
ALTER TABLE "subdivision_visit" ADD CONSTRAINT "subdivision_visit_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "subdivision_visit" ADD CONSTRAINT "subdivision_visit_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_pin" ADD CONSTRAINT "map_pin_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_pin" ADD CONSTRAINT "map_pin_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_pin" ADD CONSTRAINT "map_pin_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_pin_visit" ADD CONSTRAINT "map_pin_visit_pinId_fkey" FOREIGN KEY ("pinId") REFERENCES "map_pin"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_pin_visit_photo" ADD CONSTRAINT "map_pin_visit_photo_visitId_fkey" FOREIGN KEY ("visitId") REFERENCES "map_pin_visit"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_pin_visit_photo" ADD CONSTRAINT "map_pin_visit_photo_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "photo"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- A visit's date is both or neither (as a moment's)
ALTER TABLE "map_pin_visit" ADD CONSTRAINT "map_pin_visit_date_and_precision" CHECK (("visitedOn" IS NULL) = ("datePrecision" IS NULL));

-- A pin is somewhere real
ALTER TABLE "map_pin" ADD CONSTRAINT "map_pin_position" CHECK ("latitude" BETWEEN -90 AND 90 AND "longitude" BETWEEN -180 AND 180);

-- ===================================================================================
-- 20261119120000_co_owner_role
-- ===================================================================================

-- Co-owners (19 Nov 2026, docs/API.md "Co-owners"): a map role between editor and owner.
-- On its own, before anything uses the value: Postgres can't use an enum value added in
-- the same transaction (the CHECK in 20261119120100_co_owner_invites names it).

-- AlterEnum
-- (Squash: 'CO_OWNER' is in ShareRole's CREATE TYPE at the top.)

-- ===================================================================================
-- 20261119120100_co_owner_invites
-- ===================================================================================

-- A co-owner invite names the traveller they'll be (19 Nov 2026, docs/API.md "Co-owners").

-- AlterTable
ALTER TABLE "share_invite" ADD COLUMN     "travellerId" TEXT;

-- CreateIndex
CREATE INDEX "share_invite_travellerId_idx" ON "share_invite"("travellerId");

-- AddForeignKey
ALTER TABLE "share_invite" ADD CONSTRAINT "share_invite_travellerId_fkey" FOREIGN KEY ("travellerId") REFERENCES "traveller"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- A traveller exactly when the invite is for a co-owner, and co-owners only on maps
ALTER TABLE "share_invite" ADD CONSTRAINT "share_invite_co_owner" CHECK (
  ("role" = 'CO_OWNER') = ("travellerId" IS NOT NULL)
  AND ("role" <> 'CO_OWNER' OR "mapId" IS NOT NULL)
);

-- ===================================================================================
-- 20261119140000_map_upgrades
-- ===================================================================================

-- Three free maps per account, each extra map paid for upgrading one to the plan (19 Nov 2026,
-- docs/API.md "Map limits"): when the owner chose to upgrade a map, for the order of the
-- paid slots (utils/mapSlots.js).

-- AlterTable
ALTER TABLE "travel_map" ADD COLUMN     "upgradedAt" TIMESTAMP(3);

-- ===================================================================================
-- 20261119160000_invite_offer
-- ===================================================================================

-- The invite offer (19 Nov 2026, docs/API.md "The invite offer"): half price for the first
-- 3 months on the invited map's paid plan, for a new account that subscribes within 7 days.

-- AlterTable
ALTER TABLE "profile" ADD COLUMN     "inviteOfferEndsAt" TIMESTAMP(3),
ADD COLUMN     "inviteOfferPlan" "Plan",
ADD COLUMN     "inviteOfferUsedAt" TIMESTAMP(3);

-- An offer is a plan and its end together, and only ever a paid plan
ALTER TABLE "profile" ADD CONSTRAINT "profile_invite_offer" CHECK (
  ("inviteOfferPlan" IS NULL) = ("inviteOfferEndsAt" IS NULL)
  AND ("inviteOfferPlan" IS NULL OR "inviteOfferPlan" <> 'FREE')
);

-- ===================================================================================
-- 20261119200000_travel_copies
-- ===================================================================================

-- CreateEnum
CREATE TYPE "TravelCopyStatus" AS ENUM ('PENDING', 'APPROVED', 'DONE', 'DECLINED');

-- AlterTable
ALTER TABLE "trip" ADD COLUMN     "copiedFromId" TEXT;

-- AlterTable
ALTER TABLE "photo" ADD COLUMN     "copiedFromId" TEXT;

-- AlterTable
ALTER TABLE "moment" ADD COLUMN     "copiedFromId" TEXT;

-- CreateTable
CREATE TABLE "travel_copy_request" (
    "id" TEXT NOT NULL,
    "fromMapId" TEXT NOT NULL,
    "toMapId" TEXT NOT NULL,
    "travellerId" TEXT NOT NULL,
    "requestedById" TEXT NOT NULL,
    "decidedById" TEXT,
    "status" "TravelCopyStatus" NOT NULL DEFAULT 'PENDING',
    "tripIds" TEXT[],
    "momentIds" TEXT[],
    "photoIds" TEXT[],
    "photoCursor" INTEGER NOT NULL DEFAULT 0,
    "copiedPhotos" INTEGER NOT NULL DEFAULT 0,
    "skippedPhotos" INTEGER NOT NULL DEFAULT 0,
    "lockedUntil" TIMESTAMP(3),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "decidedAt" TIMESTAMP(3),
    "finishedAt" TIMESTAMP(3),
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "travel_copy_request_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE INDEX "travel_copy_request_fromMapId_status_idx" ON "travel_copy_request"("fromMapId", "status");

-- CreateIndex
CREATE INDEX "travel_copy_request_toMapId_createdAt_idx" ON "travel_copy_request"("toMapId", "createdAt");

-- CreateIndex
CREATE INDEX "travel_copy_request_status_idx" ON "travel_copy_request"("status");

-- CreateIndex
CREATE INDEX "travel_copy_request_travellerId_idx" ON "travel_copy_request"("travellerId");

-- CreateIndex
CREATE INDEX "travel_copy_request_requestedById_idx" ON "travel_copy_request"("requestedById");

-- CreateIndex
CREATE INDEX "travel_copy_request_decidedById_idx" ON "travel_copy_request"("decidedById");

-- CreateIndex
CREATE UNIQUE INDEX "trip_mapId_copiedFromId_key" ON "trip"("mapId", "copiedFromId");

-- CreateIndex
CREATE UNIQUE INDEX "photo_mapId_copiedFromId_key" ON "photo"("mapId", "copiedFromId");

-- CreateIndex
CREATE UNIQUE INDEX "moment_mapId_copiedFromId_key" ON "moment"("mapId", "copiedFromId");

-- AddForeignKey
ALTER TABLE "travel_copy_request" ADD CONSTRAINT "travel_copy_request_fromMapId_fkey" FOREIGN KEY ("fromMapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "travel_copy_request" ADD CONSTRAINT "travel_copy_request_toMapId_fkey" FOREIGN KEY ("toMapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "travel_copy_request" ADD CONSTRAINT "travel_copy_request_travellerId_fkey" FOREIGN KEY ("travellerId") REFERENCES "traveller"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "travel_copy_request" ADD CONSTRAINT "travel_copy_request_requestedById_fkey" FOREIGN KEY ("requestedById") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "travel_copy_request" ADD CONSTRAINT "travel_copy_request_decidedById_fkey" FOREIGN KEY ("decidedById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- Never from a map onto itself (docs/API.md "Travel copies")
ALTER TABLE "travel_copy_request" ADD CONSTRAINT "travel_copy_maps_differ" CHECK ("fromMapId" <> "toMapId");

-- ===================================================================================
-- 20261121120000_map_designs
-- ===================================================================================

-- A map's own design (docs/API.md "Map designs"; 21 Nov 2026): a picture for the sea and
-- its own colours, shown to everyone who opens the map.

-- CreateTable
CREATE TABLE "map_design" (
    "mapId" TEXT NOT NULL,
    "shown" BOOLEAN NOT NULL DEFAULT true,
    "countryColours" JSONB NOT NULL DEFAULT '{}',
    "namesColour" TEXT,
    "gridColour" TEXT,
    "pictureId" TEXT,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "map_design_pkey" PRIMARY KEY ("mapId")
);

-- CreateIndex
CREATE UNIQUE INDEX "map_design_pictureId_key" ON "map_design"("pictureId");

-- AddForeignKey
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_pictureId_fkey" FOREIGN KEY ("pictureId") REFERENCES "media_item"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- The colours are "#rrggbb" in lower case (utils/mapDesigns.js), and the country colours an
-- object (place code → colour)
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_colours" CHECK (
  ("namesColour" IS NULL OR "namesColour" ~ '^#[0-9a-f]{6}$')
  AND ("gridColour" IS NULL OR "gridColour" ~ '^#[0-9a-f]{6}$')
  AND jsonb_typeof("countryColours") = 'object'
);

-- ===================================================================================
-- 20261121140000_gift_codes
-- ===================================================================================

-- Gifts of a year of a paid plan (docs/API.md "Gifts"; 21 Nov 2026): bought with a one-off
-- Stripe payment, redeemed for a PlanGrant.

-- CreateTable
CREATE TABLE "gift_code" (
    "id" TEXT NOT NULL,
    "code" TEXT NOT NULL,
    "plan" "Plan" NOT NULL,
    "months" INTEGER NOT NULL DEFAULT 12,
    "amountPence" INTEGER NOT NULL,
    "currency" TEXT NOT NULL DEFAULT 'gbp',
    "buyerId" TEXT,
    "toName" TEXT,
    "message" TEXT,
    "stripeSessionId" TEXT,
    "stripePaymentIntentId" TEXT,
    "paidAt" TIMESTAMP(3),
    "refundedAt" TIMESTAMP(3),
    "redeemedById" TEXT,
    "redeemedAt" TIMESTAMP(3),
    "grantId" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "gift_code_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "gift_code_code_key" ON "gift_code"("code");

-- CreateIndex
CREATE UNIQUE INDEX "gift_code_stripeSessionId_key" ON "gift_code"("stripeSessionId");

-- CreateIndex
CREATE UNIQUE INDEX "gift_code_stripePaymentIntentId_key" ON "gift_code"("stripePaymentIntentId");

-- CreateIndex
CREATE UNIQUE INDEX "gift_code_grantId_key" ON "gift_code"("grantId");

-- CreateIndex
CREATE INDEX "gift_code_buyerId_createdAt_idx" ON "gift_code"("buyerId", "createdAt");

-- CreateIndex
CREATE INDEX "gift_code_paidAt_createdAt_idx" ON "gift_code"("paidAt", "createdAt");

-- CreateIndex
CREATE INDEX "gift_code_redeemedById_idx" ON "gift_code"("redeemedById");

-- AddForeignKey
ALTER TABLE "gift_code" ADD CONSTRAINT "gift_code_buyerId_fkey" FOREIGN KEY ("buyerId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "gift_code" ADD CONSTRAINT "gift_code_redeemedById_fkey" FOREIGN KEY ("redeemedById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "gift_code" ADD CONSTRAINT "gift_code_grantId_fkey" FOREIGN KEY ("grantId") REFERENCES "plan_grant"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- A gift is of a paid plan, for 1 to 24 months, at a price; it can only be redeemed once paid
ALTER TABLE "gift_code" ADD CONSTRAINT "gift_code_shape" CHECK (
  "plan" IN ('REGULAR', 'PREMIUM') AND "months" BETWEEN 1 AND 24 AND "amountPence" > 0
);
ALTER TABLE "gift_code" ADD CONSTRAINT "gift_code_paid_before_redeemed" CHECK ("redeemedAt" IS NULL OR "paidAt" IS NOT NULL);

-- ===================================================================================
-- 20261121160000_imports
-- ===================================================================================

-- Imports from other apps (docs/API.md "Importing from Polarsteps"; 21 Nov 2026): the source of an
-- imported trip, photo or moment, unique per map so an import run again adds nothing twice.

-- AlterTable
ALTER TABLE "trip" ADD COLUMN     "importedFrom" TEXT;

-- AlterTable
ALTER TABLE "photo" ADD COLUMN     "importedFrom" TEXT;

-- AlterTable
ALTER TABLE "moment" ADD COLUMN     "importedFrom" TEXT;

-- CreateIndex
CREATE UNIQUE INDEX "trip_mapId_importedFrom_key" ON "trip"("mapId", "importedFrom");

-- CreateIndex
CREATE UNIQUE INDEX "photo_mapId_importedFrom_key" ON "photo"("mapId", "importedFrom");

-- CreateIndex
CREATE UNIQUE INDEX "moment_mapId_importedFrom_key" ON "moment"("mapId", "importedFrom");

-- ===================================================================================
-- 20261121180000_collecting_and_emails
-- ===================================================================================

-- Collecting landmarks ("been here" ticks) and "On this day" emails (docs/API.md "Collecting",
-- "Emails"; 21 Nov 2026).

-- AlterTable
ALTER TABLE "profile" ADD COLUMN     "lastOnThisDayAt" TIMESTAMP(3),
ADD COLUMN     "onThisDayEmails" BOOLEAN NOT NULL DEFAULT true;

-- CreateTable
CREATE TABLE "landmark_visit" (
    "mapId" TEXT NOT NULL,
    "landmarkId" TEXT NOT NULL,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "landmark_visit_pkey" PRIMARY KEY ("mapId","landmarkId")
);

-- CreateIndex
CREATE INDEX "landmark_visit_landmarkId_idx" ON "landmark_visit"("landmarkId");

-- CreateIndex
CREATE INDEX "landmark_visit_createdById_idx" ON "landmark_visit"("createdById");

-- AddForeignKey
ALTER TABLE "landmark_visit" ADD CONSTRAINT "landmark_visit_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_visit" ADD CONSTRAINT "landmark_visit_landmarkId_fkey" FOREIGN KEY ("landmarkId") REFERENCES "landmark"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_visit" ADD CONSTRAINT "landmark_visit_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- ===================================================================================
-- 20261121200000_map_home
-- ===================================================================================

-- A map's home (docs/API.md "Stats"; 21 Nov 2026): where its people live, for the travel
-- stats' distances and the place furthest from home. Null: the birth country of the
-- owner's traveller, else of the first traveller with one (src/utils/travelStats.js homeOf).

-- AlterTable
ALTER TABLE "travel_map" ADD COLUMN     "homeCountryCode" CHAR(2);

-- AddForeignKey
ALTER TABLE "travel_map" ADD CONSTRAINT "travel_map_homeCountryCode_fkey" FOREIGN KEY ("homeCountryCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- ===================================================================================
-- 20261121220000_referrals
-- ===================================================================================

-- Give a month, get a month (docs/API.md "Give a month, get a month"; 21 Nov 2026): a member's
-- own code (promo_code.ownerId) and the months friends brought them (referral_reward).


-- CreateEnum
CREATE TYPE "ReferralRewardKind" AS ENUM ('CREDIT', 'GRANT', 'CAPPED');

-- AlterTable
ALTER TABLE "promo_code" ADD COLUMN     "ownerId" TEXT;

-- CreateTable
CREATE TABLE "referral_reward" (
    "id" TEXT NOT NULL,
    "referrerId" TEXT NOT NULL,
    "friendId" TEXT,
    "kind" "ReferralRewardKind" NOT NULL,
    "amountPence" INTEGER,
    "planGrantId" TEXT,
    "appliedAt" TIMESTAMP(3),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "referral_reward_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "referral_reward_friendId_key" ON "referral_reward"("friendId");

-- CreateIndex
CREATE UNIQUE INDEX "referral_reward_planGrantId_key" ON "referral_reward"("planGrantId");

-- CreateIndex
CREATE INDEX "referral_reward_referrerId_createdAt_idx" ON "referral_reward"("referrerId", "createdAt");

-- CreateIndex
CREATE UNIQUE INDEX "promo_code_ownerId_key" ON "promo_code"("ownerId");

-- AddForeignKey
ALTER TABLE "promo_code" ADD CONSTRAINT "promo_code_ownerId_fkey" FOREIGN KEY ("ownerId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "referral_reward" ADD CONSTRAINT "referral_reward_referrerId_fkey" FOREIGN KEY ("referrerId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "referral_reward" ADD CONSTRAINT "referral_reward_friendId_fkey" FOREIGN KEY ("friendId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "referral_reward" ADD CONSTRAINT "referral_reward_planGrantId_fkey" FOREIGN KEY ("planGrantId") REFERENCES "plan_grant"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- A reward's shape: a credit has its amount, a capped one gives nothing
ALTER TABLE "referral_reward" ADD CONSTRAINT "referral_reward_shape" CHECK (
  ("kind" = 'CREDIT' AND "amountPence" > 0 AND "planGrantId" IS NULL)
  OR ("kind" = 'GRANT' AND "amountPence" IS NULL)
  OR ("kind" = 'CAPPED' AND "amountPence" IS NULL AND "planGrantId" IS NULL)
);

-- ===================================================================================
-- 20261122120000_map_style
-- ===================================================================================

-- The map style everyone who opens the map sees it in (22 Nov 2026): null is the owner's own
ALTER TABLE "travel_map" ADD COLUMN "style" TEXT;

-- ===================================================================================
-- 20261122140000_map_design_per_style
-- ===================================================================================

-- A map design per map style (22 Nov 2026, the user's wish: colours chosen on Black and white
-- showed on the World map). Every design made so far was drawn on the World map, so it's its.
ALTER TABLE "map_design" ADD COLUMN "style" TEXT NOT NULL DEFAULT 'animated';
ALTER TABLE "map_design" ALTER COLUMN "style" DROP DEFAULT;
ALTER TABLE "map_design" DROP CONSTRAINT "map_design_pkey",
ADD CONSTRAINT "map_design_pkey" PRIMARY KEY ("mapId", "style");

-- ===================================================================================
-- 20261123120000_map_design_hover
-- ===================================================================================

-- A map design's colour for the country under the pointer (23 Nov 2026, the user's wish)
ALTER TABLE "map_design" ADD COLUMN "hoverColour" TEXT;

ALTER TABLE "map_design" ADD CONSTRAINT "map_design_hover_colour" CHECK (
  "hoverColour" IS NULL OR "hoverColour" ~ '^#[0-9a-f]{6}$'
);

-- ===================================================================================
-- 20261123150000_map_strings
-- ===================================================================================

-- CreateTable
CREATE TABLE "map_string" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "fromCode" CHAR(2) NOT NULL,
    "toCode" CHAR(2) NOT NULL,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "map_string_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE INDEX "map_string_createdById_idx" ON "map_string"("createdById");

-- CreateIndex
CREATE UNIQUE INDEX "map_string_mapId_fromCode_toCode_key" ON "map_string"("mapId", "fromCode", "toCode");

-- AddForeignKey
ALTER TABLE "map_string" ADD CONSTRAINT "map_string_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_string" ADD CONSTRAINT "map_string_fromCode_fkey" FOREIGN KEY ("fromCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_string" ADD CONSTRAINT "map_string_toCode_fkey" FOREIGN KEY ("toCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_string" ADD CONSTRAINT "map_string_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- One pair of places is one string: kept in code order, never a place to itself
ALTER TABLE "map_string" ADD CONSTRAINT "map_string_order" CHECK ("fromCode" < "toCode");

-- A map design's colour for its strings (23 Nov 2026, the user's wish)
ALTER TABLE "map_design" ADD COLUMN "stringColour" TEXT;

ALTER TABLE "map_design" ADD CONSTRAINT "map_design_string_colour" CHECK (
  "stringColour" IS NULL OR "stringColour" ~ '^#[0-9a-f]{6}$'
);

-- ===================================================================================
-- 20261123180000_trip_share_reminders
-- ===================================================================================

-- "Welcome home" emails (23 Nov 2026; docs/API.md "Emails"): the day after a trip ends, a
-- reminder to share it, once per trip, unless the account switched them off

-- AlterTable
ALTER TABLE "profile" ADD COLUMN     "tripShareEmails" BOOLEAN NOT NULL DEFAULT true;

-- AlterTable
ALTER TABLE "trip" ADD COLUMN     "shareReminderSentAt" TIMESTAMP(3);

-- CreateIndex
CREATE INDEX "trip_endDate_idx" ON "trip"("endDate");

-- ===================================================================================
-- 20261123200000_guess_games_and_flights
-- ===================================================================================

-- "Guess where I was" games and the flight log (23 Nov 2026; docs/API.md "Guess where I was",
-- "Flights")

-- CreateEnum
CREATE TYPE "FlightSource" AS ENUM ('BOARDING_PASS', 'MANUAL');

-- CreateTable
CREATE TABLE "guess_game" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "code" TEXT NOT NULL,
    "title" TEXT NOT NULL,
    "photoIds" TEXT[],
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "guess_game_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "guess_play" (
    "id" TEXT NOT NULL,
    "gameId" TEXT NOT NULL,
    "points" INTEGER[],
    "score" INTEGER NOT NULL DEFAULT 0,
    "name" TEXT,
    "finishedAt" TIMESTAMP(3),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "guess_play_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "flight" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "tripId" TEXT,
    "fromAirport" CHAR(3) NOT NULL,
    "toAirport" CHAR(3) NOT NULL,
    "flownOn" DATE NOT NULL,
    "carrier" TEXT,
    "flightNumber" TEXT,
    "distanceKm" INTEGER NOT NULL,
    "source" "FlightSource" NOT NULL DEFAULT 'MANUAL',
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "flight_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "guess_game_code_key" ON "guess_game"("code");

-- CreateIndex
CREATE INDEX "guess_game_mapId_createdAt_idx" ON "guess_game"("mapId", "createdAt");

-- CreateIndex
CREATE INDEX "guess_game_createdById_idx" ON "guess_game"("createdById");

-- CreateIndex
CREATE INDEX "guess_play_gameId_score_idx" ON "guess_play"("gameId", "score");

-- CreateIndex
CREATE INDEX "guess_play_createdAt_idx" ON "guess_play"("createdAt");

-- CreateIndex
CREATE INDEX "flight_mapId_flownOn_idx" ON "flight"("mapId", "flownOn");

-- CreateIndex
CREATE INDEX "flight_tripId_idx" ON "flight"("tripId");

-- CreateIndex
CREATE INDEX "flight_createdById_idx" ON "flight"("createdById");

-- CreateIndex
CREATE UNIQUE INDEX "flight_mapId_flownOn_fromAirport_toAirport_carrier_flightNu_key" ON "flight"("mapId", "flownOn", "fromAirport", "toAirport", "carrier", "flightNumber");

-- AddForeignKey
ALTER TABLE "guess_game" ADD CONSTRAINT "guess_game_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "guess_game" ADD CONSTRAINT "guess_game_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "guess_play" ADD CONSTRAINT "guess_play_gameId_fkey" FOREIGN KEY ("gameId") REFERENCES "guess_game"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "flight" ADD CONSTRAINT "flight_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "flight" ADD CONSTRAINT "flight_tripId_fkey" FOREIGN KEY ("tripId") REFERENCES "trip"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "flight" ADD CONSTRAINT "flight_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- A play's score is the sum of its rounds' points, never below nothing
ALTER TABLE "guess_play" ADD CONSTRAINT "guess_play_score" CHECK ("score" >= 0);

-- A flight goes between two different airports, each an IATA code, over a distance
ALTER TABLE "flight" ADD CONSTRAINT "flight_airports" CHECK ("fromAirport" ~ '^[A-Z]{3}$' AND "toAirport" ~ '^[A-Z]{3}$' AND "fromAirport" <> "toAirport" AND "distanceKm" >= 0);

-- ===================================================================================
-- 20261123220000_traveller_birth_date
-- ===================================================================================

-- AlterTable
ALTER TABLE "traveller" ADD COLUMN     "birthDate" DATE;

-- A traveller's optional date of birth (23 Nov 2026): from 1900 on (not in the future is
-- checked in code, as a CHECK can't read today's date)
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_birth_date" CHECK ("birthDate" IS NULL OR "birthDate" >= DATE '1900-01-01');

-- ===================================================================================
-- 20261124120000_one_shots
-- ===================================================================================

-- CreateEnum
CREATE TYPE "OneShotSource" AS ENUM ('MANUAL', 'FLIGHT');

-- CreateTable
CREATE TABLE "one_shot" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "itemKey" TEXT NOT NULL,
    "seenOn" DATE,
    "datePrecision" "DatePrecision",
    "countryCode" CHAR(2),
    "photoId" TEXT,
    "notes" TEXT,
    "source" "OneShotSource" NOT NULL DEFAULT 'MANUAL',
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "one_shot_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "one_shot_traveller" (
    "oneShotId" TEXT NOT NULL,
    "travellerId" TEXT NOT NULL,

    CONSTRAINT "one_shot_traveller_pkey" PRIMARY KEY ("oneShotId","travellerId")
);

-- CreateIndex
CREATE INDEX "one_shot_countryCode_idx" ON "one_shot"("countryCode");

-- CreateIndex
CREATE INDEX "one_shot_photoId_idx" ON "one_shot"("photoId");

-- CreateIndex
CREATE INDEX "one_shot_createdById_idx" ON "one_shot"("createdById");

-- CreateIndex
CREATE UNIQUE INDEX "one_shot_mapId_itemKey_key" ON "one_shot"("mapId", "itemKey");

-- CreateIndex
CREATE INDEX "one_shot_traveller_travellerId_idx" ON "one_shot_traveller"("travellerId");

-- AddForeignKey
ALTER TABLE "one_shot" ADD CONSTRAINT "one_shot_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot" ADD CONSTRAINT "one_shot_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot" ADD CONSTRAINT "one_shot_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "photo"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot" ADD CONSTRAINT "one_shot_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot_traveller" ADD CONSTRAINT "one_shot_traveller_oneShotId_fkey" FOREIGN KEY ("oneShotId") REFERENCES "one_shot"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot_traveller" ADD CONSTRAINT "one_shot_traveller_travellerId_fkey" FOREIGN KEY ("travellerId") REFERENCES "traveller"("id") ON DELETE CASCADE ON UPDATE CASCADE;


-- Life's One Shots: a date and its precision go together (both or neither), as a moment's
ALTER TABLE "one_shot" ADD CONSTRAINT "one_shot_date_and_precision" CHECK (("seenOn" IS NULL) = ("datePrecision" IS NULL));

-- ===================================================================================
-- 20261125010000_string_colour_alpha
-- ===================================================================================

-- A map design's string colour may be see-through (25 Nov 2026, the user's wish): "#rrggbb"
-- or "#rrggbbaa", the last two its opacity (utils/mapDesigns.js DESIGN_COLOUR_ALPHA)
ALTER TABLE "map_design" DROP CONSTRAINT "map_design_string_colour";

ALTER TABLE "map_design" ADD CONSTRAINT "map_design_string_colour" CHECK (
  "stringColour" IS NULL OR "stringColour" ~ '^#[0-9a-f]{6}([0-9a-f]{2})?$'
);

-- ===================================================================================
-- 20261125020000_string_twist
-- ===================================================================================

-- A second colour twisted into a map design's strings, as baker's twine (25 Nov 2026, the
-- user's wish): "#rrggbb", or null for strings of one colour
ALTER TABLE "map_design" ADD COLUMN "stringTwistColour" TEXT;

ALTER TABLE "map_design" ADD CONSTRAINT "map_design_string_twist_colour" CHECK (
  "stringTwistColour" IS NULL OR "stringTwistColour" ~ '^#[0-9a-f]{6}$'
);

-- ===================================================================================
-- 20261125030000_planned_strings
-- ===================================================================================

-- Planned strings (25 Nov 2026, the user's wish): a string's kind, VISITED (every string tied
-- until now) or PLANNED, each kind in its own colour, one pair of places once per kind
CREATE TYPE "StringKind" AS ENUM ('VISITED', 'PLANNED');

-- DropIndex
DROP INDEX "map_string_mapId_fromCode_toCode_key";

-- AlterTable
ALTER TABLE "map_design" ADD COLUMN     "plannedStringColour" TEXT,
ADD COLUMN     "plannedStringTwistColour" TEXT;

-- AlterTable
ALTER TABLE "map_string" ADD COLUMN     "kind" "StringKind" NOT NULL DEFAULT 'VISITED';

-- CreateIndex
CREATE UNIQUE INDEX "map_string_mapId_kind_fromCode_toCode_key" ON "map_string"("mapId", "kind", "fromCode", "toCode");

-- The planned strings' colours, as the visited ones': see-through allowed ("#rrggbbaa"), the
-- twist opaque (utils/mapDesigns.js)
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_planned_string_colour" CHECK (
  "plannedStringColour" IS NULL OR "plannedStringColour" ~ '^#[0-9a-f]{6}([0-9a-f]{2})?$'
);

ALTER TABLE "map_design" ADD CONSTRAINT "map_design_planned_string_twist_colour" CHECK (
  "plannedStringTwistColour" IS NULL OR "plannedStringTwistColour" ~ '^#[0-9a-f]{6}$'
);

-- ===================================================================================
-- 20261125040000_feedback
-- ===================================================================================

-- Feedback sent from the map (docs/API.md "Feedback"; 25 Nov 2026): reports, their screenshots
-- (a MediaItem in the private bucket) and the admin's status and notes

-- CreateEnum
CREATE TYPE "FeedbackKind" AS ENUM ('PROBLEM', 'IDEA', 'QUESTION', 'OTHER');

-- CreateEnum
CREATE TYPE "FeedbackImpact" AS ENUM ('BLOCKING', 'ANNOYING', 'MINOR');

-- CreateEnum
CREATE TYPE "FeedbackStatus" AS ENUM ('NEW', 'IN_PROGRESS', 'DONE', 'WONT_DO');

-- CreateTable
CREATE TABLE "feedback_report" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "kind" "FeedbackKind" NOT NULL,
    "details" TEXT NOT NULL,
    "expected" TEXT,
    "why" TEXT,
    "impact" "FeedbackImpact",
    "page" TEXT,
    "mapId" TEXT,
    "userAgent" TEXT,
    "context" JSONB,
    "screenshotId" TEXT,
    "status" "FeedbackStatus" NOT NULL DEFAULT 'NEW',
    "adminNotes" TEXT,
    "closedAt" TIMESTAMP(3),
    "updatedById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "feedback_report_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "feedback_report_screenshotId_key" ON "feedback_report"("screenshotId");

-- CreateIndex
CREATE INDEX "feedback_report_status_createdAt_idx" ON "feedback_report"("status", "createdAt");

-- CreateIndex
CREATE INDEX "feedback_report_userId_idx" ON "feedback_report"("userId");

-- CreateIndex
CREATE INDEX "feedback_report_updatedById_idx" ON "feedback_report"("updatedById");

-- AddForeignKey
ALTER TABLE "feedback_report" ADD CONSTRAINT "feedback_report_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "feedback_report" ADD CONSTRAINT "feedback_report_screenshotId_fkey" FOREIGN KEY ("screenshotId") REFERENCES "media_item"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "feedback_report" ADD CONSTRAINT "feedback_report_updatedById_fkey" FOREIGN KEY ("updatedById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- A report is closed (done or won't do) exactly while it has its closing date
ALTER TABLE "feedback_report" ADD CONSTRAINT "feedback_report_closed" CHECK (("status" IN ('DONE', 'WONT_DO')) = ("closedAt" IS NOT NULL));

-- ===================================================================================
-- 20261125050000_visited_look
-- ===================================================================================

-- How a map design shows the places visited or lived in (25 Nov 2026, the user's wish): their
-- badge (as always), one colour of the owner's choosing over each one's own, or both
CREATE TYPE "VisitedLook" AS ENUM ('BADGE', 'COLOUR', 'BOTH');

-- AlterTable
ALTER TABLE "map_design" ADD COLUMN     "visitedColour" TEXT,
ADD COLUMN     "visitedLook" "VisitedLook" NOT NULL DEFAULT 'BADGE';

-- The visited colour, opaque (utils/mapDesigns.js)
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_visited_colour" CHECK (
  "visitedColour" IS NULL OR "visitedColour" ~ '^#[0-9a-f]{6}$'
);

-- ===================================================================================
-- 20261125060000_visited_finish
-- ===================================================================================

-- A metallic finish for the places visited or lived in (25 Nov 2026, the user's wish: "shiny
-- colours like gold and silver"): gold, silver or bronze foil in place of the visited colour
CREATE TYPE "VisitedFinish" AS ENUM ('GOLD', 'SILVER', 'BRONZE');

-- AlterTable
ALTER TABLE "map_design" ADD COLUMN     "visitedFinish" "VisitedFinish";

-- ===================================================================================
-- 20261125070000_visited_look_per_map
-- ===================================================================================

-- How the places visited or lived in show is the map's, in every map style (25 Nov 2026, the
-- user's wish: it showed only in the style whose design set it), not each style's design's

-- AlterTable
ALTER TABLE "travel_map" ADD COLUMN     "visitedColour" TEXT,
ADD COLUMN     "visitedFinish" "VisitedFinish",
ADD COLUMN     "visitedLook" "VisitedLook" NOT NULL DEFAULT 'BADGE';

-- Each map keeps the look one of its designs had: one that shows something, the World map's
-- (animated) first
UPDATE "travel_map" AS m
SET "visitedLook" = d."visitedLook", "visitedColour" = d."visitedColour", "visitedFinish" = d."visitedFinish"
FROM (
  SELECT DISTINCT ON ("mapId") "mapId", "visitedLook", "visitedColour", "visitedFinish"
  FROM "map_design"
  ORDER BY "mapId", ("visitedLook" <> 'BADGE') DESC, ("style" = 'animated') DESC, "style"
) AS d
WHERE d."mapId" = m."id";

-- AlterTable
ALTER TABLE "map_design" DROP CONSTRAINT "map_design_visited_colour";
ALTER TABLE "map_design" DROP COLUMN "visitedColour",
DROP COLUMN "visitedFinish",
DROP COLUMN "visitedLook";

-- The visited colour, opaque (utils/mapDesigns.js parseVisitedLook)
ALTER TABLE "travel_map" ADD CONSTRAINT "travel_map_visited_colour" CHECK (
  "visitedColour" IS NULL OR "visitedColour" ~ '^#[0-9a-f]{6}$'
);

-- ===================================================================================
-- 20261125120000_photo_shows
-- ===================================================================================

-- CreateTable
CREATE TABLE "photo_show" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "code" TEXT NOT NULL,
    "title" TEXT NOT NULL,
    "photoIds" TEXT[],
    "seconds" INTEGER NOT NULL DEFAULT 5,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "photo_show_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "photo_show_code_key" ON "photo_show"("code");

-- CreateIndex
CREATE INDEX "photo_show_mapId_createdAt_idx" ON "photo_show"("mapId", "createdAt");

-- CreateIndex
CREATE INDEX "photo_show_createdById_idx" ON "photo_show"("createdById");

-- AddForeignKey
ALTER TABLE "photo_show" ADD CONSTRAINT "photo_show_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo_show" ADD CONSTRAINT "photo_show_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- A slideshow's photos: 1 to 500 (a NULL list counts as none), and how long each stays up
ALTER TABLE "photo_show" ADD CONSTRAINT "photo_show_photos" CHECK ("photoIds" IS NOT NULL AND cardinality("photoIds") BETWEEN 1 AND 500);
ALTER TABLE "photo_show" ADD CONSTRAINT "photo_show_seconds" CHECK ("seconds" IN (3, 5, 8));

-- ===================================================================================
-- 20261125140000_traveller_passport
-- ===================================================================================

-- AlterTable
ALTER TABLE "traveller" ADD COLUMN     "portraitFocusX" DOUBLE PRECISION,
ADD COLUMN     "portraitFocusY" DOUBLE PRECISION,
ADD COLUMN     "portraitPhotoId" TEXT,
ADD COLUMN     "portraitZoom" DOUBLE PRECISION,
ADD COLUMN     "signature" TEXT;

-- CreateIndex
CREATE INDEX "traveller_portraitPhotoId_idx" ON "traveller"("portraitPhotoId");

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_portraitPhotoId_fkey" FOREIGN KEY ("portraitPhotoId") REFERENCES "photo"("id") ON DELETE SET NULL ON UPDATE CASCADE;


-- A passport photo's crop: its focus 0 to 1 across and down, its zoom 1 to 4, all three with a
-- photo (a photo deleted clears only the photo, so the crop may outlive it)
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_portrait" CHECK (
  ("portraitFocusX" IS NULL OR "portraitFocusX" BETWEEN 0 AND 1)
  AND ("portraitFocusY" IS NULL OR "portraitFocusY" BETWEEN 0 AND 1)
  AND ("portraitZoom" IS NULL OR "portraitZoom" BETWEEN 1 AND 4)
  AND ("portraitPhotoId" IS NULL OR ("portraitFocusX" IS NOT NULL AND "portraitFocusY" IS NOT NULL AND "portraitZoom" IS NOT NULL))
);
-- A signature: an SVG path of at most 20,000 characters
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_signature" CHECK ("signature" IS NULL OR char_length("signature") BETWEEN 1 AND 20000);

-- ===================================================================================
-- 20261126100000_passport_colour
-- ===================================================================================

-- AlterTable
ALTER TABLE "travel_map" ADD COLUMN     "passportColour" TEXT;

-- ===================================================================================
-- 20261126120000_vs_mode
-- ===================================================================================

-- CreateTable
CREATE TABLE "vs_group" (
    "id" TEXT NOT NULL,
    "title" TEXT NOT NULL,
    "joinCode" TEXT NOT NULL,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "vs_group_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "vs_member" (
    "groupId" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "mapId" TEXT,
    "joinedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "vs_member_pkey" PRIMARY KEY ("groupId","userId")
);

-- CreateIndex
CREATE UNIQUE INDEX "vs_group_joinCode_key" ON "vs_group"("joinCode");

-- CreateIndex
CREATE INDEX "vs_group_createdById_idx" ON "vs_group"("createdById");

-- CreateIndex
CREATE INDEX "vs_member_userId_idx" ON "vs_member"("userId");

-- CreateIndex
CREATE INDEX "vs_member_mapId_idx" ON "vs_member"("mapId");

-- AddForeignKey
ALTER TABLE "vs_group" ADD CONSTRAINT "vs_group_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "vs_member" ADD CONSTRAINT "vs_member_groupId_fkey" FOREIGN KEY ("groupId") REFERENCES "vs_group"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "vs_member" ADD CONSTRAINT "vs_member_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "vs_member" ADD CONSTRAINT "vs_member_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- ===================================================================================
-- 20261126140000_one_shot_photos
-- ===================================================================================

-- Life's One Shots: several photos a tick (26 Nov 2026, the user's wish: "a photo/multiple
-- photos of you with" it), up to 5 in order, the first on its card. Each tick's one photo
-- moves into the new table first, so nothing is lost.

-- CreateTable
CREATE TABLE "one_shot_photo" (
    "oneShotId" TEXT NOT NULL,
    "photoId" TEXT NOT NULL,
    "position" INTEGER NOT NULL DEFAULT 0,

    CONSTRAINT "one_shot_photo_pkey" PRIMARY KEY ("oneShotId","photoId")
);

-- CreateIndex
CREATE INDEX "one_shot_photo_photoId_idx" ON "one_shot_photo"("photoId");

-- AddForeignKey
ALTER TABLE "one_shot_photo" ADD CONSTRAINT "one_shot_photo_oneShotId_fkey" FOREIGN KEY ("oneShotId") REFERENCES "one_shot"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot_photo" ADD CONSTRAINT "one_shot_photo_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "photo"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- Each tick's photo, kept as its first
INSERT INTO "one_shot_photo" ("oneShotId", "photoId", "position")
SELECT "id", "photoId", 0 FROM "one_shot" WHERE "photoId" IS NOT NULL;

-- DropForeignKey
ALTER TABLE "one_shot" DROP CONSTRAINT "one_shot_photoId_fkey";

-- DropIndex
DROP INDEX "one_shot_photoId_idx";

-- AlterTable
ALTER TABLE "one_shot" DROP COLUMN "photoId";

-- ===================================================================================
-- 20261126160000_postcards
-- ===================================================================================

-- CreateEnum
CREATE TYPE "PostcardKind" AS ENUM ('COUNTRY', 'LANDMARK', 'PHOTO');

-- CreateTable
CREATE TABLE "postcard" (
    "id" TEXT NOT NULL,
    "code" TEXT NOT NULL,
    "senderId" TEXT NOT NULL,
    "kind" "PostcardKind" NOT NULL,
    "countryCode" CHAR(2) NOT NULL,
    "landmarkId" TEXT,
    "pictureId" TEXT,
    "style" TEXT NOT NULL,
    "message" TEXT NOT NULL,
    "toName" TEXT,
    "fromName" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "postcard_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "postcard_code_key" ON "postcard"("code");

-- CreateIndex
CREATE UNIQUE INDEX "postcard_pictureId_key" ON "postcard"("pictureId");

-- CreateIndex
CREATE INDEX "postcard_senderId_createdAt_idx" ON "postcard"("senderId", "createdAt");

-- CreateIndex
CREATE INDEX "postcard_landmarkId_idx" ON "postcard"("landmarkId");

-- CreateIndex
CREATE INDEX "postcard_countryCode_idx" ON "postcard"("countryCode");

-- AddForeignKey
ALTER TABLE "postcard" ADD CONSTRAINT "postcard_senderId_fkey" FOREIGN KEY ("senderId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "postcard" ADD CONSTRAINT "postcard_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "postcard" ADD CONSTRAINT "postcard_landmarkId_fkey" FOREIGN KEY ("landmarkId") REFERENCES "landmark"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "postcard" ADD CONSTRAINT "postcard_pictureId_fkey" FOREIGN KEY ("pictureId") REFERENCES "media_item"("id") ON DELETE SET NULL ON UPDATE CASCADE;



-- A card's message: 1 to 400 characters (utils/postcards.js POSTCARD_LIMITS)
ALTER TABLE "postcard" ADD CONSTRAINT "postcard_message" CHECK (char_length("message") BETWEEN 1 AND 400);

-- ===================================================================================
-- 20261127120000_traveller_last_name
-- ===================================================================================

-- A traveller's last name, optional (27 Nov 2026, the user's wish: "Passport needs first name last
-- name"): the passport's Surname. Cleaned and cut to 80 in code, as the first name.
ALTER TABLE "traveller" ADD COLUMN     "lastName" TEXT;

-- ===================================================================================
-- 20261127130000_traveller_nationality
-- ===================================================================================

-- A traveller's nationality, optional (27 Nov 2026, the user's wish: "Passport also needs
-- nationality"): a country (never Antarctica or a pole, checked in code), the passport's
-- Nationality. Countries are never deleted; SET NULL as the birth and favourite countries.
ALTER TABLE "traveller" ADD COLUMN     "nationalityCode" CHAR(2);

ALTER TABLE "traveller" ADD CONSTRAINT "traveller_nationalityCode_fkey" FOREIGN KEY ("nationalityCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- ===================================================================================
-- 20261127140000_passport_lettering
-- ===================================================================================

-- AlterTable
ALTER TABLE "travel_map" ADD COLUMN     "passportLettering" TEXT;

-- ===================================================================================
-- 20261203120000_season_style
-- ===================================================================================

-- A seasonal map style (docs/API.md "Seasonal map styles"; 3 Dec 2026, the user's wish: a
-- Christmas map in December and January): the style shown in place of the map's own until the
-- season's last day, and the Christmas map switched round.

-- AlterTable
ALTER TABLE "travel_map" ADD COLUMN     "christmasSwapped" BOOLEAN NOT NULL DEFAULT false,
ADD COLUMN     "seasonStyle" TEXT,
ADD COLUMN     "seasonStyleUntil" DATE;

-- A seasonal style always has its season's last day, and the day never stands alone
ALTER TABLE "travel_map" ADD CONSTRAINT "travel_map_season_style" CHECK (("seasonStyle" IS NULL) = ("seasonStyleUntil" IS NULL));

-- ===================================================================================
-- 20261203140000_plan_grant_extra_maps
-- ===================================================================================

-- Extra maps on a complimentary membership (docs/API.md "Plans and billing"; 3 Dec 2026, the
-- user's wish: some people get every map free, some only their main one): each is one more
-- map on the plan while the membership runs, as a paid extra map is.

-- AlterTable
ALTER TABLE "plan_grant" ADD COLUMN     "extraMaps" INTEGER NOT NULL DEFAULT 0;

ALTER TABLE "plan_grant" ADD CONSTRAINT "plan_grant_extra_maps_not_negative"
  CHECK ("extraMaps" >= 0);
