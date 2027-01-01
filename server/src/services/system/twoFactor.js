// Two-step sign-in's database side (its rules are in utils/twoFactor.js): the signed-in account as
// the database has it now, the guard before every /two-factor/ route, forgetting an account's
// sessions a code didn't open once one does, and the admin users page's reset for a lost app.
import { APIError, getSessionFromCtx } from 'better-auth/api';
import { deleteSessionCookie } from 'better-auth/cookies';
import { prisma } from '../../prisma.js';
import { SECOND_STEP_PATHS, TWO_FACTOR_MESSAGES, twoFactorRefusal } from '../../utils/twoFactor.js';

/** The account behind a request (its role, whether the app is on, and its session's stamp), or null. */
async function signedInAccount(ctx) {
  const signedIn = await getSessionFromCtx(ctx).catch(() => null);
  const userId = signedIn?.user?.id;
  const sessionId = signedIn?.session?.id;
  if (!userId || !sessionId) return null;
  const [account, session] = await Promise.all([
    prisma.user.findUnique({ where: { id: userId }, select: { role: true, twoFactorEnabled: true } }),
    prisma.session.findUnique({ where: { id: String(sessionId) }, select: { twoFactorVerified: true } }),
  ]);
  return account ? { ...account, session } : null;
}

/**
 * Before every `/two-factor/` route (auth.js): throws to refuse, with the rule's words and code;
 * returns nothing to let it through. The role and the app's state come from the database, never
 * from what the browser sends.
 */
export async function guardTwoFactorEndpoint(ctx) {
  const path = ctx?.path ?? '';
  if (!path.startsWith('/two-factor/')) return;
  const account = await signedInAccount(ctx);
  const refusal = twoFactorRefusal({ path, body: ctx.body, account });
  if (refusal) throw new APIError(refusal.status, { message: TWO_FACTOR_MESSAGES[refusal.code], code: refusal.code });
}

/**
 * After a code is accepted: the account's sessions a code didn't open are deleted, so a session
 * from before the app was set up, or a sign-in half finished elsewhere, can't go on without one.
 */
export async function forgetPasswordOnlySessions(ctx) {
  if (!SECOND_STEP_PATHS.has(ctx?.path ?? '')) return;
  const userId = ctx.context?.newSession?.user?.id;
  if (typeof userId !== 'string' || !userId) return;
  await prisma.session.deleteMany({ where: { userId, twoFactorVerified: false } });
}

/**
 * After an email link signs someone in (`/verify-email`, as `autoSignInAfterVerification` is on):
 * the plugin stops only a password sign-in at the code, so for an account with the app on, that
 * session is ended again unless a code opened the one it replaces. The address is still confirmed;
 * they sign in with their code.
 */
export async function endCodelessEmailSignIn(ctx) {
  if (ctx?.path !== '/verify-email') return;
  const made = ctx.context?.newSession;
  if (made?.user?.twoFactorEnabled !== true || made.session?.twoFactorVerified === true) return;
  // Never an undefined filter: Prisma would read it as none, and delete every session
  const token = made.session?.token;
  if (typeof token !== 'string' || !token) return;
  await prisma.session.deleteMany({ where: { token } });
  deleteSessionCookie(ctx);
  ctx.context.setNewSession(null);
}

/**
 * The admin users page's reset, for a lost app and its backup codes, in one transaction: the
 * app's secret and the backup codes go, the account is marked as not set up, and every session
 * it has ends, so it's signed out everywhere. Sign-ins waiting on a code go too, or one started
 * before the reset could still finish with the old app. Staff set it up again before the admin
 * pages open; a member may sign in with the password alone until they do.
 */
export function resetTwoFactorFor(userId) {
  return prisma.$transaction([
    prisma.twoFactor.deleteMany({ where: { userId } }),
    prisma.user.update({ where: { id: userId }, data: { twoFactorEnabled: false } }),
    prisma.session.deleteMany({ where: { userId } }),
    prisma.verification.deleteMany({
      where: { value: userId, OR: [{ identifier: { startsWith: '2fa-' } }, { identifier: { startsWith: 'trust-device-' } }] },
    }),
  ]);
}
