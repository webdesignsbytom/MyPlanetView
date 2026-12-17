// The share dialog's one open row, kept for the visit (17 Dec 2026, the user's wishes): utils/sharing/shareRows.js
import { beforeEach, describe, expect, it } from 'vitest';
import { SHARE_ROW_KEY, keepOpenRow, keptOpenRow, nextOpenRow } from '@/utils/sharing/shareRows';
import { SHARE_ROW_ICONS, SHARE_ROW_TITLES, accessSummary, shareRowsFor } from '@/utils/sharing/shareRows';

beforeEach(() => sessionStorage.clear());

describe('nextOpenRow', () => {
  it('opens the row pressed, closing any other, and closes it pressed again', () => {
    expect(nextOpenRow(null, 'invite')).toBe('invite');
    expect(nextOpenRow('invite', 'access')).toBe('access');
    expect(nextOpenRow('access', 'access')).toBeNull();
  });
});

describe('keptOpenRow and keepOpenRow', () => {
  it('none to start with, then the one left open, then none again', () => {
    expect(keptOpenRow()).toBeNull();
    keepOpenRow('slideshows');
    expect(sessionStorage.getItem(SHARE_ROW_KEY)).toBe('slideshows');
    expect(keptOpenRow()).toBe('slideshows');
    keepOpenRow(null);
    expect(keptOpenRow()).toBeNull();
  });
});

describe('shareRowsFor', () => {
  it('is the rows each person has, in order', () => {
    expect(shareRowsFor('maps', 'OWNER')).toEqual(['invite', 'access', 'embed', 'slideshows']);
    expect(shareRowsFor('maps', 'CO_OWNER')).toEqual(['invite', 'access', 'embed', 'slideshows']);
    expect(shareRowsFor('trips', 'OWNER')).toEqual(['invite', 'access']);
    expect(shareRowsFor('maps', 'EDITOR')).toEqual(['slideshows']);
    expect(shareRowsFor('trips', 'EDITOR')).toEqual([]);
    expect(shareRowsFor('maps', 'VIEWER')).toEqual([]);
    for (const row of shareRowsFor('maps', 'OWNER')) {
      expect(SHARE_ROW_TITLES[row]).toBeTruthy();
      expect(SHARE_ROW_ICONS[row]).toBeTruthy();
    }
  });
});

describe('accessSummary', () => {
  it('says the role and the link setting, Restricted when unknown', () => {
    expect(accessSummary('OWNER', 'ANYONE_WITH_LINK')).toBe('Owner · Anyone with the link');
    expect(accessSummary('CO_OWNER', 'RESTRICTED')).toBe('Co-owner · Restricted');
    expect(accessSummary('OWNER', undefined)).toBe('Owner · Restricted');
  });
});
