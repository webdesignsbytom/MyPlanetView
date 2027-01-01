// The share dialog's one open row, kept for the visit (17 Dec 2026, the user's wishes): utils/sharing/shareRows.js
import { beforeEach, describe, expect, it } from 'vitest';
import { SHARE_ROW_KEY, keepOpenRow, keptOpenRow, nextOpenRow } from '@/utils/sharing/shareRows';
import { SHARE_ROW_ICONS, SHARE_ROW_TITLES, peopleWords, rowSummary, shareRowsFor } from '@/utils/sharing/shareRows';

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
    // A map's editors manage its sharing too since 2 Jan 2027; a trip's, when its reply says so
    expect(shareRowsFor('maps', 'EDITOR')).toEqual(['invite', 'access', 'embed', 'slideshows']);
    expect(shareRowsFor('trips', 'EDITOR')).toEqual([]);
    expect(shareRowsFor('trips', 'EDITOR', true)).toEqual(['invite', 'access']);
    expect(shareRowsFor('trips', 'OWNER', false)).toEqual([]);
    expect(shareRowsFor('maps', 'VIEWER')).toEqual([]);
    for (const row of shareRowsFor('maps', 'OWNER')) {
      expect(SHARE_ROW_TITLES[row]).toBeTruthy();
      expect(SHARE_ROW_ICONS[row]).toBeTruthy();
    }
  });
});

// 21 Dec 2026, the user's pick from the design lab's boarding pass: each row says what's in it
describe('SHARE_ROW_TITLES', () => {
  it('names the rows plainly', () => {
    expect(SHARE_ROW_TITLES).toEqual({
      invite: 'Invite people',
      access: 'People with access',
      embed: 'Put it on your website',
      slideshows: 'Slideshows',
    });
  });
});

describe('peopleWords', () => {
  it('counts the people a map is shared with', () => {
    expect(peopleWords(0)).toBe('No one yet');
    expect(peopleWords(undefined)).toBe('No one yet');
    expect(peopleWords(1)).toBe('1 person');
    expect(peopleWords(4)).toBe('4 people');
    expect(peopleWords(1200)).toBe('1,200 people');
  });
});

describe('rowSummary', () => {
  it('says the roles someone can be invited as: a trip has no co-owners', () => {
    expect(rowSummary('invite', { resource: 'maps' })).toBe('By email, as a viewer, editor or co-owner');
    expect(rowSummary('invite', { resource: 'trips' })).toBe('By email, as a viewer or editor');
    // An editor never invites a co-owner (2 Jan 2027)
    expect(rowSummary('invite', { resource: 'maps', role: 'CO_OWNER' })).toBe('By email, as a viewer, editor or co-owner');
    expect(rowSummary('invite', { resource: 'maps', role: 'EDITOR' })).toBe('By email, as a viewer or editor');
  });
  it('says how many have access and your part in it', () => {
    expect(rowSummary('access', { role: 'OWNER', people: 4 })).toBe('4 people · you’re the owner');
    expect(rowSummary('access', { role: 'CO_OWNER', people: 1 })).toBe('1 person · you’re the co-owner');
    expect(rowSummary('access', { role: 'OWNER', people: 0 })).toBe('No one yet · you’re the owner');
  });
  it('says the website code needs the link on, until it is', () => {
    expect(rowSummary('embed', { linkOn: false })).toBe('Needs “Anyone with the link” above');
    expect(rowSummary('embed', { linkOn: true })).toBe('Your map on a blog or website, kept up to date');
  });
  it('counts the slideshows once known', () => {
    expect(rowSummary('slideshows', { shows: 2 })).toBe('2 saved, each with its own link');
    expect(rowSummary('slideshows', { shows: null })).toBe('Each with its own link');
    expect(rowSummary('nothing')).toBe('');
  });
});
