-- Free trials of the paid plans (docs/API.md "Free trials"; 7 Dec 2026)

-- CreateTable
CREATE TABLE "plan_trial" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "plan" "Plan" NOT NULL,
    "startedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "endsAt" TIMESTAMP(3) NOT NULL,
    "grantId" TEXT,
    "weekNoticeAt" TIMESTAMP(3),
    "dayNoticeAt" TIMESTAMP(3),

    CONSTRAINT "plan_trial_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "plan_trial_grantId_key" ON "plan_trial"("grantId");

-- CreateIndex
CREATE INDEX "plan_trial_endsAt_idx" ON "plan_trial"("endsAt");

-- CreateIndex
CREATE UNIQUE INDEX "plan_trial_userId_plan_key" ON "plan_trial"("userId", "plan");

-- AddForeignKey
ALTER TABLE "plan_trial" ADD CONSTRAINT "plan_trial_userId_fkey" FOREIGN KEY ("userId") REFERENCES "user"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "plan_trial" ADD CONSTRAINT "plan_trial_grantId_fkey" FOREIGN KEY ("grantId") REFERENCES "plan_grant"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- A trial is of a paid plan, and ends after it starts
ALTER TABLE "plan_trial" ADD CONSTRAINT "plan_trial_paid_plan" CHECK ("plan" <> 'FREE' AND "endsAt" > "startedAt");
