// Two-step sign-in on the client (31 Dec 2026, the audit's SEC-3; the server's rules are in
// server/src/utils/twoFactor.js, which this copies where the pages need them). Pure.
import { CompanyName } from '@/utils/constants/constants';
import { hasRole, ROLES } from '@/utils/user/permissions';

/** How many digits an authenticator app's code has. */
export const TWO_STEP_CODE_LENGTH = 6;

/** How many backup codes an account gets each time (the server's TWO_FACTOR_BACKUP_CODE_COUNT). */
export const BACKUP_CODE_COUNT = 10;

/** Whether `user` is staff (an admin or a developer), who need it for the admin pages and can't turn it off. */
export const isStaff = (user) => hasRole(user, ROLES.ADMIN, ROLES.DEVELOPER);

/**
 * What stands between staff and the admin pages, as the server decides it (middleware/auth.js):
 * 'setup' with no app yet, 'signInAgain' when a code didn't open this session, else null.
 */
export function twoStepGate(user) {
  if (user?.twoFactorEnabled !== true) return 'setup';
  if (user?.twoFactorVerified !== true) return 'signInAgain';
  return null;
}

/**
 * The key inside the app's link, for typing into an app by hand: in groups of four, as apps
 * show it. Empty when the link has none.
 */
export function setupKeyOf(totpURI) {
  let secret = '';
  try {
    secret = new URL(totpURI).searchParams.get('secret') || '';
  } catch {
    return '';
  }
  return secret.toUpperCase().replace(/[^A-Z2-7]/g, '').match(/.{1,4}/g)?.join(' ') ?? '';
}

/** The name the backup codes' file is saved under. */
export const backupCodesFileName = () => `${CompanyName.toLowerCase().replace(/\s+/g, '-')}-backup-codes.txt`;

/** The backup codes as a text file to keep, one a line, saying what they're for. */
export function backupCodesText(codes, today = new Date()) {
  const made = today.toISOString().slice(0, 10);
  return [
    `${CompanyName}: two-step sign-in backup codes (made ${made})`,
    'Each code works once, in place of the code from your app.',
    '',
    ...codes,
    '',
  ].join('\n');
}

/**
 * A QR code's squares (the `qrcode` library's `modules`: `size` a side, `data` row by row, 1 for a
 * dark square) as one SVG path, each row's runs of dark squares a rectangle, with a quiet border
 * `margin` squares wide as scanners want. `side` is the drawing's width and height.
 */
export function qrPathOf({ size, data }, margin = 4) {
  const parts = [];
  for (let row = 0; row < size; row += 1) {
    let col = 0;
    while (col < size) {
      if (!data[row * size + col]) {
        col += 1;
        continue;
      }
      const start = col;
      while (col < size && data[row * size + col]) col += 1;
      parts.push(`M${start + margin} ${row + margin}h${col - start}v1h-${col - start}z`);
    }
  }
  return { d: parts.join(''), side: size + margin * 2 };
}
