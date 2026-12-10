// @vitest-environment node
// "Make your own map" on shared maps and trips (src/utils/sharing/signUpInvite.js; docs/API.md
// "Where sign-ups come from"): the card's words, and the sign-up link with the owner's code.
import { describe, expect, it } from 'vitest';
import { INVITE_AFTER_COUNTRIES, INVITE_AFTER_MS, MAKE_YOUR_OWN, signUpInvitePath, signUpInviteWords } from '@/utils/sharing/signUpInvite';

describe('signUpInvitePath', () => {
  it('goes to sign-up tagged with where it came from, carrying the owner’s code', () => {
    expect(signUpInvitePath({ kind: 'map', code: 'CHARLIE2345' })).toBe('/sign-up?code=CHARLIE2345&utm_source=shared&utm_medium=map');
    expect(signUpInvitePath({ kind: 'trip' })).toBe('/sign-up?utm_source=shared&utm_medium=trip');
    expect(signUpInvitePath({ kind: 'vs' })).toBe('/sign-up?utm_source=shared&utm_medium=vs');
    expect(signUpInvitePath({ kind: 'challenge' })).toBe('/sign-up?utm_source=shared&utm_medium=challenge');
    expect(signUpInvitePath({ kind: 'invite' })).toBe('/sign-up?utm_source=shared&utm_medium=invite');
  });

  it('cleans the code and drops one that isn’t a code, and an unknown kind is a map', () => {
    expect(signUpInvitePath({ code: ' charlie-2345 ' })).toBe('/sign-up?code=CHARLIE2345&utm_source=shared&utm_medium=map');
    expect(signUpInvitePath({ code: 'not a code!', kind: 'elsewhere' })).toBe('/sign-up?utm_source=shared&utm_medium=map');
    expect(signUpInvitePath()).toBe('/sign-up?utm_source=shared&utm_medium=map');
  });
});

describe('signUpInviteWords', () => {
  it('names the owner and their free month when there’s a code', () => {
    expect(signUpInviteWords({ from: 'Charlie', code: 'CHARLIE2345' })).toEqual({
      title: 'Like Charlie’s map?',
      lines: ['Make your own: it’s free and takes a minute.', 'Charlie gives you your first month of Business or First Class free.'],
    });
    expect(signUpInviteWords({ kind: 'trip', from: 'Sam', code: 'SAM2345' }).title).toBe('Like Sam’s trip?');
  });

  it('has the first two sentences alone with no code, and no name with none', () => {
    expect(signUpInviteWords({ from: 'Charlie', code: null })).toEqual({ title: 'Like Charlie’s map?', lines: ['Make your own: it’s free and takes a minute.'] });
    expect(signUpInviteWords({ from: '  ', code: 'CHARLIE2345' })).toEqual({ title: 'Like this map?', lines: ['Make your own: it’s free and takes a minute.'] });
    expect(signUpInviteWords({ kind: 'trip' }).title).toBe('Like this trip?');
  });

  it('comes after three countries or a minute', () => {
    expect(INVITE_AFTER_COUNTRIES).toBe(3);
    expect(INVITE_AFTER_MS).toBe(60_000);
    expect(MAKE_YOUR_OWN).toBe('Make your own travel map, free');
  });
});
