import { prisma } from '../prisma.js';

// Profile (minimal: one row per user, username)

export const findProfileByUserId = (userId) =>
  prisma.profile.findUnique({ where: { userId } });

// Map viewing preferences (null when never saved)
export const findMapSettings = async (userId) =>
  (await prisma.profile.findUnique({ where: { userId }, select: { mapSettings: true } }))?.mapSettings ?? null;

/** Saves the settings, creating the Profile row if it's missing. */
export const saveMapSettings = (userId, mapSettings) =>
  prisma.profile.upsert({
    where: { userId },
    update: { mapSettings },
    create: { userId, mapSettings },
    select: { mapSettings: true },
  });

// Leaving (docs/API.md, "Leaving"): what to do with the account's maps and photos

/** `{ leavingPlan, leavingPlanAt }`, or null when there's no profile row. */
export const findLeavingPlan = (userId) =>
  prisma.profile.findUnique({ where: { userId }, select: { leavingPlan: true, leavingPlanAt: true } });

/** Store a checked leaving plan with the time it was saved (creating the Profile row if it's missing). */
export const saveLeavingPlan = (userId, leavingPlan, leavingPlanAt = new Date()) =>
  prisma.profile.upsert({
    where: { userId },
    update: { leavingPlan, leavingPlanAt },
    create: { userId, leavingPlan, leavingPlanAt },
    select: { leavingPlan: true, leavingPlanAt: true },
  });

export const upsertProfileUsername = (userId, username) =>
  prisma.profile.upsert({
    where: { userId },
    update: { username },
    create: { userId, username },
  });

/**
 * Special offers emails (utils/offerEmails.js): yes or no, with when and where it was said,
 * creating the Profile row if missing.
 */
export const saveOfferEmails = (userId, offerEmails, via, at = new Date()) =>
  prisma.profile.upsert({
    where: { userId },
    update: { offerEmails, offerEmailsAt: at, offerEmailsVia: via },
    create: { userId, offerEmails, offerEmailsAt: at, offerEmailsVia: via },
    select: { offerEmails: true, offerEmailsAt: true, offerEmailsVia: true },
  });

/**
 * The sign-up's terms box (utils/termsAgreement.js): when it was ticked and the terms' version
 * its page showed (or null), kept once by the sign-up's after hook, creating the Profile row if
 * missing.
 */
export const saveTermsAgreement = (userId, termsVersion, at = new Date()) =>
  prisma.profile.upsert({
    where: { userId },
    update: { termsAgreedAt: at, termsVersion },
    create: { userId, termsAgreedAt: at, termsVersion },
    select: { termsAgreedAt: true, termsVersion: true },
  });

/**
 * How a new account found us (docs/API.md "Where sign-ups come from"; utils/signupSources.js,
 * already cleaned): kept once, by the sign-up's after hook, creating the Profile row if missing.
 */
export const saveSignupSource = (userId, signupSource) =>
  prisma.profile.upsert({
    where: { userId },
    update: { signupSource },
    create: { userId, signupSource },
    select: { signupSource: true },
  });

/**
 * The currency an account sees prices in until it's billed (docs/API.md "Prices in your
 * currency"), lower case, or null.
 */
export const findProfileCurrency = async (userId) =>
  (await prisma.profile.findUnique({ where: { userId }, select: { currency: true } }))?.currency ?? null;

/** Keep the currency an account sees prices in (lower case), creating the Profile row if missing. */
export const saveProfileCurrency = (userId, currency) =>
  prisma.profile.upsert({
    where: { userId },
    update: { currency },
    create: { userId, currency },
    select: { currency: true },
  });
