-- AlterTable
ALTER TABLE "gift_code" ADD COLUMN     "paymentPendingAt" TIMESTAMP(3);

-- AlterTable
ALTER TABLE "shop_order" ADD COLUMN     "paymentPendingAt" TIMESTAMP(3);

