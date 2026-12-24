-- The whole schema in one migration (24 Dec 2026, the user's choice, before wiping every
-- database and seeding again): the 24 migrations from 20261204000000_init to
-- 20261224120000_scrapbook_design squashed into this one. Made with `prisma migrate diff
-- --from-empty --to-schema prisma/schema.prisma --script`; the CHECK constraints at the end are
-- added by hand (Prisma can't express them, and leaves them alone on later diffs), copied from
-- a database built by the 24 old migrations. Checked on a scratch PGlite to build exactly the
-- same tables, columns, constraints and indexes as the old migrations. Reference data
-- (countries, the UK's nations, landmarks) comes from the seed or `npm run db:reference`,
-- never from a migration.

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
CREATE TYPE "TravelCopyStatus" AS ENUM ('PENDING', 'APPROVED', 'DONE', 'DECLINED');

-- CreateEnum
CREATE TYPE "MediaKind" AS ENUM ('IMAGE', 'VIDEO', 'FILE');

-- CreateEnum
CREATE TYPE "MediaVisibility" AS ENUM ('PUBLIC', 'PRIVATE');

-- CreateEnum
CREATE TYPE "FeedbackKind" AS ENUM ('PROBLEM', 'IDEA', 'QUESTION', 'OTHER');

-- CreateEnum
CREATE TYPE "FeedbackImpact" AS ENUM ('BLOCKING', 'ANNOYING', 'MINOR');

-- CreateEnum
CREATE TYPE "FeedbackStatus" AS ENUM ('NEW', 'IN_PROGRESS', 'DONE', 'WONT_DO');

-- CreateEnum
CREATE TYPE "ChallengeMeasure" AS ENUM ('NEW_COUNTRIES', 'COUNTRIES', 'LANDMARKS', 'WORLD_HERITAGE', 'CAPITALS', 'ONE_SHOTS', 'BUCKET_LIST', 'FLIGHTS', 'DISTANCE', 'DAYS_AWAY', 'OWN_RESULTS', 'CHECKLIST');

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
CREATE TYPE "TrialOutcome" AS ENUM ('PAID', 'CANCELLED');

-- CreateEnum
CREATE TYPE "ShopOrderStatus" AS ENUM ('DRAFT', 'PAID', 'SENT', 'SHIPPED', 'FAILED', 'CANCELLED', 'REFUNDED');

-- CreateEnum
CREATE TYPE "AppEventLevel" AS ENUM ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL');

-- CreateEnum
CREATE TYPE "AppEventStatus" AS ENUM ('OPEN', 'ACKNOWLEDGED', 'RESOLVED', 'IGNORED');

-- CreateEnum
CREATE TYPE "ReferralRewardKind" AS ENUM ('CREDIT', 'GRANT', 'CAPPED');

-- CreateEnum
CREATE TYPE "PostcardKind" AS ENUM ('COUNTRY', 'LANDMARK', 'PHOTO');

-- CreateEnum
CREATE TYPE "FlightSource" AS ENUM ('BOARDING_PASS', 'MANUAL');

-- CreateEnum
CREATE TYPE "OneShotSource" AS ENUM ('MANUAL', 'FLIGHT');

-- CreateEnum
CREATE TYPE "StringKind" AS ENUM ('VISITED', 'PLANNED');

-- CreateEnum
CREATE TYPE "VisitedLook" AS ENUM ('BADGE', 'COLOUR', 'BOTH');

-- CreateEnum
CREATE TYPE "VisitedFinish" AS ENUM ('GOLD', 'SILVER', 'BRONZE');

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
    "onThisDayEmails" BOOLEAN NOT NULL DEFAULT true,
    "lastOnThisDayAt" TIMESTAMP(3),
    "tripShareEmails" BOOLEAN NOT NULL DEFAULT true,
    "offerEmails" BOOLEAN NOT NULL DEFAULT false,
    "offerEmailsAt" TIMESTAMP(3),
    "offerEmailsVia" VARCHAR(20),
    "inviteOfferPlan" "Plan",
    "inviteOfferEndsAt" TIMESTAMP(3),
    "inviteOfferUsedAt" TIMESTAMP(3),
    "signupSource" VARCHAR(40),
    "currency" VARCHAR(3),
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
    "upgradedAt" TIMESTAMP(3),
    "deletedAt" TIMESTAMP(3),
    "splitUk" BOOLEAN NOT NULL DEFAULT true,
    "ukNationVisits" JSONB,
    "homeCountryCode" CHAR(2),
    "style" TEXT,
    "seasonStyle" TEXT,
    "seasonStyleUntil" DATE,
    "christmasSwapped" BOOLEAN NOT NULL DEFAULT false,
    "visitedLook" "VisitedLook" NOT NULL DEFAULT 'BADGE',
    "visitedColour" TEXT,
    "visitedFinish" "VisitedFinish",
    "passportColour" TEXT,
    "passportLettering" TEXT,
    "scrapbookDesign" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "travel_map_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "map_design" (
    "mapId" TEXT NOT NULL,
    "style" TEXT NOT NULL,
    "shown" BOOLEAN NOT NULL DEFAULT true,
    "countryColours" JSONB NOT NULL DEFAULT '{}',
    "namesColour" TEXT,
    "gridColour" TEXT,
    "hoverColour" TEXT,
    "stringColour" TEXT,
    "stringTwistColour" TEXT,
    "plannedStringColour" TEXT,
    "plannedStringTwistColour" TEXT,
    "pictureId" TEXT,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "map_design_pkey" PRIMARY KEY ("mapId","style")
);

-- CreateTable
CREATE TABLE "traveller" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "lastName" TEXT,
    "position" INTEGER NOT NULL DEFAULT 0,
    "userId" TEXT,
    "birthCountryCode" CHAR(2),
    "favouriteCountryCode" CHAR(2),
    "nationalityCode" CHAR(2),
    "homeCountryCode" CHAR(2),
    "birthDate" DATE,
    "portraitPhotoId" TEXT,
    "portraitPictureId" TEXT,
    "portraitFocusX" DOUBLE PRECISION,
    "portraitFocusY" DOUBLE PRECISION,
    "portraitZoom" DOUBLE PRECISION,
    "signature" TEXT,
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
    "travellerId" TEXT,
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
    "companions" TEXT[] DEFAULT ARRAY[]::TEXT[],
    "copiedFromId" TEXT,
    "importedFrom" TEXT,
    "shareReminderSentAt" TIMESTAMP(3),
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
    "tags" TEXT[] DEFAULT ARRAY[]::TEXT[],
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
    "copiedFromId" TEXT,
    "importedFrom" TEXT,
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
    "peopleMet" TEXT[] DEFAULT ARRAY[]::TEXT[],
    "copiedFromId" TEXT,
    "importedFrom" TEXT,
    "bucketItemId" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "moment_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "bucket_item" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "title" TEXT NOT NULL,
    "notes" TEXT,
    "countryCode" CHAR(2),
    "landmarkId" TEXT,
    "position" INTEGER NOT NULL,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "bucket_item_pkey" PRIMARY KEY ("id")
);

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
CREATE TABLE "friend_challenge" (
    "id" TEXT NOT NULL,
    "title" TEXT NOT NULL,
    "measure" "ChallengeMeasure" NOT NULL,
    "startsOn" DATE,
    "endsOn" DATE,
    "target" INTEGER,
    "photosOnly" BOOLEAN NOT NULL DEFAULT false,
    "oneShotList" TEXT,
    "resultName" TEXT,
    "countedAt" TIMESTAMP(3),
    "settledAt" TIMESTAMP(3),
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
    "count" INTEGER NOT NULL DEFAULT 0,
    "provedCount" INTEGER NOT NULL DEFAULT 0,
    "rank" INTEGER,
    "reachedAt" TIMESTAMP(3),
    "countedAt" TIMESTAMP(3),
    "seenAt" TIMESTAMP(3),
    "seenRank" INTEGER,
    "seenCounts" JSONB,
    "resultSeenAt" TIMESTAMP(3),

    CONSTRAINT "friend_challenge_entry_pkey" PRIMARY KEY ("challengeId","userId")
);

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
    "freePlan" "Plan",
    "createdById" TEXT,
    "ownerId" TEXT,
    "creatorId" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "promo_code_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "creator_bounty" (
    "id" TEXT NOT NULL,
    "promoCodeId" TEXT NOT NULL,
    "followerId" TEXT,
    "plan" "Plan" NOT NULL,
    "monthlyPayments" INTEGER NOT NULL DEFAULT 0,
    "yearlyPayments" INTEGER NOT NULL DEFAULT 0,
    "invoiceIds" TEXT[] DEFAULT ARRAY[]::TEXT[],
    "paymentIntentIds" TEXT[] DEFAULT ARRAY[]::TEXT[],
    "cardFingerprint" TEXT,
    "lastPaymentAt" TIMESTAMP(3),
    "earnedAt" TIMESTAMP(3),
    "payableAt" TIMESTAMP(3),
    "amountCents" INTEGER,
    "currency" TEXT NOT NULL DEFAULT 'usd',
    "heldAt" TIMESTAMP(3),
    "holdReason" TEXT,
    "paidAt" TIMESTAMP(3),
    "paidNote" TEXT,
    "paidById" TEXT,
    "cancelledAt" TIMESTAMP(3),
    "cancelReason" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "creator_bounty_pkey" PRIMARY KEY ("id")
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
CREATE TABLE "offer_view_daily" (
    "offerId" TEXT NOT NULL,
    "day" DATE NOT NULL,
    "placement" "OfferPlacement" NOT NULL,
    "count" INTEGER NOT NULL DEFAULT 0,

    CONSTRAINT "offer_view_daily_pkey" PRIMARY KEY ("offerId","day","placement")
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
    "currency" VARCHAR(3),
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
    "extraMaps" INTEGER NOT NULL DEFAULT 0,
    "grantedById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "plan_grant_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "plan_trial" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "plan" "Plan" NOT NULL,
    "startedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "endsAt" TIMESTAMP(3) NOT NULL,
    "weekNoticeAt" TIMESTAMP(3),
    "dayNoticeAt" TIMESTAMP(3),
    "endedAt" TIMESTAMP(3),
    "outcome" "TrialOutcome",

    CONSTRAINT "plan_trial_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "subscription_run" (
    "id" TEXT NOT NULL,
    "userId" TEXT,
    "stripeSubscriptionId" TEXT NOT NULL,
    "plan" "Plan" NOT NULL DEFAULT 'FREE',
    "interval" "BillingInterval",
    "startedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "paidAt" TIMESTAMP(3),
    "endedAt" TIMESTAMP(3),
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "subscription_run_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "deal_offer" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "percentOff" INTEGER NOT NULL,
    "sentAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "endsAt" TIMESTAMP(3) NOT NULL,
    "takenAt" TIMESTAMP(3),
    "plan" "Plan",
    "subscriptionRef" TEXT,

    CONSTRAINT "deal_offer_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "founding_place" (
    "id" TEXT NOT NULL,
    "userId" TEXT,
    "subscriptionRef" TEXT,
    "claimedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "holdUntil" TIMESTAMP(3),
    "paidAt" TIMESTAMP(3),
    "endedAt" TIMESTAMP(3),

    CONSTRAINT "founding_place_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "landmark_visit" (
    "mapId" TEXT NOT NULL,
    "landmarkId" TEXT NOT NULL,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "landmark_visit_pkey" PRIMARY KEY ("mapId","landmarkId")
);

-- CreateTable
CREATE TABLE "capital_visit" (
    "mapId" TEXT NOT NULL,
    "capitalKey" TEXT NOT NULL,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "capital_visit_pkey" PRIMARY KEY ("mapId","capitalKey")
);

-- CreateTable
CREATE TABLE "map_string" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "kind" "StringKind" NOT NULL DEFAULT 'VISITED',
    "fromCode" CHAR(2) NOT NULL,
    "toCode" CHAR(2) NOT NULL,
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "map_string_pkey" PRIMARY KEY ("id")
);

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

-- CreateTable
CREATE TABLE "shop_order" (
    "id" TEXT NOT NULL,
    "userId" TEXT,
    "status" "ShopOrderStatus" NOT NULL DEFAULT 'DRAFT',
    "productKey" TEXT NOT NULL,
    "variantId" INTEGER NOT NULL,
    "quantity" INTEGER NOT NULL,
    "layout" TEXT,
    "printFileId" TEXT,
    "recipient" JSONB,
    "giftNote" TEXT,
    "currency" TEXT NOT NULL DEFAULT 'gbp',
    "unitPence" INTEGER NOT NULL,
    "itemsPence" INTEGER NOT NULL,
    "postagePence" INTEGER NOT NULL,
    "totalPence" INTEGER NOT NULL,
    "costPence" INTEGER NOT NULL,
    "stripeSessionId" TEXT,
    "stripePaymentIntentId" TEXT,
    "printfulOrderId" TEXT,
    "printfulStatus" TEXT,
    "trackingNumber" TEXT,
    "trackingUrl" TEXT,
    "carrier" TEXT,
    "sendAttempts" INTEGER NOT NULL DEFAULT 0,
    "lastError" TEXT,
    "sendLockedUntil" TIMESTAMP(3),
    "paidAt" TIMESTAMP(3),
    "sentAt" TIMESTAMP(3),
    "shippedAt" TIMESTAMP(3),
    "endedAt" TIMESTAMP(3),
    "refundedAt" TIMESTAMP(3),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "shop_order_pkey" PRIMARY KEY ("id")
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

-- CreateTable
CREATE TABLE "referral_reward" (
    "id" TEXT NOT NULL,
    "referrerId" TEXT NOT NULL,
    "friendId" TEXT,
    "kind" "ReferralRewardKind" NOT NULL,
    "amountPence" INTEGER,
    "currency" VARCHAR(3),
    "planGrantId" TEXT,
    "appliedAt" TIMESTAMP(3),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "referral_reward_pkey" PRIMARY KEY ("id")
);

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
    "frontFont" TEXT NOT NULL DEFAULT 'block',
    "messageFont" TEXT NOT NULL DEFAULT 'script',
    "frontLines" TEXT[] DEFAULT ARRAY[]::TEXT[],
    "message" TEXT NOT NULL,
    "toName" TEXT,
    "fromName" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "postcard_pkey" PRIMARY KEY ("id")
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

-- CreateTable
CREATE TABLE "one_shot" (
    "id" TEXT NOT NULL,
    "mapId" TEXT NOT NULL,
    "itemKey" TEXT NOT NULL,
    "seenOn" DATE,
    "datePrecision" "DatePrecision",
    "countryCode" CHAR(2),
    "notes" TEXT,
    "source" "OneShotSource" NOT NULL DEFAULT 'MANUAL',
    "createdById" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "one_shot_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "one_shot_photo" (
    "oneShotId" TEXT NOT NULL,
    "photoId" TEXT NOT NULL,
    "position" INTEGER NOT NULL DEFAULT 0,

    CONSTRAINT "one_shot_photo_pkey" PRIMARY KEY ("oneShotId","photoId")
);

-- CreateTable
CREATE TABLE "one_shot_traveller" (
    "oneShotId" TEXT NOT NULL,
    "travellerId" TEXT NOT NULL,

    CONSTRAINT "one_shot_traveller_pkey" PRIMARY KEY ("oneShotId","travellerId")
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
CREATE INDEX "travel_map_deletedAt_idx" ON "travel_map"("deletedAt");

-- CreateIndex
CREATE UNIQUE INDEX "map_design_pictureId_key" ON "map_design"("pictureId");

-- CreateIndex
CREATE UNIQUE INDEX "traveller_portraitPictureId_key" ON "traveller"("portraitPictureId");

-- CreateIndex
CREATE INDEX "traveller_mapId_position_idx" ON "traveller"("mapId", "position");

-- CreateIndex
CREATE INDEX "traveller_userId_idx" ON "traveller"("userId");

-- CreateIndex
CREATE INDEX "traveller_portraitPhotoId_idx" ON "traveller"("portraitPhotoId");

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
CREATE INDEX "share_invite_travellerId_idx" ON "share_invite"("travellerId");

-- CreateIndex
CREATE UNIQUE INDEX "trip_shareCode_key" ON "trip"("shareCode");

-- CreateIndex
CREATE INDEX "trip_mapId_startDate_idx" ON "trip"("mapId", "startDate");

-- CreateIndex
CREATE INDEX "trip_endDate_idx" ON "trip"("endDate");

-- CreateIndex
CREATE INDEX "trip_coverPhotoId_idx" ON "trip"("coverPhotoId");

-- CreateIndex
CREATE INDEX "trip_createdById_idx" ON "trip"("createdById");

-- CreateIndex
CREATE UNIQUE INDEX "trip_mapId_copiedFromId_key" ON "trip"("mapId", "copiedFromId");

-- CreateIndex
CREATE UNIQUE INDEX "trip_mapId_importedFrom_key" ON "trip"("mapId", "importedFrom");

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
CREATE UNIQUE INDEX "photo_mapId_copiedFromId_key" ON "photo"("mapId", "copiedFromId");

-- CreateIndex
CREATE UNIQUE INDEX "photo_mapId_importedFrom_key" ON "photo"("mapId", "importedFrom");

-- CreateIndex
CREATE UNIQUE INDEX "photo_variant_mediaId_key" ON "photo_variant"("mediaId");

-- CreateIndex
CREATE INDEX "photo_landmark_landmarkId_idx" ON "photo_landmark"("landmarkId");

-- CreateIndex
CREATE INDEX "photo_landmark_mapId_landmarkId_idx" ON "photo_landmark"("mapId", "landmarkId");

-- CreateIndex
CREATE UNIQUE INDEX "moment_bucketItemId_key" ON "moment"("bucketItemId");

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
CREATE UNIQUE INDEX "moment_mapId_copiedFromId_key" ON "moment"("mapId", "copiedFromId");

-- CreateIndex
CREATE UNIQUE INDEX "moment_mapId_importedFrom_key" ON "moment"("mapId", "importedFrom");

-- CreateIndex
CREATE INDEX "bucket_item_mapId_position_idx" ON "bucket_item"("mapId", "position");

-- CreateIndex
CREATE INDEX "bucket_item_countryCode_idx" ON "bucket_item"("countryCode");

-- CreateIndex
CREATE INDEX "bucket_item_landmarkId_idx" ON "bucket_item"("landmarkId");

-- CreateIndex
CREATE INDEX "bucket_item_createdById_idx" ON "bucket_item"("createdById");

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
CREATE INDEX "moment_traveller_travellerId_idx" ON "moment_traveller"("travellerId");

-- CreateIndex
CREATE INDEX "moment_photo_photoId_idx" ON "moment_photo"("photoId");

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

-- CreateIndex
CREATE UNIQUE INDEX "media_item_key_key" ON "media_item"("key");

-- CreateIndex
CREATE INDEX "media_item_resource_idx" ON "media_item"("resource");

-- CreateIndex
CREATE INDEX "media_item_ownerId_createdAt_idx" ON "media_item"("ownerId", "createdAt");

-- CreateIndex
CREATE UNIQUE INDEX "avatar_media_item_mediaId_key" ON "avatar_media_item"("mediaId");

-- CreateIndex
CREATE UNIQUE INDEX "feedback_report_screenshotId_key" ON "feedback_report"("screenshotId");

-- CreateIndex
CREATE INDEX "feedback_report_status_createdAt_idx" ON "feedback_report"("status", "createdAt");

-- CreateIndex
CREATE INDEX "feedback_report_userId_idx" ON "feedback_report"("userId");

-- CreateIndex
CREATE INDEX "feedback_report_updatedById_idx" ON "feedback_report"("updatedById");

-- CreateIndex
CREATE INDEX "contact_form_createdAt_idx" ON "contact_form"("createdAt");

-- CreateIndex
CREATE INDEX "contact_form_imageKey_idx" ON "contact_form"("imageKey");

-- CreateIndex
CREATE INDEX "landmark_cover_photoId_landmarkId_idx" ON "landmark_cover"("photoId", "landmarkId");

-- CreateIndex
CREATE INDEX "landmark_cover_landmarkId_idx" ON "landmark_cover"("landmarkId");

-- CreateIndex
CREATE UNIQUE INDEX "friend_challenge_joinCode_key" ON "friend_challenge"("joinCode");

-- CreateIndex
CREATE INDEX "friend_challenge_createdById_idx" ON "friend_challenge"("createdById");

-- CreateIndex
CREATE INDEX "friend_challenge_settledAt_countedAt_idx" ON "friend_challenge"("settledAt", "countedAt");

-- CreateIndex
CREATE INDEX "friend_challenge_entry_userId_idx" ON "friend_challenge_entry"("userId");

-- CreateIndex
CREATE INDEX "friend_challenge_entry_mapId_idx" ON "friend_challenge_entry"("mapId");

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
CREATE UNIQUE INDEX "vs_group_joinCode_key" ON "vs_group"("joinCode");

-- CreateIndex
CREATE INDEX "vs_group_createdById_idx" ON "vs_group"("createdById");

-- CreateIndex
CREATE INDEX "vs_member_userId_idx" ON "vs_member"("userId");

-- CreateIndex
CREATE INDEX "vs_member_mapId_idx" ON "vs_member"("mapId");

-- CreateIndex
CREATE INDEX "goal_mapId_createdAt_idx" ON "goal"("mapId", "createdAt");

-- CreateIndex
CREATE INDEX "goal_createdById_idx" ON "goal"("createdById");

-- CreateIndex
CREATE UNIQUE INDEX "promo_code_code_key" ON "promo_code"("code");

-- CreateIndex
CREATE UNIQUE INDEX "promo_code_ownerId_key" ON "promo_code"("ownerId");

-- CreateIndex
CREATE INDEX "promo_code_createdById_idx" ON "promo_code"("createdById");

-- CreateIndex
CREATE INDEX "promo_code_creatorId_idx" ON "promo_code"("creatorId");

-- CreateIndex
CREATE UNIQUE INDEX "creator_bounty_followerId_key" ON "creator_bounty"("followerId");

-- CreateIndex
CREATE INDEX "creator_bounty_promoCodeId_createdAt_idx" ON "creator_bounty"("promoCodeId", "createdAt");

-- CreateIndex
CREATE INDEX "creator_bounty_paidById_idx" ON "creator_bounty"("paidById");

-- CreateIndex
CREATE UNIQUE INDEX "affiliate_offer_key_key" ON "affiliate_offer"("key");

-- CreateIndex
CREATE INDEX "offer_view_daily_day_idx" ON "offer_view_daily"("day");

-- CreateIndex
CREATE UNIQUE INDEX "subscription_stripeCustomerId_key" ON "subscription"("stripeCustomerId");

-- CreateIndex
CREATE UNIQUE INDEX "subscription_stripeSubscriptionId_key" ON "subscription"("stripeSubscriptionId");

-- CreateIndex
CREATE INDEX "plan_grant_userId_endsAt_idx" ON "plan_grant"("userId", "endsAt");

-- CreateIndex
CREATE INDEX "plan_grant_grantedById_idx" ON "plan_grant"("grantedById");

-- CreateIndex
CREATE INDEX "plan_trial_endsAt_idx" ON "plan_trial"("endsAt");

-- CreateIndex
CREATE UNIQUE INDEX "plan_trial_userId_plan_key" ON "plan_trial"("userId", "plan");

-- CreateIndex
CREATE UNIQUE INDEX "subscription_run_stripeSubscriptionId_key" ON "subscription_run"("stripeSubscriptionId");

-- CreateIndex
CREATE INDEX "subscription_run_userId_idx" ON "subscription_run"("userId");

-- CreateIndex
CREATE INDEX "subscription_run_paidAt_idx" ON "subscription_run"("paidAt");

-- CreateIndex
CREATE INDEX "deal_offer_userId_sentAt_idx" ON "deal_offer"("userId", "sentAt" DESC);

-- CreateIndex
CREATE UNIQUE INDEX "founding_place_userId_key" ON "founding_place"("userId");

-- CreateIndex
CREATE INDEX "landmark_visit_landmarkId_idx" ON "landmark_visit"("landmarkId");

-- CreateIndex
CREATE INDEX "landmark_visit_createdById_idx" ON "landmark_visit"("createdById");

-- CreateIndex
CREATE INDEX "capital_visit_createdById_idx" ON "capital_visit"("createdById");

-- CreateIndex
CREATE INDEX "map_string_createdById_idx" ON "map_string"("createdById");

-- CreateIndex
CREATE UNIQUE INDEX "map_string_mapId_kind_fromCode_toCode_key" ON "map_string"("mapId", "kind", "fromCode", "toCode");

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

-- CreateIndex
CREATE UNIQUE INDEX "shop_order_printFileId_key" ON "shop_order"("printFileId");

-- CreateIndex
CREATE UNIQUE INDEX "shop_order_stripeSessionId_key" ON "shop_order"("stripeSessionId");

-- CreateIndex
CREATE UNIQUE INDEX "shop_order_stripePaymentIntentId_key" ON "shop_order"("stripePaymentIntentId");

-- CreateIndex
CREATE UNIQUE INDEX "shop_order_printfulOrderId_key" ON "shop_order"("printfulOrderId");

-- CreateIndex
CREATE INDEX "shop_order_userId_createdAt_idx" ON "shop_order"("userId", "createdAt");

-- CreateIndex
CREATE INDEX "shop_order_status_createdAt_idx" ON "shop_order"("status", "createdAt");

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

-- CreateIndex
CREATE UNIQUE INDEX "referral_reward_friendId_key" ON "referral_reward"("friendId");

-- CreateIndex
CREATE UNIQUE INDEX "referral_reward_planGrantId_key" ON "referral_reward"("planGrantId");

-- CreateIndex
CREATE INDEX "referral_reward_referrerId_createdAt_idx" ON "referral_reward"("referrerId", "createdAt");

-- CreateIndex
CREATE UNIQUE INDEX "guess_game_code_key" ON "guess_game"("code");

-- CreateIndex
CREATE INDEX "guess_game_mapId_createdAt_idx" ON "guess_game"("mapId", "createdAt");

-- CreateIndex
CREATE INDEX "guess_game_createdById_idx" ON "guess_game"("createdById");

-- CreateIndex
CREATE UNIQUE INDEX "photo_show_code_key" ON "photo_show"("code");

-- CreateIndex
CREATE INDEX "photo_show_mapId_createdAt_idx" ON "photo_show"("mapId", "createdAt");

-- CreateIndex
CREATE INDEX "photo_show_createdById_idx" ON "photo_show"("createdById");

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

-- CreateIndex
CREATE INDEX "one_shot_countryCode_idx" ON "one_shot"("countryCode");

-- CreateIndex
CREATE INDEX "one_shot_createdById_idx" ON "one_shot"("createdById");

-- CreateIndex
CREATE UNIQUE INDEX "one_shot_mapId_itemKey_key" ON "one_shot"("mapId", "itemKey");

-- CreateIndex
CREATE INDEX "one_shot_photo_photoId_idx" ON "one_shot_photo"("photoId");

-- CreateIndex
CREATE INDEX "one_shot_traveller_travellerId_idx" ON "one_shot_traveller"("travellerId");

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
ALTER TABLE "travel_map" ADD CONSTRAINT "travel_map_homeCountryCode_fkey" FOREIGN KEY ("homeCountryCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_pictureId_fkey" FOREIGN KEY ("pictureId") REFERENCES "media_item"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_birthCountryCode_fkey" FOREIGN KEY ("birthCountryCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_favouriteCountryCode_fkey" FOREIGN KEY ("favouriteCountryCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_nationalityCode_fkey" FOREIGN KEY ("nationalityCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_homeCountryCode_fkey" FOREIGN KEY ("homeCountryCode") REFERENCES "country"("code") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_portraitPhotoId_fkey" FOREIGN KEY ("portraitPhotoId") REFERENCES "photo"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_portraitPictureId_fkey" FOREIGN KEY ("portraitPictureId") REFERENCES "media_item"("id") ON DELETE SET NULL ON UPDATE CASCADE;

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
ALTER TABLE "share_invite" ADD CONSTRAINT "share_invite_travellerId_fkey" FOREIGN KEY ("travellerId") REFERENCES "traveller"("id") ON DELETE CASCADE ON UPDATE CASCADE;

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
ALTER TABLE "moment" ADD CONSTRAINT "moment_bucketItemId_fkey" FOREIGN KEY ("bucketItemId") REFERENCES "bucket_item"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "bucket_item" ADD CONSTRAINT "bucket_item_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "bucket_item" ADD CONSTRAINT "bucket_item_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "bucket_item" ADD CONSTRAINT "bucket_item_landmarkId_fkey" FOREIGN KEY ("landmarkId") REFERENCES "landmark"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "bucket_item" ADD CONSTRAINT "bucket_item_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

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

-- AddForeignKey
ALTER TABLE "moment_traveller" ADD CONSTRAINT "moment_traveller_momentId_fkey" FOREIGN KEY ("momentId") REFERENCES "moment"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "moment_traveller" ADD CONSTRAINT "moment_traveller_travellerId_fkey" FOREIGN KEY ("travellerId") REFERENCES "traveller"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "moment_photo" ADD CONSTRAINT "moment_photo_momentId_fkey" FOREIGN KEY ("momentId") REFERENCES "moment"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "moment_photo" ADD CONSTRAINT "moment_photo_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "photo"("id") ON DELETE CASCADE ON UPDATE CASCADE;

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

-- AddForeignKey
ALTER TABLE "media_item" ADD CONSTRAINT "media_item_ownerId_fkey" FOREIGN KEY ("ownerId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "avatar_media_item" ADD CONSTRAINT "avatar_media_item_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "avatar_media_item" ADD CONSTRAINT "avatar_media_item_mediaId_fkey" FOREIGN KEY ("mediaId") REFERENCES "media_item"("id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "feedback_report" ADD CONSTRAINT "feedback_report_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "feedback_report" ADD CONSTRAINT "feedback_report_screenshotId_fkey" FOREIGN KEY ("screenshotId") REFERENCES "media_item"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "feedback_report" ADD CONSTRAINT "feedback_report_updatedById_fkey" FOREIGN KEY ("updatedById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_cover" ADD CONSTRAINT "landmark_cover_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_cover" ADD CONSTRAINT "landmark_cover_landmarkId_fkey" FOREIGN KEY ("landmarkId") REFERENCES "landmark"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_cover" ADD CONSTRAINT "landmark_cover_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "photo"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_cover" ADD CONSTRAINT "landmark_cover_photoId_landmarkId_fkey" FOREIGN KEY ("photoId", "landmarkId") REFERENCES "photo_landmark"("photoId", "landmarkId") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_entry" ADD CONSTRAINT "friend_challenge_entry_challengeId_fkey" FOREIGN KEY ("challengeId") REFERENCES "friend_challenge"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_entry" ADD CONSTRAINT "friend_challenge_entry_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "friend_challenge_entry" ADD CONSTRAINT "friend_challenge_entry_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE SET NULL ON UPDATE CASCADE;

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

-- AddForeignKey
ALTER TABLE "vs_group" ADD CONSTRAINT "vs_group_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "vs_member" ADD CONSTRAINT "vs_member_groupId_fkey" FOREIGN KEY ("groupId") REFERENCES "vs_group"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "vs_member" ADD CONSTRAINT "vs_member_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "vs_member" ADD CONSTRAINT "vs_member_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "badge_award" ADD CONSTRAINT "badge_award_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "goal" ADD CONSTRAINT "goal_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "goal" ADD CONSTRAINT "goal_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "promo_code" ADD CONSTRAINT "promo_code_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "promo_code" ADD CONSTRAINT "promo_code_ownerId_fkey" FOREIGN KEY ("ownerId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "promo_code" ADD CONSTRAINT "promo_code_creatorId_fkey" FOREIGN KEY ("creatorId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "creator_bounty" ADD CONSTRAINT "creator_bounty_promoCodeId_fkey" FOREIGN KEY ("promoCodeId") REFERENCES "promo_code"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "creator_bounty" ADD CONSTRAINT "creator_bounty_followerId_fkey" FOREIGN KEY ("followerId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "creator_bounty" ADD CONSTRAINT "creator_bounty_paidById_fkey" FOREIGN KEY ("paidById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "affiliate_offer" ADD CONSTRAINT "affiliate_offer_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "offer_click_daily" ADD CONSTRAINT "offer_click_daily_offerId_fkey" FOREIGN KEY ("offerId") REFERENCES "affiliate_offer"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "offer_view_daily" ADD CONSTRAINT "offer_view_daily_offerId_fkey" FOREIGN KEY ("offerId") REFERENCES "affiliate_offer"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "subscription" ADD CONSTRAINT "subscription_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "plan_grant" ADD CONSTRAINT "plan_grant_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "plan_grant" ADD CONSTRAINT "plan_grant_grantedById_fkey" FOREIGN KEY ("grantedById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "plan_trial" ADD CONSTRAINT "plan_trial_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "subscription_run" ADD CONSTRAINT "subscription_run_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "deal_offer" ADD CONSTRAINT "deal_offer_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "founding_place" ADD CONSTRAINT "founding_place_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_visit" ADD CONSTRAINT "landmark_visit_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_visit" ADD CONSTRAINT "landmark_visit_landmarkId_fkey" FOREIGN KEY ("landmarkId") REFERENCES "landmark"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "landmark_visit" ADD CONSTRAINT "landmark_visit_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "capital_visit" ADD CONSTRAINT "capital_visit_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "capital_visit" ADD CONSTRAINT "capital_visit_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_string" ADD CONSTRAINT "map_string_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_string" ADD CONSTRAINT "map_string_fromCode_fkey" FOREIGN KEY ("fromCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_string" ADD CONSTRAINT "map_string_toCode_fkey" FOREIGN KEY ("toCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "map_string" ADD CONSTRAINT "map_string_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "gift_code" ADD CONSTRAINT "gift_code_buyerId_fkey" FOREIGN KEY ("buyerId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "gift_code" ADD CONSTRAINT "gift_code_redeemedById_fkey" FOREIGN KEY ("redeemedById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "gift_code" ADD CONSTRAINT "gift_code_grantId_fkey" FOREIGN KEY ("grantId") REFERENCES "plan_grant"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "shop_order" ADD CONSTRAINT "shop_order_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "shop_order" ADD CONSTRAINT "shop_order_printFileId_fkey" FOREIGN KEY ("printFileId") REFERENCES "media_item"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "app_event" ADD CONSTRAINT "app_event_actorId_fkey" FOREIGN KEY ("actorId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "app_event" ADD CONSTRAINT "app_event_targetId_fkey" FOREIGN KEY ("targetId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "referral_reward" ADD CONSTRAINT "referral_reward_referrerId_fkey" FOREIGN KEY ("referrerId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "referral_reward" ADD CONSTRAINT "referral_reward_friendId_fkey" FOREIGN KEY ("friendId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "referral_reward" ADD CONSTRAINT "referral_reward_planGrantId_fkey" FOREIGN KEY ("planGrantId") REFERENCES "plan_grant"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "guess_game" ADD CONSTRAINT "guess_game_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "guess_game" ADD CONSTRAINT "guess_game_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo_show" ADD CONSTRAINT "photo_show_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "photo_show" ADD CONSTRAINT "photo_show_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "postcard" ADD CONSTRAINT "postcard_senderId_fkey" FOREIGN KEY ("senderId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "postcard" ADD CONSTRAINT "postcard_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "postcard" ADD CONSTRAINT "postcard_landmarkId_fkey" FOREIGN KEY ("landmarkId") REFERENCES "landmark"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "postcard" ADD CONSTRAINT "postcard_pictureId_fkey" FOREIGN KEY ("pictureId") REFERENCES "media_item"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "guess_play" ADD CONSTRAINT "guess_play_gameId_fkey" FOREIGN KEY ("gameId") REFERENCES "guess_game"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "flight" ADD CONSTRAINT "flight_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "flight" ADD CONSTRAINT "flight_tripId_fkey" FOREIGN KEY ("tripId") REFERENCES "trip"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "flight" ADD CONSTRAINT "flight_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot" ADD CONSTRAINT "one_shot_mapId_fkey" FOREIGN KEY ("mapId") REFERENCES "travel_map"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot" ADD CONSTRAINT "one_shot_countryCode_fkey" FOREIGN KEY ("countryCode") REFERENCES "country"("code") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot" ADD CONSTRAINT "one_shot_createdById_fkey" FOREIGN KEY ("createdById") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot_photo" ADD CONSTRAINT "one_shot_photo_oneShotId_fkey" FOREIGN KEY ("oneShotId") REFERENCES "one_shot"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot_photo" ADD CONSTRAINT "one_shot_photo_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "photo"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot_traveller" ADD CONSTRAINT "one_shot_traveller_oneShotId_fkey" FOREIGN KEY ("oneShotId") REFERENCES "one_shot"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "one_shot_traveller" ADD CONSTRAINT "one_shot_traveller_travellerId_fkey" FOREIGN KEY ("travellerId") REFERENCES "traveller"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- CHECK constraints (82), by table

-- user
ALTER TABLE "user" ADD CONSTRAINT "user_role_known" CHECK ("role" IN ('USER', 'ADMIN', 'DEVELOPER'));

-- affiliate_offer
ALTER TABLE "affiliate_offer" ADD CONSTRAINT "affiliate_offer_dates_in_order" CHECK ("startsAt" IS NULL OR "endsAt" IS NULL OR "endsAt" >= "startsAt");
ALTER TABLE "affiliate_offer" ADD CONSTRAINT "affiliate_offer_has_placement" CHECK (coalesce(cardinality("placements"), 0) > 0);
ALTER TABLE "affiliate_offer" ADD CONSTRAINT "affiliate_offer_weight_range" CHECK ("weight" BETWEEN 1 AND 100);

-- bucket_item
ALTER TABLE "bucket_item" ADD CONSTRAINT "bucket_item_title" CHECK (char_length("title") BETWEEN 1 AND 120);

-- capital_visit
ALTER TABLE "capital_visit" ADD CONSTRAINT "capital_visit_key" CHECK ("capitalKey" ~ '^Q[1-9][0-9]*$');

-- creator_bounty
ALTER TABLE "creator_bounty" ADD CONSTRAINT "creator_bounty_shape" CHECK (
  "plan" IN ('REGULAR', 'PREMIUM')
  AND "monthlyPayments" >= 0 AND "yearlyPayments" >= 0
  AND ("earnedAt" IS NULL) = ("payableAt" IS NULL)
  AND ("earnedAt" IS NULL) = ("amountCents" IS NULL)
  AND ("amountCents" IS NULL OR "amountCents" > 0)
  AND ("paidAt" IS NULL OR "earnedAt" IS NOT NULL)
  AND ("paidAt" IS NULL OR "cancelledAt" IS NULL)
  AND ("cancelledAt" IS NULL) = ("cancelReason" IS NULL)
  AND ("heldAt" IS NULL OR "holdReason" IS NOT NULL)
);

-- deal_offer
ALTER TABLE "deal_offer" ADD CONSTRAINT "deal_offer_shape" CHECK (
  "percentOff" BETWEEN 1 AND 99
  AND "endsAt" > "sentAt"
  AND ("takenAt" IS NULL) = ("plan" IS NULL)
  AND ("plan" IS NULL OR "plan" <> 'FREE')
  AND ("subscriptionRef" IS NULL OR "takenAt" IS NOT NULL)
);

-- feedback_report
ALTER TABLE "feedback_report" ADD CONSTRAINT "feedback_report_closed" CHECK (("status" IN ('DONE', 'WONT_DO')) = ("closedAt" IS NOT NULL));

-- flight
ALTER TABLE "flight" ADD CONSTRAINT "flight_airports" CHECK ("fromAirport" ~ '^[A-Z]{3}$' AND "toAirport" ~ '^[A-Z]{3}$' AND "fromAirport" <> "toAirport" AND "distanceKm" >= 0);

-- founding_place
ALTER TABLE "founding_place" ADD CONSTRAINT "founding_place_ended_after_paid" CHECK ("endedAt" IS NULL OR "paidAt" IS NOT NULL);

-- friend_challenge
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_dates_both_or_neither" CHECK (("startsOn" IS NULL) = ("endsOn" IS NULL));
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_dates_in_order" CHECK ("endsOn" - "startsOn" BETWEEN 0 AND 730);
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_one_shot_list" CHECK ("oneShotList" IS NULL OR "oneShotList" IN ('WILDLIFE', 'WONDERS', 'JOURNEYS'));
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_result_name" CHECK ("resultName" IS NULL OR char_length("resultName") BETWEEN 1 AND 30);
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_target_range" CHECK ("target" IS NULL OR "target" BETWEEN 1 AND 1000000);
ALTER TABLE "friend_challenge" ADD CONSTRAINT "friend_challenge_title_length" CHECK (char_length("title") BETWEEN 1 AND 80);

-- friend_challenge_item
ALTER TABLE "friend_challenge_item" ADD CONSTRAINT "friend_challenge_item_title" CHECK (char_length("title") BETWEEN 1 AND 80);

-- friend_challenge_proof
ALTER TABLE "friend_challenge_proof" ADD CONSTRAINT "friend_challenge_proof_note" CHECK ("note" IS NULL OR char_length("note") <= 200);
ALTER TABLE "friend_challenge_proof" ADD CONSTRAINT "friend_challenge_proof_shape" CHECK (
  ("itemId" IS NOT NULL AND "amount" IS NULL) OR ("itemId" IS NULL AND "amount" BETWEEN 1 AND 10000)
);

-- friend_challenge_result
ALTER TABLE "friend_challenge_result" ADD CONSTRAINT "friend_challenge_result_medal" CHECK ("medal" IS NULL OR "medal" IN ('GOLD', 'SILVER', 'BRONZE'));

-- gift_code
ALTER TABLE "gift_code" ADD CONSTRAINT "gift_code_paid_before_redeemed" CHECK ("redeemedAt" IS NULL OR "paidAt" IS NOT NULL);
ALTER TABLE "gift_code" ADD CONSTRAINT "gift_code_shape" CHECK (
  "plan" IN ('REGULAR', 'PREMIUM') AND "months" BETWEEN 1 AND 24 AND "amountPence" > 0
);

-- goal
ALTER TABLE "goal" ADD CONSTRAINT "goal_shape" CHECK (
  ("kind" IN ('COUNTRY_COUNT', 'LANDMARK_COUNT') AND "target" > 0 AND "region" IS NULL
     AND coalesce(cardinality("countryCodes"), 0) = 0)
  OR ("kind" = 'COUNTRY_LIST' AND "target" IS NULL AND "region" IS NULL
     AND coalesce(cardinality("countryCodes"), 0) > 0)
  OR ("kind" = 'REGION' AND "target" IS NULL AND "region" IS NOT NULL
     AND coalesce(cardinality("countryCodes"), 0) = 0)
);

-- guess_play
ALTER TABLE "guess_play" ADD CONSTRAINT "guess_play_score" CHECK ("score" >= 0);

-- map_design
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_colours" CHECK (
  ("namesColour" IS NULL OR "namesColour" ~ '^#[0-9a-f]{6}$')
  AND ("gridColour" IS NULL OR "gridColour" ~ '^#[0-9a-f]{6}$')
  AND jsonb_typeof("countryColours") = 'object'
);
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_hover_colour" CHECK (
  "hoverColour" IS NULL OR "hoverColour" ~ '^#[0-9a-f]{6}$'
);
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_planned_string_colour" CHECK (
  "plannedStringColour" IS NULL OR "plannedStringColour" ~ '^#[0-9a-f]{6}([0-9a-f]{2})?$'
);
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_planned_string_twist_colour" CHECK (
  "plannedStringTwistColour" IS NULL OR "plannedStringTwistColour" ~ '^#[0-9a-f]{6}$'
);
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_string_colour" CHECK (
  "stringColour" IS NULL OR "stringColour" ~ '^#[0-9a-f]{6}([0-9a-f]{2})?$'
);
ALTER TABLE "map_design" ADD CONSTRAINT "map_design_string_twist_colour" CHECK (
  "stringTwistColour" IS NULL OR "stringTwistColour" ~ '^#[0-9a-f]{6}$'
);

-- map_pin
ALTER TABLE "map_pin" ADD CONSTRAINT "map_pin_position" CHECK ("latitude" BETWEEN -90 AND 90 AND "longitude" BETWEEN -180 AND 180);

-- map_pin_visit
ALTER TABLE "map_pin_visit" ADD CONSTRAINT "map_pin_visit_date_and_precision" CHECK (("visitedOn" IS NULL) = ("datePrecision" IS NULL));

-- map_string
ALTER TABLE "map_string" ADD CONSTRAINT "map_string_order" CHECK ("fromCode" < "toCode");

-- moment
ALTER TABLE "moment" ADD CONSTRAINT "moment_bucket_kind" CHECK (("bucketItemId" IS NOT NULL) = ("kind" = 'BUCKET_LIST'));
ALTER TABLE "moment" ADD CONSTRAINT "moment_date_and_precision" CHECK (("happenedOn" IS NULL) = ("datePrecision" IS NULL));
ALTER TABLE "moment" ADD CONSTRAINT "moment_people_met" CHECK (cardinality("peopleMet") <= 20);
ALTER TABLE "moment" ADD CONSTRAINT "moment_spot" CHECK (
  ("latitude" IS NULL) = ("longitude" IS NULL)
  AND ("latitude" IS NULL OR ("latitude" BETWEEN -90 AND 90 AND "longitude" BETWEEN -180 AND 180))
  AND ("latitude" IS NOT NULL OR NOT "spotShared")
);
ALTER TABLE "moment" ADD CONSTRAINT "moment_uk_nation" CHECK ("ukNation" IS NULL OR "ukNation" IN ('XE', 'XC', 'XW', 'XI'));

-- offer_click_daily
ALTER TABLE "offer_click_daily" ADD CONSTRAINT "offer_click_daily_count_not_negative" CHECK ("count" >= 0);

-- one_shot
ALTER TABLE "one_shot" ADD CONSTRAINT "one_shot_date_and_precision" CHECK (("seenOn" IS NULL) = ("datePrecision" IS NULL));

-- photo
ALTER TABLE "photo" ADD CONSTRAINT "photo_position_valid" CHECK (
    ("latitude" IS NULL AND "longitude" IS NULL)
    OR ("latitude" IS NOT NULL AND "longitude" IS NOT NULL
        AND "latitude" BETWEEN -90 AND 90 AND "longitude" BETWEEN -180 AND 180)
  );
ALTER TABLE "photo" ADD CONSTRAINT "photo_tags" CHECK (cardinality("tags") <= 20);
ALTER TABLE "photo" ADD CONSTRAINT "photo_uk_nation" CHECK ("ukNation" IS NULL OR "ukNation" IN ('XE', 'XC', 'XW', 'XI'));
ALTER TABLE "photo" ADD CONSTRAINT "photo_video_duration" CHECK (("kind" = 'VIDEO') = ("durationS" IS NOT NULL) AND ("durationS" IS NULL OR "durationS" BETWEEN 1 AND 600));
ALTER TABLE "photo" ADD CONSTRAINT "photo_video_no_location" CHECK ("kind" <> 'VIDEO' OR ("latitude" IS NULL AND "longitude" IS NULL));
ALTER TABLE "photo" ADD CONSTRAINT "photo_video_stream" CHECK (
  ("kind" = 'VIDEO') = ("streamUid" IS NOT NULL)
  AND ("streamUid" IS NULL) = ("videoState" IS NULL)
  AND ("streamUid" IS NULL) = ("videoBytes" IS NULL)
);

-- photo_landmark
ALTER TABLE "photo_landmark" ADD CONSTRAINT "photo_landmark_confirmed_at" CHECK ("confirmed" = ("confirmedAt" IS NOT NULL));
ALTER TABLE "photo_landmark" ADD CONSTRAINT "photo_landmark_manual_confirmed" CHECK ("source" <> 'MANUAL' OR "confirmed");

-- photo_show
ALTER TABLE "photo_show" ADD CONSTRAINT "photo_show_photos" CHECK ("photoIds" IS NOT NULL AND cardinality("photoIds") BETWEEN 1 AND 500);
ALTER TABLE "photo_show" ADD CONSTRAINT "photo_show_seconds" CHECK ("seconds" IN (3, 5, 8));

-- plan_grant
ALTER TABLE "plan_grant" ADD CONSTRAINT "plan_grant_extra_maps_not_negative" CHECK ("extraMaps" >= 0);

-- plan_trial
ALTER TABLE "plan_trial" ADD CONSTRAINT "plan_trial_ended" CHECK ((("endedAt" IS NULL) = ("outcome" IS NULL)) AND ("endedAt" IS NULL OR "endedAt" >= "startedAt"));
ALTER TABLE "plan_trial" ADD CONSTRAINT "plan_trial_paid_plan" CHECK ("plan" <> 'FREE' AND "endsAt" > "startedAt");

-- postcard
ALTER TABLE "postcard" ADD CONSTRAINT "postcard_message" CHECK (char_length("message") BETWEEN 1 AND 400);

-- profile
ALTER TABLE "profile" ADD CONSTRAINT "profile_currency" CHECK ("currency" IS NULL OR "currency" IN ('gbp', 'usd', 'eur', 'cad', 'aud'));
ALTER TABLE "profile" ADD CONSTRAINT "profile_invite_offer" CHECK (
  ("inviteOfferPlan" IS NULL) = ("inviteOfferEndsAt" IS NULL)
  AND ("inviteOfferPlan" IS NULL OR "inviteOfferPlan" <> 'FREE')
);
ALTER TABLE "profile" ADD CONSTRAINT "profile_offer_emails_answer" CHECK (
  ("offerEmailsAt" IS NULL) = ("offerEmailsVia" IS NULL)
  AND ("offerEmailsVia" IS NULL OR "offerEmailsVia" IN ('sign-up', 'account', 'unsubscribe'))
);

-- promo_code
ALTER TABLE "promo_code" ADD CONSTRAINT "promo_code_format" CHECK ("code" ~ '^[A-Z0-9]{3,24}$');
ALTER TABLE "promo_code" ADD CONSTRAINT "promo_code_free_plan" CHECK ("freePlan" IS NULL OR "freePlan" IN ('REGULAR', 'PREMIUM'));
ALTER TABLE "promo_code" ADD CONSTRAINT "promo_code_max_uses_positive" CHECK ("maxUses" IS NULL OR "maxUses" > 0);

-- referral_reward
ALTER TABLE "referral_reward" ADD CONSTRAINT "referral_reward_currency" CHECK ("currency" IS NULL OR "currency" IN ('gbp', 'usd', 'eur', 'cad', 'aud'));
ALTER TABLE "referral_reward" ADD CONSTRAINT "referral_reward_shape" CHECK (
  ("kind" = 'CREDIT' AND "amountPence" > 0 AND "planGrantId" IS NULL)
  OR ("kind" = 'GRANT' AND "amountPence" IS NULL)
  OR ("kind" = 'CAPPED' AND "amountPence" IS NULL AND "planGrantId" IS NULL)
);

-- share_invite
ALTER TABLE "share_invite" ADD CONSTRAINT "share_invite_co_owner" CHECK (
  ("role" = 'CO_OWNER') = ("travellerId" IS NOT NULL)
  AND ("role" <> 'CO_OWNER' OR "mapId" IS NOT NULL)
);
ALTER TABLE "share_invite" ADD CONSTRAINT "share_invite_one_target" CHECK (("mapId" IS NULL) <> ("tripId" IS NULL));

-- shop_order
ALTER TABLE "shop_order" ADD CONSTRAINT "shop_order_amounts" CHECK ("quantity" BETWEEN 1 AND 50 AND "unitPence" > 0 AND "postagePence" >= 0 AND "costPence" >= 0 AND "itemsPence" = "unitPence" * "quantity" AND "totalPence" = "itemsPence" + "postagePence");

-- subscription
ALTER TABLE "subscription" ADD CONSTRAINT "subscription_currency" CHECK ("currency" IS NULL OR "currency" IN ('gbp', 'usd', 'eur', 'cad', 'aud'));
ALTER TABLE "subscription" ADD CONSTRAINT "subscription_extra_maps_not_negative" CHECK ("extraMaps" >= 0);

-- subscription_run
ALTER TABLE "subscription_run" ADD CONSTRAINT "subscription_run_order" CHECK (("paidAt" IS NULL OR "paidAt" >= "startedAt") AND ("endedAt" IS NULL OR "endedAt" >= "startedAt"));

-- travel_copy_request
ALTER TABLE "travel_copy_request" ADD CONSTRAINT "travel_copy_maps_differ" CHECK ("fromMapId" <> "toMapId");

-- travel_map
ALTER TABLE "travel_map" ADD CONSTRAINT "travel_map_bin_not_default" CHECK ("deletedAt" IS NULL OR NOT "isDefault");
ALTER TABLE "travel_map" ADD CONSTRAINT "travel_map_default_owner" CHECK (
    ("isDefault" AND "defaultForOwnerId" IS NOT NULL AND "defaultForOwnerId" = "ownerId")
    OR (NOT "isDefault" AND "defaultForOwnerId" IS NULL)
  );
ALTER TABLE "travel_map" ADD CONSTRAINT "travel_map_season_style" CHECK (("seasonStyle" IS NULL) = ("seasonStyleUntil" IS NULL));
ALTER TABLE "travel_map" ADD CONSTRAINT "travel_map_visited_colour" CHECK (
  "visitedColour" IS NULL OR "visitedColour" ~ '^#[0-9a-f]{6}$'
);

-- traveller
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_birth_date" CHECK ("birthDate" IS NULL OR "birthDate" >= DATE '1900-01-01');
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_portrait" CHECK (
  ("portraitFocusX" IS NULL OR "portraitFocusX" BETWEEN 0 AND 1)
  AND ("portraitFocusY" IS NULL OR "portraitFocusY" BETWEEN 0 AND 1)
  AND ("portraitZoom" IS NULL OR "portraitZoom" BETWEEN 1 AND 4)
  AND ("portraitPhotoId" IS NULL OR ("portraitFocusX" IS NOT NULL AND "portraitFocusY" IS NOT NULL AND "portraitZoom" IS NOT NULL))
);
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_portrait_picture" CHECK (
  ("portraitPictureId" IS NULL OR "portraitPhotoId" IS NULL)
  AND ("portraitPictureId" IS NULL OR ("portraitFocusX" IS NOT NULL AND "portraitFocusY" IS NOT NULL AND "portraitZoom" IS NOT NULL))
);
ALTER TABLE "traveller" ADD CONSTRAINT "traveller_signature" CHECK ("signature" IS NULL OR char_length("signature") BETWEEN 1 AND 20000);

-- trip
ALTER TABLE "trip" ADD CONSTRAINT "trip_companions" CHECK (cardinality("companions") <= 20);
ALTER TABLE "trip" ADD CONSTRAINT "trip_dates_in_order" CHECK ("startDate" IS NULL OR "endDate" IS NULL OR "endDate" >= "startDate");

-- trip_stop
ALTER TABLE "trip_stop" ADD CONSTRAINT "trip_stop_dates_in_order" CHECK ("arriveOn" IS NULL OR "leaveOn" IS NULL OR "leaveOn" >= "arriveOn");
ALTER TABLE "trip_stop" ADD CONSTRAINT "trip_stop_uk_nation" CHECK ("ukNation" IS NULL OR "ukNation" IN ('XE', 'XC', 'XW', 'XI'));
