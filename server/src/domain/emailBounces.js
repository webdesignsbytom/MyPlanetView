// Bounces and spam reports from Resend's webhook (docs/API.md "Bounces"): thin queries.
import { prisma } from '../prisma.js';

/** The accounts with one of these addresses (better-auth keeps them lower-case): ids and addresses. */
export const findUsersByEmails = (emails) =>
  emails.length ? prisma.user.findMany({ where: { email: { in: emails } }, select: { id: true, email: true } }) : Promise.resolve([]);

/** Note an account's address as bouncing for good: the address itself, so a new one starts clean. */
export const markEmailBouncedInDB = (userId, email, at) =>
  prisma.user.update({ where: { id: userId }, data: { bouncedEmail: email, bouncedEmailAt: at }, select: { id: true } });

/**
 * A spam report: every email someone can stop is switched off (the profile made if it's missing),
 * and the answer on special offers is kept with when and `via` (utils/offerEmails.js).
 */
export function turnOffOptionalEmailsInDB(userId, { at, via }) {
  const data = { onThisDayEmails: false, tripShareEmails: false, offerEmails: false, offerEmailsAt: at, offerEmailsVia: via };
  return prisma.profile.upsert({ where: { userId }, create: { userId, ...data }, update: data, select: { id: true } });
}

/** The account's address and the one that bounced, for the account page. */
export const findBounceState = (userId) =>
  prisma.user.findUnique({ where: { id: userId }, select: { email: true, bouncedEmail: true } });
