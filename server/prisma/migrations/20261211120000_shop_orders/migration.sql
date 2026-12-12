-- The print shop (docs/API.md "The print shop"; JOBS.md job 20; 11 Dec 2026, the user's wish):
-- things printed with the customer's own picture and posted by Printful

-- CreateEnum
CREATE TYPE "ShopOrderStatus" AS ENUM ('DRAFT', 'PAID', 'SENT', 'SHIPPED', 'FAILED', 'CANCELLED', 'REFUNDED');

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

-- AddForeignKey
ALTER TABLE "shop_order" ADD CONSTRAINT "shop_order_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "shop_order" ADD CONSTRAINT "shop_order_printFileId_fkey" FOREIGN KEY ("printFileId") REFERENCES "media_item"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- One to 50 of a thing, never a negative amount, and the total is the items and the postage
ALTER TABLE "shop_order" ADD CONSTRAINT "shop_order_amounts" CHECK ("quantity" BETWEEN 1 AND 50 AND "unitPence" > 0 AND "postagePence" >= 0 AND "costPence" >= 0 AND "itemsPence" = "unitPence" * "quantity" AND "totalPence" = "itemsPence" + "postagePence");
