import 'dotenv/config';
import { betterAuth } from 'better-auth';
import { prismaAdapter } from 'better-auth/adapters/prisma';
import { APIError, createAuthMiddleware } from 'better-auth/api';
import { prisma } from './prisma.js';
import { FRONTEND_ORIGINS } from './utils/config.js';
import {
  BusinessName,
  BusinessSiteUrl,
  BusinessUrl,
  LogoUrl,
  UserEmailVerificationUrl,
  UserResetPasswordUrl,
} from './utils/constants/siteConstants.js';
import {
  AUTH_EMAIL_RATE_LIMIT,
  BETTER_AUTH_RATE_LIMIT,
  IPV6_SUBNET,
} from './utils/constants/rateLimitConstants.js';
import { rateLimitsOff } from './middleware/rateLimit.js';
import { clearSignIns, countSignIn } from './services/system/signInLimit.js';
import { twoFactor } from 'better-auth/plugins';
import { TWO_FACTOR_BACKUP_CODE_COUNT, TWO_FACTOR_SESSION_FIELDS, markSecondStep, openedByCode } from './utils/twoFactor.js';
// A deactivated account signing in within its days comes back (utils/deactivation.js)
import { signInOutcome } from './utils/deactivation.js';
import { endCodelessEmailSignIn, forgetPasswordOnlySessions, guardTwoFactorEndpoint } from './services/system/twoFactor.js';
import {
  PASSWORD_MAX_LENGTH,
  PASSWORD_MIN_LENGTH,
  isValidPassword,
  passwordProblem,
} from './utils/passwordRules.js';
import {
  sendUserChangeEmailConfirmation,
  sendUserPasswordResetEmail,
  sendUserVerificationEmail,
} from './services/email/emailHandler.js';
import { runAfterResponse } from './utils/background.js';
import { cleanDisplayName } from './utils/displayName.js';
// Account media cleanup
import { hardDeleteObject } from './services/s3/mediaService.js';
import { clearUserAvatar, findOwnedAvatarKeys, findUserStatusById, reactivateUserInDB } from './domain/users.js';
// Travel data that follows the account
import { ensureDefaultMap } from './services/travel/maps.js';
import {
  acceptInvitesForVerifiedUser,
  releaseTravelDataForDeletedUser,
} from './services/travel/accounts.js';
// Signing up from an invite's link verifies the address (the link only went to that inbox)
import { findUsableInviteByHash } from './domain/sharing.js';
import { findOfferByHash } from './domain/tripOffers.js';
import { isOfferOpen } from './utils/tripOffers.js';
import { hashInviteToken } from './utils/shareCodes.js';
// Promo codes: checked before sign-up, recorded after (a code for life gives its membership then)
import { giveLifetimePlan, recordSignUpPromoCode, usablePromoCode } from './services/billing/promo.js';
import { cleanSignupSource } from './utils/signupSources.js';
import { saveOfferEmails, saveProfileCurrency, saveSignupSource, saveTermsAgreement } from './domain/profiles.js';
import { agreedToTermsIn, termsVersionIn } from './utils/termsAgreement.js';
import { currencyOf } from './utils/constants/plans.js';
import { OFFER_EMAILS_VIA, offerEmailsIn } from './utils/offerEmails.js';
import { endSubscriptionOfDeletedAccount } from './services/billing/subscriptions.js';
import { resumeRenewalOfReactivatedAccount } from './services/billing/deactivationRenewal.js';
import { dropInviteOffer } from './services/billing/inviteOffer.js';
// Responses
import { EVENT_MESSAGES } from './utils/responses/responses.js';
// Events
import { logEvent } from './utils/events/logEvent.js';
import {
  createUserRegisterSuccessEvent,
  createUserVerifyEmailSuccessEvent,
  createUserResendVerificationSuccessEvent,
  createUserPasswordChangeSuccessEvent,
  createUserPasswordResetRequestSuccessEvent,
  createUserPasswordResetPerformSuccessEvent,
  createUserUpdateRequestedEvent,
  createUserUpdateSuccessEvent,
  createUserDeleteSuccessEvent,
  createUserReactivateBySignInEvent,
} from './event/userUtils.js';

const isProd = process.env.NODE_ENV === 'production';

const BETTER_AUTH_URL = process.env.BETTER_AUTH_URL; // https://api.myplanetview.me

// Reset/verification link lifetimes
const RESET_PASSWORD_EXPIRES_IN_SECONDS = 60 * 60; // 1 hour
const EMAIL_VERIFICATION_EXPIRES_IN_SECONDS = 60 * 60 * 24; // 24 hours

// Strict limit for endpoints that send email
const EMAIL_SEND_RATE_LIMIT = { window: AUTH_EMAIL_RATE_LIMIT.windowSeconds, max: AUTH_EMAIL_RATE_LIMIT.max };

const formatExpiry = (seconds) =>
  new Date(Date.now() + seconds * 1000).toLocaleString('en-GB', {
    dateStyle: 'medium',
    timeStyle: 'short',
    timeZone: 'Europe/London',
  });

// Seed turns this off so sign-ups don't email real addresses
let authEmailsEnabled = true;
export const disableAuthEmails = () => {
  authEmailsEnabled = false;
};

// SameSite=Lax everywhere (26 Dec 2026): the API is on api.<domain>, the same site as the
// pages, so the browser sends these cookies with the site's own calls and keeps them as the
// site's (a cookie on another site is third-party, which Safari and many phone browsers never
// keep: "No valid session found", 17 Nov 2026). Lax also keeps them off another site's cross-site posts, beside
// middleware/originCheck.js.
const cookieAttributes = {
  httpOnly: true,
  secure: isProd,
  sameSite: 'lax',
  path: '/',
};

// The subscription ends first (so Stripe stops charging; if Stripe can't be told, nothing
// is deleted), then travel data, then avatar files, before the user row (ownership is
// lost after; admin delete reuses this). Shared maps pass to an editor first.
export const deleteUserMedia = async (user) => {
  try {
    await endSubscriptionOfDeletedAccount(user.id);
  } catch (err) {
    console.error('[AUTH] subscription not cancelled, account kept:', err.message);
    throw new APIError('SERVICE_UNAVAILABLE', { message: EVENT_MESSAGES.subscriptionNotCancelled });
  }
  await releaseTravelDataForDeletedUser(user);

  const keys = await findOwnedAvatarKeys(user.id);
  await clearUserAvatar(user.id);
  for (const key of keys) {
    try {
      await hardDeleteObject({ key, user });
    } catch (err) {
      console.error('[AUTH] avatar cleanup failed:', key, err.message);
    }
  }
};

// Audit events for account actions handled by better-auth
const AUDITED_PATHS = {
  '/sign-up/email': (user) => createUserRegisterSuccessEvent({ target: user }),
  '/verify-email': (user) => createUserVerifyEmailSuccessEvent({ user, target: user }),
  '/send-verification-email': (user) => createUserResendVerificationSuccessEvent({ user }),
  '/change-password': (user) => createUserPasswordChangeSuccessEvent({ user, target: user }),
  '/request-password-reset': () => createUserPasswordResetRequestSuccessEvent({ user: null }),
  '/reset-password': () => createUserPasswordResetPerformSuccessEvent({ userId: null }),
  '/change-email': (user) => createUserUpdateRequestedEvent({ user }),
  '/update-user': (user) => createUserUpdateSuccessEvent({ user, target: user }),
};

// A sign-up from an invite's link carries its token (`inviteToken`; better-auth ignores
// fields it doesn't know). 19 Nov 2026, the user's wish: the link was emailed to that address
// alone, which is what a verification email proves, so an account made with the invite's own
// address starts verified, and its invites are accepted at once (create.after). Any other
// address, or a used or expired token, signs up as usual. A sent trip's link (`tripOfferToken`;
// docs/API.md "Sending a trip", 25 Dec 2026) proves its address the same way, so the person it
// was sent to can save it straight after signing up.
const tokenIn = (body, field) =>
  body && typeof body === 'object' && typeof body[field] === 'string' && body[field].length >= 20 && body[field].length <= 200 ? body[field] : null;

async function verifiedByInvite(user, context) {
  if (context?.path !== '/sign-up/email' || !user?.email) return false;
  const email = String(user.email).toLowerCase();
  const inviteToken = tokenIn(context.body, 'inviteToken');
  if (inviteToken) {
    const invite = await findUsableInviteByHash(hashInviteToken(inviteToken));
    if (invite?.email === email) return true;
  }
  const offerToken = tokenIn(context.body, 'tripOfferToken');
  if (!offerToken) return false;
  const offer = await findOfferByHash(hashInviteToken(offerToken));
  return Boolean(offer) && isOfferOpen(offer) && offer.email === email;
}

// A sign-up's promo code (optional; better-auth ignores fields it doesn't know)
const promoCodeIn = (body) =>
  body && typeof body === 'object' && typeof body.promoCode === 'string' && body.promoCode.trim() ? body.promoCode : null;

const auditAfterHook = createAuthMiddleware(async (ctx) => {
  // A sign-in that opened a session clears its address's count (services/system/signInLimit.js)
  if (ctx.path === '/sign-in/email' && ctx.request && ctx.context.newSession) {
    await clearSignIns(ctx.body?.email);
  }
  // A two-step code accepted: the account's sessions no code opened end; an email link's sign-in
  // to an account with the app on ends too, so it signs in with its code (services/system/twoFactor.js)
  if (!(ctx.context.returned instanceof Error)) {
    await forgetPasswordOnlySessions(ctx);
    await endCodelessEmailSignIn(ctx);
  }
  const audit = AUDITED_PATHS[ctx.path];
  if (!audit || ctx.context.returned instanceof Error) return;
  const user = ctx.context.newSession?.user ?? ctx.context.session?.user ?? null;
  logEvent(audit(user));
  // The new account keeps the code it signed up with; a failure never fails the sign-up.
  // Only the account this sign-up made (its new session), never a session the caller already
  // had: with autoSignIn off that would be someone else's account (19 Nov 2026, the audit)
  const newUser = ctx.context.newSession?.user ?? null;
  // How it found us (docs/API.md "Where sign-ups come from"): kept if it's one we know, else
  // left off; never a reason to refuse a sign-up, nor to fail one
  const signupSource = ctx.path === '/sign-up/email' && newUser ? cleanSignupSource(ctx.body?.signupSource) : null;
  if (signupSource) {
    await saveSignupSource(newUser.id, signupSource).catch((err) => console.error('[AUTH] sign-up source not recorded:', err.message));
  }
  // The currency its sign-up page showed prices in (docs/API.md "Prices in your currency"): kept
  // if it's one of ours, so its emails name prices in it until it's billed; never a reason to refuse
  const currency = ctx.path === '/sign-up/email' && newUser ? currencyOf(ctx.body?.currency) : null;
  if (currency) {
    await saveProfileCurrency(newUser.id, currency.toLowerCase()).catch((err) => console.error('[AUTH] currency not recorded:', err.message));
  }
  // The sign-up form's "special offers" box, ticked (utils/offerEmails.js): kept with when and
  // where. Unticked leaves the account's default, no
  // The record of the terms box (beforeHook refused a sign-up without it): when, and the version
  // of the terms its page showed
  if (ctx.path === '/sign-up/email' && newUser && agreedToTermsIn(ctx.body)) {
    await saveTermsAgreement(newUser.id, termsVersionIn(ctx.body)).catch((err) =>
      console.error('[AUTH] terms agreement not recorded:', err.message)
    );
  }
  if (ctx.path === '/sign-up/email' && newUser && offerEmailsIn(ctx.body)) {
    await saveOfferEmails(newUser.id, true, OFFER_EMAILS_VIA.signUp).catch((err) =>
      console.error('[AUTH] special offers answer not recorded:', err.message)
    );
  }
  if (ctx.path === '/sign-up/email' && newUser && promoCodeIn(ctx.body)) {
    await recordSignUpPromoCode(newUser, promoCodeIn(ctx.body)).catch((err) =>
      console.error('[AUTH] promo code not recorded:', err.message)
    );
    // One introductory offer: the code's wins over an invite's (utils/inviteOffer.js)
    await dropInviteOffer(newUser.id).catch((err) => console.error('[AUTH] invite offer not dropped:', err.message));
  }
});

// Paths whose `name` is cleaned before better-auth stores it
const NAME_PATHS = new Set(['/sign-up/email', '/update-user']);

// Paths that set a new password, and the body field that carries it
const NEW_PASSWORD_FIELDS = {
  '/sign-up/email': 'password',
  '/reset-password': 'newPassword',
  '/change-password': 'newPassword',
};

// Checks before better-auth's own handlers run
const beforeHook = createAuthMiddleware(async (ctx) => {
  // Deleting the account always needs the password, which better-auth then checks
  // (without one it only wants a "fresh" session, so a stolen cookie would do)
  if (ctx.path === '/delete-user') {
    const password = ctx.body?.password;
    if (typeof password !== 'string' || !password) {
      throw new APIError('BAD_REQUEST', { message: EVENT_MESSAGES.passwordRequiredToDelete });
    }
    return undefined;
  }

  // Two-step sign-in's rules, before the plugin's own (utils/twoFactor.js twoFactorRefusal)
  if (ctx.path?.startsWith('/two-factor/')) {
    await guardTwoFactorEndpoint(ctx);
    return undefined;
  }

  // Past 10 email sign-ins for one address in 15 minutes, from any IP, that address waits for
  // the window to end, right password or not (services/system/signInLimit.js; 31 Dec 2026, the
  // audit's SEC-1). Over HTTP only, as the password rule below.
  if (ctx.path === '/sign-in/email' && ctx.request) {
    const { ok, retryAfterMs } = await countSignIn(ctx.body?.email);
    if (!ok) {
      const retryAfter = String(Math.max(1, Math.ceil(retryAfterMs / 1000)));
      throw new APIError('TOO_MANY_REQUESTS', { message: EVENT_MESSAGES.signInPaused }, { 'Retry-After': retryAfter });
    }
    return undefined;
  }

  // A new password follows the client's rules (utils/passwordRules.js). Only for
  // requests over HTTP: the seed's sign-ups (auth.api, no request) keep their
  // simple test passwords. A missing password is left to better-auth (400). The message says
  // which rule it breaks, as the forms do (2 Jan 2027, the browser test run's finding 2).
  const passwordField = NEW_PASSWORD_FIELDS[ctx.path];
  if (passwordField && ctx.request) {
    const password = ctx.body?.[passwordField];
    if (typeof password === 'string' && !isValidPassword(password)) {
      throw new APIError('BAD_REQUEST', { message: passwordProblem(password) });
    }
  }

  // The sign-up form's "I'm 13 or over and agree to the terms" box, ticked (utils/termsAgreement.js;
  // 1 Jan 2027, the user's wish): no account without it. Over HTTP only, as the password rule:
  // the seed's sign-ups agree to nothing
  if (ctx.path === '/sign-up/email' && ctx.request && !agreedToTermsIn(ctx.body)) {
    throw new APIError('BAD_REQUEST', { message: EVENT_MESSAGES.termsRequired });
  }

  // A promo code that can't be used is refused before the account is made, so the
  // person can fix it or sign up without one
  if (ctx.path === '/sign-up/email' && promoCodeIn(ctx.body) && !(await usablePromoCode(promoCodeIn(ctx.body)))) {
    throw new APIError('BAD_REQUEST', { message: EVENT_MESSAGES.promoCodeInvalid });
  }

  // Names go into emails other people get (share emails): one line, at most 80
  // characters, no control characters (utils/displayName.js)
  if (NAME_PATHS.has(ctx.path) && ctx.body && typeof ctx.body === 'object' && 'name' in ctx.body) {
    const name = cleanDisplayName(ctx.body.name);
    if (!name) throw new APIError('BAD_REQUEST', { message: EVENT_MESSAGES.nameRequired });
    return { context: { body: { ...ctx.body, name } } };
  }

  return undefined;
});

export const auth = betterAuth({
  baseURL: BETTER_AUTH_URL,
  trustedOrigins: FRONTEND_ORIGINS,
  database: prismaAdapter(prisma, { provider: 'postgresql' }),

  // better-auth's rate limiter, counted in the database (the AuthRateLimit model) so
  // every Vercel instance shares one count. Keyed on the client IP (an IPv6 address
  // on its /64; see `advanced.ipAddress`) and the path. Off under test.
  rateLimit: {
    enabled: !rateLimitsOff(),
    storage: 'database',
    modelName: 'authRateLimit',
    window: BETTER_AUTH_RATE_LIMIT.windowSeconds,
    max: BETTER_AUTH_RATE_LIMIT.max,
    // Every route that emails someone (17 Nov 2026, the audit: sign-up and change-email had
    // only the 3 per 10 s rule, so the site could be made to mail strangers, and sign-up
    // answered a promo code's check faster than its own limit)
    customRules: {
      '/request-password-reset': EMAIL_SEND_RATE_LIMIT,
      '/send-verification-email': EMAIL_SEND_RATE_LIMIT,
      '/sign-up/email': EMAIL_SEND_RATE_LIMIT,
      '/change-email': EMAIL_SEND_RATE_LIMIT,
    },
  },

  // Every request reads the session and its user from the database (no cookie
  // cache), so a changed role or a deactivation applies at once (middleware/auth.js).
  // Whether a two-step code opened the session is stamped when it's written (markSecondStep,
  // below): what the admin pages check (utils/twoFactor.js)
  session: {
    cookieCache: { enabled: false },
    additionalFields: TWO_FACTOR_SESSION_FIELDS,
  },

  // Two-step sign-in with an authenticator app (31 Dec 2026, the audit's SEC-3): staff need it
  // for the admin pages, members may turn it on (utils/twoFactor.js). Once it's on, a password
  // sign-in stops at a code (or a one-time backup code) before any session starts; the secret
  // and the backup codes are stored encrypted with BETTER_AUTH_SECRET. The app lists the account
  // under the site's name. Every /two-factor/ route passes guardTwoFactorEndpoint first.
  plugins: [
    twoFactor({
      issuer: BusinessName,
      backupCodeOptions: { amount: TWO_FACTOR_BACKUP_CODE_COUNT },
    }),
  ],

  // Email/password auth (callbacks only send the emails)
  emailAndPassword: {
    enabled: true,
    // The rest of the rules are checked in beforeHook
    minPasswordLength: PASSWORD_MIN_LENGTH,
    maxPasswordLength: PASSWORD_MAX_LENGTH,
    requireEmailVerification: false,
    revokeSessionsOnPasswordReset: true,
    resetPasswordTokenExpiresIn: RESET_PASSWORD_EXPIRES_IN_SECONDS,
    sendResetPassword: async ({ user, token }) => {
      if (!authEmailsEnabled) return;
      const resetUrl = `${UserResetPasswordUrl}/${user.id}/${token}`;

      // Send in background (constant timing hides account existence)
      runAfterResponse(sendUserPasswordResetEmail(
        user.email,
        `${BusinessName}: Reset Password`,
        'userPasswordResetEmail',
        {
          title: `${BusinessName}: Reset Password`,
          email: user.email,
          resetUrl,
          expiryTime: formatExpiry(RESET_PASSWORD_EXPIRES_IN_SECONDS),
          businessUrl: BusinessUrl,
          businessSiteUrl: BusinessSiteUrl,
          businessName: BusinessName,
          logoUrl: LogoUrl,
          year: new Date().getFullYear(),
        }
      ));
    },
  },

  // Sign-up, resend and change-email all send this
  emailVerification: {
    sendOnSignUp: true,
    autoSignInAfterVerification: true,
    expiresIn: EMAIL_VERIFICATION_EXPIRES_IN_SECONDS,
    sendVerificationEmail: async ({ user, token }, request) => {
      if (!authEmailsEnabled) return;
      // Verified already by its invite's link (verifiedByInvite): sign-up still calls this
      if (user?.emailVerified === true && request?.url && new URL(request.url).pathname.endsWith('/sign-up/email')) return;
      const confirmationUrl = `${UserEmailVerificationUrl}/${user.id}/${token}`;

      // Send in background
      runAfterResponse(sendUserVerificationEmail(
        user.email,
        `${BusinessName}: Verify email address`,
        'userVerificationEmail',
        {
          title: `${BusinessName}: Verify email address`,
          email: user.email,
          confirmationUrl,
          expiryTime: formatExpiry(EMAIL_VERIFICATION_EXPIRES_IN_SECONDS),
          businessUrl: BusinessUrl,
          businessSiteUrl: BusinessSiteUrl,
          businessName: BusinessName,
          logoUrl: LogoUrl,
          year: new Date().getFullYear(),
        }
      ));
    },
  },

  user: {
    // Columns of our own on the user row. Declared so the session's user carries
    // them (middleware/auth.js uses them without reading the row again). Never set
    // through better-auth: a sign-up always gets the defaults, and update-user
    // refuses them (400); only the admin routes change them.
    additionalFields: {
      role: { type: 'string', required: false, defaultValue: 'USER', input: false },
      isActive: { type: 'boolean', required: false, defaultValue: true, input: false },
    },
    // A verified account confirms from its current address first; that link
    // (through /verify-email) then sends the usual verification to the new address,
    // and the email changes once that one is clicked. An unverified account (most often a
    // mistyped address at sign-up) changes at once, and the new address gets the usual
    // verification link, so one click verifies it. Without `updateEmailWithoutVerification`,
    // better-auth sent that account a change link that kept it unverified, while the page
    // said "verified" (1 Jan 2027, the accounts bug hunt). An address that already has an
    // account gets the same 200, no change and no email (better-auth 1.5+), so the answer
    // doesn't say whether it's taken.
    changeEmail: {
      enabled: true,
      updateEmailWithoutVerification: true,
      sendChangeEmailConfirmation: async ({ user, newEmail, token }) => {
        if (!authEmailsEnabled) return;
        // `?change=confirm` lets the client page say what happens next
        const confirmationUrl = `${UserEmailVerificationUrl}/${user.id}/${token}?change=confirm`;
        const title = `${BusinessName}: Confirm your new email address`;

        runAfterResponse(sendUserChangeEmailConfirmation(
          user.email,
          title,
          'userChangeEmailConfirmation',
          {
            title,
            email: user.email,
            newEmail,
            confirmationUrl,
            expiryTime: formatExpiry(EMAIL_VERIFICATION_EXPIRES_IN_SECONDS),
            businessUrl: BusinessUrl,
            businessSiteUrl: BusinessSiteUrl,
            businessName: BusinessName,
            logoUrl: LogoUrl,
            year: new Date().getFullYear(),
          }
        ));
      },
    },
    // The password is required (beforeHook) and checked by better-auth. (1.4.13
    // multiplied freshAge by 1000 twice, so any session under about 1000 days old
    // counted as fresh; 1.6 fixed that, but a stolen fresh cookie would still do
    // without the hook, so it stays.)
    deleteUser: {
      enabled: true,
      beforeDelete: deleteUserMedia,
      afterDelete: async () => logEvent(createUserDeleteSuccessEvent({ user: null })),
    },
  },

  // Avatars are only set through /api/users/user/upload-or-change-avatar
  databaseHooks: {
    user: {
      create: {
        before: async (user, context) => ({
          data: { image: null, ...((await verifiedByInvite(user, context)) ? { emailVerified: true } : {}) },
        }),
        // Every account starts with its own map ("My map", solo); a failure here
        // never blocks sign-up (GET /api/maps makes it on demand)
        after: async (user) => {
          try {
            await ensureDefaultMap(user);
            await acceptInvitesForVerifiedUser(user);
          } catch (err) {
            console.error('[AUTH] default map setup failed:', err.message);
          }
        },
      },
      update: {
        before: async (data) => ('image' in data ? { data: { image: undefined } } : undefined),
        // A newly verified address picks up any maps or trips shared with it (once each),
        // and the plan for life of a code it signed up with (once). A promo code's free
        // month comes later, with the first paid Checkout.
        after: async (user) => {
          if (!user?.emailVerified) return;
          await acceptInvitesForVerifiedUser(user).catch((err) =>
            console.error('[AUTH] invite conversion failed:', err.message)
          );
          await giveLifetimePlan(user.id).catch((err) => console.error('[AUTH] promo plan not given:', err.message));
        },
      },
    },
    // A deactivated account (utils/deactivation.js signInOutcome; 1 Jan 2027, the user's choice):
    // signing in within its days brings it back, one with two-step sign-in on only with its code;
    // past its days, or deactivated with no date, it can't (403 + message for the login form).
    // Every session is written stamped with whether a two-step code opened it (utils/twoFactor.js
    // markSecondStep)
    session: {
      create: {
        before: async (session, context) => {
          const user = await findUserStatusById(session.userId);
          const outcome = signInOutcome(user, { openedByCode: openedByCode(session, context) });
          if (outcome === 'refuse') {
            throw new APIError('FORBIDDEN', { message: EVENT_MESSAGES.accountDeactivated });
          }
          if (outcome === 'reactivate' && (await reactivateUserInDB(user.id)).count > 0) {
            logEvent(createUserReactivateBySignInEvent({ userId: user.id }));
            // Its plan renews again, where the deactivation stopped it (services/billing/deactivationRenewal.js)
            runAfterResponse(resumeRenewalOfReactivatedAccount(user.id));
          }
          return { data: markSecondStep(session, context) };
        },
      },
    },
  },

  hooks: { before: beforeHook, after: auditAfterHook },

  advanced: {
    // UUIDs for its users, sessions, accounts and verifications, as every other table has
    // (17 Nov 2026, the user's wish). On Postgres better-auth then sends no id and Prisma's
    // @default(uuid()) in schema.prisma makes it; other adapters (the tests' memory one)
    // get crypto.randomUUID() from better-auth.
    database: { generateId: 'uuid' },

    // __Secure- cookie names need the Secure flag, so production only
    useSecureCookies: isProd,

    // Cross-site frontend -> api cookies (every cookie better-auth sets)
    defaultCookieAttributes: cookieAttributes,

    // The client IP for the rate limiter. Vercel overwrites x-forwarded-for with the
    // visitor's address (one value, the same one Express's req.ip gives with
    // `trust proxy` 1); a header with several values isn't trusted. IPv6 counts per /64.
    ipAddress: {
      ipAddressHeaders: ['x-forwarded-for'],
      ipv6Subnet: IPV6_SUBNET,
    },
  },
});
