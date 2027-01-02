// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { WELCOME_SHOWN_KEY, forgetFirstVisitDialogs, welcomeDue } from '@/utils/map/welcome';
import { DEFAULT_MAP_SETTINGS } from '@/utils/map/mapSettings';

// The map's welcome (19 Dec 2026, the user's wish): the first time a new person's map loads
describe('welcomeDue', () => {
  const due = (more = {}) => welcomeDue({ signedIn: true, shareCode: null, settings: DEFAULT_MAP_SETTINGS, ...more });

  it('greets someone signed in whose account the map hasn’t greeted or asked anything yet', () => {
    expect(due()).toBe(true);
    // Settings not read yet count as a new account's
    expect(due({ settings: undefined })).toBe(true);
  });

  it('greets each account once', () => {
    expect(due({ settings: { ...DEFAULT_MAP_SETTINGS, welcomeShown: true } })).toBe(false);
  });

  it('leaves out accounts the map has already asked “Where have you been?”: they opened their map before the welcome was made', () => {
    expect(due({ settings: { ...DEFAULT_MAP_SETTINGS, countriesAsked: true } })).toBe(false);
  });

  it('never greets anyone signed out, or anyone through a share link', () => {
    expect(due({ signedIn: false })).toBe(false);
    expect(due({ shareCode: 'ABCD-EFGH-JKMN' })).toBe(false);
  });

  it('keeps it to once a visit under its own key', () => {
    expect(WELCOME_SHOWN_KEY).toBe('mpv:welcomeShown');
  });
});

// 2 Jan 2027 (AuthProvider forgets them on signing out; tests/unit/auth/AuthProvider.test.jsx)
describe('forgetFirstVisitDialogs', () => {
  it('never throws where there’s no storage', () => {
    expect(() => forgetFirstVisitDialogs()).not.toThrow();
  });
});
