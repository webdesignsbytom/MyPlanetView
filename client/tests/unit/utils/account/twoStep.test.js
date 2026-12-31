import { describe, expect, it } from 'vitest';
import {
  BACKUP_CODE_COUNT,
  TWO_STEP_CODE_LENGTH,
  backupCodesFileName,
  backupCodesText,
  isStaff,
  qrPathOf,
  setupKeyOf,
  twoStepGate,
} from '@/utils/account/twoStep';
import { CompanyName } from '@/utils/constants/constants';

describe('two-step sign-in on the client', () => {
  it('has six-digit codes and ten backup codes, as the server', () => {
    expect(TWO_STEP_CODE_LENGTH).toBe(6);
    expect(BACKUP_CODE_COUNT).toBe(10);
  });

  it('counts admins and developers as staff, no one else', () => {
    expect(isStaff({ role: 'ADMIN' })).toBe(true);
    expect(isStaff({ role: 'DEVELOPER' })).toBe(true);
    expect(isStaff({ role: 'USER' })).toBe(false);
    expect(isStaff(null)).toBe(false);
  });

  it('lets staff through only once it is on and a code opened this session', () => {
    expect(twoStepGate({ twoFactorEnabled: true, twoFactorVerified: true })).toBeNull();
    expect(twoStepGate({ twoFactorEnabled: false, twoFactorVerified: true })).toBe('setup');
    expect(twoStepGate({})).toBe('setup');
    expect(twoStepGate({ twoFactorEnabled: true, twoFactorVerified: false })).toBe('signInAgain');
    expect(twoStepGate({ twoFactorEnabled: true })).toBe('signInAgain');
  });

  it('shows the key inside the app’s link in groups of four, and nothing for a bad link', () => {
    const uri = `otpauth://totp/${encodeURIComponent(`${CompanyName}:a@b.co`)}?secret=jbswy3dpehpk3pxp&issuer=x`;
    expect(setupKeyOf(uri)).toBe('JBSW Y3DP EHPK 3PXP');
    expect(setupKeyOf('otpauth://totp/x?issuer=x')).toBe('');
    expect(setupKeyOf('not a link')).toBe('');
  });

  it('writes the backup codes as a file to keep, one a line, dated', () => {
    const text = backupCodesText(['aaaaa-bbbbb', 'ccccc-ddddd'], new Date('2026-12-31T10:00:00Z'));
    expect(text.split('\n')).toEqual([
      `${CompanyName}: two-step sign-in backup codes (made 2026-12-31)`,
      'Each code works once, in place of the code from your app.',
      '',
      'aaaaa-bbbbb',
      'ccccc-ddddd',
      '',
    ]);
    expect(backupCodesFileName()).toBe('my-planet-view-backup-codes.txt');
  });

  it('draws a QR code’s dark squares as one path, a row’s run as one rectangle, inside a quiet border', () => {
    // 3 x 3: a full top row, a lone middle square, nothing at the bottom
    const modules = { size: 3, data: Uint8Array.from([1, 1, 1, 0, 1, 0, 0, 0, 0]) };
    expect(qrPathOf(modules, 4)).toEqual({ d: 'M4 4h3v1h-3zM5 5h1v1h-1z', side: 11 });
    expect(qrPathOf({ size: 2, data: Uint8Array.from([0, 0, 0, 0]) }, 1)).toEqual({ d: '', side: 4 });
  });
});
