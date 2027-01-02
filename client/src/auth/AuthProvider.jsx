// Api
import client from '@/api/client';
// Hooks
import { useNavigate } from 'react-router-dom';
import { preloadPage } from '@/utils/navigation/lazyPages';
// Constants
import {
  GET_LOGGED_IN_USER_API,
  LOGIN_EMAIL_API,
  REGISTER_API,
  SIGNOUT_API,
  RESET_PASSWORD_API,
  VERIFY_EMAIL_API,
  SEND_VERIFICATION_EMAIL_API,
  CHANGE_EMAIL_API,
  CHANGE_PASSWORD_API,
  UPDATE_USER_API,
  REVOKE_OTHER_SESSIONS_API,
  DELETE_ACCOUNT_API,
  CHANGE_OR_ADD_AVATAR_API,
  REMOVE_AVATAR_API,
  TWO_STEP_BACKUP_CODE_API,
  TWO_STEP_CODE_API,
  TWO_STEP_NEW_BACKUP_CODES_API,
  TWO_STEP_START_API,
  TWO_STEP_STOP_API,
} from '@/utils/constants/apiRoutes';
import { HOME_PAGE_URL } from '@/utils/constants/routes';
// Utils
import { presignAndUpload } from '@/utils/media/uploadViaMediaService';
// React
import { startTransition, useEffect, useMemo, useRef, useState } from 'react';
// Context
import { AuthContext } from './AuthContext';
import { IS_LOGGED_IN_KEY, takeSessionRequest } from './bootSession';
import { getStoredItem, removeStoredItem, setStoredItem } from '@/utils/functions/safeStorage';
import { clearPanelCache } from '@/utils/data/panelCache';
import { forgetFirstVisitDialogs } from '@/utils/map/welcome';
import { trackLogin, trackSignUp } from '@/utils/analytics/siteActions';
import { rememberedVisitSource } from '@/utils/account/visitSource';
import { currencyOfCountry, pickCurrency, pickedCurrency, visitorCurrency } from '@/utils/plans/currency';
import { LEGAL_VERSION } from '@/utils/data/legalVersion';

const fail = (e, fallback) => ({ ok: false, error: e?.friendlyMessage || fallback });

// While the address is unverified, the session is read again when the tab comes back, at
// most this often (the person may have clicked the emailed link in another tab)
const UNVERIFIED_RECHECK_MS = 10000;

export function AuthProvider({ children }) {
  const navigate = useNavigate();

  // Signed out (logged out, or the account deleted): the home page's code first, then the move home
  // and the signing out as one change. Signed out first, the page's own guard sent them to the
  // sign-in page before the move home, which then never came (27 Dec 2026, once the move stopped
  // waiting 300 ms: useNavigateToPage). `state` goes with the move: a deleted account's
  // `{ accountDeleted: true }`, for the home page's note that says so (AccountDeletedNote)
  async function leaveSignedOut(state) {
    await preloadPage(HOME_PAGE_URL);
    startTransition(() => {
      navigate(HOME_PAGE_URL, state ? { state } : undefined);
      clearUser();
      setLoading(false);
    });
  }

  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  // When the session was last read; reads are numbered so a slow, older answer (the boot
  // request, say, after the verify page's fresh read) never replaces a newer one
  const lastSessionRead = useRef(0);
  const readCount = useRef(0);
  const appliedRead = useRef(0);

  // The panels' data belongs to whoever was signed in: another account, or none, starts with
  // an empty panel cache (utils/data/panelCache.js), so it never sees the last one's. So do the
  // map's welcome and "Where have you been?" this visit: signing out, or into another account,
  // forgets them, so the next account's first visit shows them (2 Jan 2027, the user's wish);
  // not the page load's own sign-in (no one before), which would show them twice a visit.
  const lastUserId = useRef(undefined);
  useEffect(() => {
    const id = user?.id ?? null;
    if (lastUserId.current !== undefined && lastUserId.current !== id) clearPanelCache();
    if (lastUserId.current && lastUserId.current !== id) forgetFirstVisitDialogs();
    lastUserId.current = id;
  }, [user?.id]);

  const clearUser = () => {
    removeStoredItem(IS_LOGGED_IN_KEY);
    setUser(null);
    setIsAuthenticated(false);
  };

  // silent: refresh without unmounting guarded pages. request: one already sent (the
  // session request main.jsx starts at boot). Only the server's answer ends a session (no
  // user, or a 401): a failed read (offline, a server error, a timeout) leaves the session
  // as it was, and the isLoggedIn flag, so the next load asks again instead of starting
  // signed out for good
  async function refresh({ silent = false, request = null } = {}) {
    if (!silent) setLoading(true);
    lastSessionRead.current = Date.now();
    const read = ++readCount.current;

    try {
      const res = await (request || client.get(GET_LOGGED_IN_USER_API, true));
      const u = res?.data?.data?.user || null;
      if (read < appliedRead.current) return { ok: Boolean(u), user: u };
      appliedRead.current = read;

      setUser(u);
      setIsAuthenticated(Boolean(u));
      if (u) setStoredItem(IS_LOGGED_IN_KEY, 'true');
      else removeStoredItem(IS_LOGGED_IN_KEY);

      return { ok: Boolean(u), user: u };
    } catch (e) {
      if (read < appliedRead.current || e?.response?.status !== 401) return fail(e, 'Not signed in.');
      appliedRead.current = read;
      clearUser();
      return fail(e, 'Not signed in.');
    } finally {
      if (!silent) setLoading(false);
    }
  }

  // rememberMe false = session ends when the browser closes. With two-step sign-in on, the
  // password opens no session yet: `{ ok: false, twoStep: true }`, and the code comes next
  // (verifyTwoStep)
  async function login(email, password, rememberMe = true) {
    try {
      const res = await client.post(LOGIN_EMAIL_API, { email, password, rememberMe }, true);
      if (res?.data?.twoFactorRedirect) {
        setLoading(false);
        return { ok: false, twoStep: true };
      }
      const result = await refresh();
      // Counted after consent only, nothing about who (utils/analytics/siteActions.js)
      if (result?.ok) trackLogin();
      return result;
    } catch (e) {
      clearUser();
      setLoading(false);
      return fail(e, 'Unable to sign in.');
    }
  }

  // A two-step sign-in's second step: the app's code, or one of the backup codes (each works once)
  async function verifyTwoStep(code, { backup = false } = {}) {
    try {
      await client.post(backup ? TWO_STEP_BACKUP_CODE_API : TWO_STEP_CODE_API, { code: String(code).trim() }, true);
      const result = await refresh();
      if (result?.ok) trackLogin();
      return result;
    } catch (e) {
      return fail(e, 'That code didn’t work. Please try again.');
    }
  }

  // Two-step sign-in on the account page: setting the app up (the password, then the app's link
  // and the backup codes to keep), its first code to confirm it, new backup codes, turning it off
  async function startTwoStep(password) {
    try {
      const res = await client.post(TWO_STEP_START_API, { password }, true);
      return { ok: true, totpURI: res?.data?.totpURI, backupCodes: res?.data?.backupCodes ?? [] };
    } catch (e) {
      return fail(e, 'Unable to start setting up two-step sign-in.');
    }
  }

  async function confirmTwoStep(code) {
    try {
      await client.post(TWO_STEP_CODE_API, { code: String(code).trim() }, true);
      await refresh({ silent: true });
      return { ok: true };
    } catch (e) {
      return fail(e, 'That code didn’t work. Please try again.');
    }
  }

  async function renewBackupCodes(password) {
    try {
      const res = await client.post(TWO_STEP_NEW_BACKUP_CODES_API, { password }, true);
      return { ok: true, backupCodes: res?.data?.backupCodes ?? [] };
    } catch (e) {
      return fail(e, 'Unable to make new backup codes.');
    }
  }

  async function stopTwoStep(password) {
    try {
      await client.post(TWO_STEP_STOP_API, { password }, true);
      await refresh({ silent: true });
      return { ok: true };
    } catch (e) {
      return fail(e, 'Unable to turn off two-step sign-in.');
    }
  }

  // Sign-up signs the user in and sends a verification email. `promoCode` is optional (a
  // creator's code; an unusable one is a 400 and no account is made: docs/API.md, "Promo codes")
  async function register(registerFormData) {
    const signupSource = rememberedVisitSource();
    const signUpCurrency = pickedCurrency() ?? currencyOfCountry(registerFormData.country) ?? visitorCurrency();
    try {
      await client.post(
        REGISTER_API,
        {
          email: registerFormData.email,
          password: registerFormData.password,
          name: registerFormData.username,
          // The "I'm 13 or over and agree to the terms" box, and the terms' version this page
          // showed: the server makes no account without the tick, and keeps both
          agreedToTerms: registerFormData.agreedToTerms === true,
          termsVersion: LEGAL_VERSION.version,
          ...(registerFormData.promoCode ? { promoCode: registerFormData.promoCode } : {}),
          // From an invite's link: the server makes the account verified and accepts the invite
          ...(registerFormData.inviteToken ? { inviteToken: registerFormData.inviteToken } : {}),
          // From a sent trip's link: the server makes the account verified, so it can be saved at once
          ...(registerFormData.tripOfferToken ? { tripOfferToken: registerFormData.tripOfferToken } : {}),
          // Where the visit started, kept on the account (docs/API.md "Where sign-ups come from")
          ...(signupSource ? { signupSource } : {}),
          // The "special offers" box, sent only when ticked (docs/API.md "Emails")
          ...(registerFormData.offerEmails === true ? { offerEmails: true } : {}),
          // The account's currency (docs/API.md "Prices in your currency"): one picked on the
          // Pricing page, else the sign-up's country's, else this browser's guess. Its plan page,
          // account page and emails name prices in it until it's billed in one
          currency: signUpCurrency,
        },
        true,
      );
      // This browser shows it too from now on, wherever it isn't signed in
      if (!pickedCurrency()) pickCurrency(signUpCurrency);
      // Counted after consent only, nothing about who (utils/analytics/siteActions.js)
      trackSignUp();
      await refresh();
      return { ok: true };
    } catch (e) {
      return fail(e, 'Unable to register.');
    }
  }

  async function resetPassword({ token, password }) {
    try {
      await client.post(RESET_PASSWORD_API, { token, newPassword: password }, false);
      return { ok: true };
    } catch (e) {
      return fail(e, 'Unable to reset password.');
    }
  }

  async function verifyEmail(token) {
    try {
      await client.get(`${VERIFY_EMAIL_API}?token=${encodeURIComponent(token)}`, true);
      // Verifying can sign the user in
      const session = await refresh({ silent: true });
      return { ok: true, signedIn: session.ok };
    } catch (e) {
      // better-auth's code says why (INVALID_USER: another account is signed in here)
      return { ...fail(e, 'Unable to verify email.'), code: e?.response?.data?.code ?? null };
    }
  }

  async function resendVerificationEmail() {
    try {
      await client.post(SEND_VERIFICATION_EMAIL_API, { email: user?.email }, true);
      return { ok: true };
    } catch (e) {
      return fail(e, 'Unable to send verification email.');
    }
  }

  // A verified account confirms from its current address first; then a link goes to the
  // new address, and the email changes once it's clicked. An unverified one changes at once
  // (its link then verifies the new address), so the page shows the address it has now
  async function changeEmail({ newEmail }) {
    try {
      await client.post(CHANGE_EMAIL_API, { newEmail }, true);
      if (user && user.emailVerified !== true) await refresh({ silent: true });
      return { ok: true };
    } catch (e) {
      return fail(e, 'Unable to change email.');
    }
  }

  async function changePassword({ currentPassword, newPassword, revokeOtherSessions = false }) {
    try {
      await client.post(
        CHANGE_PASSWORD_API,
        { currentPassword, newPassword, revokeOtherSessions },
        true,
      );
      return { ok: true };
    } catch (e) {
      return fail(e, 'Unable to change password.');
    }
  }

  async function updateName(name) {
    try {
      await client.post(UPDATE_USER_API, { name }, true);
      await refresh({ silent: true });
      return { ok: true };
    } catch (e) {
      return fail(e, 'Unable to update your name.');
    }
  }

  async function updateAvatar(file) {
    try {
      const { key } = await presignAndUpload({ resource: 'avatar', file, filename: file.name });
      await client.post(CHANGE_OR_ADD_AVATAR_API, { key }, true);
      await refresh({ silent: true });
      return { ok: true };
    } catch (e) {
      return fail(e, 'Unable to update your avatar.');
    }
  }

  async function removeAvatar() {
    try {
      await client.delete(REMOVE_AVATAR_API, true);
      await refresh({ silent: true });
      return { ok: true };
    } catch (e) {
      return fail(e, 'Unable to remove your avatar.');
    }
  }

  async function revokeOtherSessions() {
    try {
      await client.post(REVOKE_OTHER_SESSIONS_API, {}, true);
      return { ok: true };
    } catch (e) {
      return fail(e, 'Unable to sign out other devices.');
    }
  }

  async function deleteAccount(password) {
    try {
      await client.post(DELETE_ACCOUNT_API, { password }, true);
      await leaveSignedOut({ accountDeleted: true });
      return { ok: true };
    } catch (e) {
      return fail(e, 'Unable to delete your account.');
    }
  }

  // Signed out only once the server says so: if the call fails, the session cookie is
  // still good, so the page keeps showing the person as signed in and says it failed.
  // A 401 means the session had already ended.
  async function logout() {
    try {
      await client.post(SIGNOUT_API, {}, true);
    } catch (e) {
      if (e?.response?.status !== 401) {
        return { ok: false, error: "Logging out didn't work, so you're still logged in. Please try again." };
      }
    }

    await leaveSignedOut();
    return { ok: true };
  }

  // Signed in but not verified: when this tab is focused or shown again, read the session
  // (throttled), so that verifying from the emailed link in another tab lifts this tab's
  // banner and locks without a reload
  const awaitingVerification = Boolean(user) && user.emailVerified === false;
  useEffect(() => {
    if (!awaitingVerification) return undefined;
    const recheck = () => {
      if (document.visibilityState !== 'visible') return;
      if (Date.now() - lastSessionRead.current < UNVERIFIED_RECHECK_MS) return;
      refresh({ silent: true });
    };
    window.addEventListener('focus', recheck);
    document.addEventListener('visibilitychange', recheck);
    return () => {
      window.removeEventListener('focus', recheck);
      document.removeEventListener('visibilitychange', recheck);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [awaitingVerification]);

  // Mount only. The first render is the signed-out one, as on the pre-rendered pages
  // (hydration needs it to match); the session arrives after.
  useEffect(() => {
    const request = takeSessionRequest();
    if (request || getStoredItem(IS_LOGGED_IN_KEY) === 'true') {
      refresh({ request });
    } else {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Methods only depend on this state
  const value = useMemo(
    () => ({
      user,
      loading,
      isAuthenticated,
      refresh,
      login,
      verifyTwoStep,
      startTwoStep,
      confirmTwoStep,
      renewBackupCodes,
      stopTwoStep,
      register,
      resetPassword,
      verifyEmail,
      resendVerificationEmail,
      changeEmail,
      changePassword,
      updateName,
      updateAvatar,
      removeAvatar,
      revokeOtherSessions,
      deleteAccount,
      logout,
    }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [user, loading, isAuthenticated],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
