// Deactivated accounts (docs/API.md "Deactivated accounts"; utils/deactivation.js; 1 Jan 2027, the
// user's choice): the email telling the person how long they have to sign in and bring the account
// back, and the daily clean-up that deletes the accounts past their days, as "Delete my account" does.
import { deleteUserMedia } from '../../auth.js';
import { deleteUserById, findLapsedDeactivatedUserIds, findUserById } from '../../domain/users.js';
import { createDeactivatedAccountDeleteSuccessEvent } from '../../event/userUtils.js';
import { BusinessName, BusinessSiteUrl, BusinessUrl, LoginPageUrl, LogoUrl } from '../../utils/constants/siteConstants.js';
import { DEACTIVATED_DAYS, deactivatedCutoff, deletionDueAt, signInOutcome } from '../../utils/deactivation.js';
import { cleanDisplayName } from '../../utils/displayName.js';
import { formatDay } from '../../utils/dates.js';
import { logEvent } from '../../utils/events/logEvent.js';
import { DAY_MS } from '../../utils/time.js';
import { sendUserEmail } from '../email/emailHandler.js';

// The subject is fixed: the name (anyone's to choose) stays in the escaped body
const SUBJECT = `${BusinessName}: your account has been deactivated`;

/**
 * Tell a deactivated account's person (`{ email, emailVerified, name, deactivatedAt }`) how to
 * bring it back: sign in by the day before it's due, so any hour of that day is in time. Only to a
 * verified address. -> true when sent
 */
export async function sendDeactivatedEmail(user) {
  const due = deletionDueAt(user?.deactivatedAt);
  if (!user?.email || user.emailVerified !== true || !due) return false;
  const lastDay = formatDay(new Date(due.getTime() - DAY_MS), { month: 'long' });
  await sendUserEmail(user.email, SUBJECT, 'deactivatedEmail', {
    title: SUBJECT,
    preheader: `Sign in by ${lastDay} to keep your account.`,
    name: cleanDisplayName(user.name) || '',
    lastDay,
    days: DEACTIVATED_DAYS,
    actionUrl: LoginPageUrl,
    businessName: BusinessName,
    businessUrl: BusinessUrl,
    businessSiteUrl: BusinessSiteUrl,
    logoUrl: LogoUrl,
    year: new Date().getFullYear(),
  });
  return true;
}

/**
 * The daily clean-up: each account deactivated more than DEACTIVATED_DAYS ago is deleted as "Delete
 * my account" deletes it (deleteUserMedia, then the row: the subscription ends first, a shared map
 * passes to an editor or co-owner, the rest go with their files). Within `budgetMs`; one account's
 * failure stops no other, and the next day's run tries it again. -> `{ count }`
 */
export async function deleteLapsedDeactivatedAccounts({ now = new Date(), budgetMs = 15000, take = 20 } = {}) {
  const started = Date.now();
  const ids = await findLapsedDeactivatedUserIds({ before: deactivatedCutoff(now), take });
  let count = 0;
  for (const id of ids) {
    if (Date.now() - started > budgetMs) break;
    try {
      const user = await findUserById(id);
      // Back by signing in (or deactivated again, its days starting over) since the list was read
      if (signInOutcome(user, { now }) !== 'refuse') continue;
      await deleteUserMedia(user);
      await deleteUserById(user.id);
      logEvent(createDeactivatedAccountDeleteSuccessEvent({ target: user }));
      count += 1;
    } catch (err) {
      console.error('[accounts] deactivated account not deleted (tried again tomorrow):', err?.message);
    }
  }
  return { count };
}
