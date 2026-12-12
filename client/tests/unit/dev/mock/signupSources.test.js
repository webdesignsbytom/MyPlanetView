// @vitest-environment node
// Mock mode's sign-ups by source (src/dev/mock/signupSources.js) and the admin's words
// (src/utils/admin/signupSources.js): the server's rules, compared here.
import { describe, expect, it } from 'vitest';
import * as server from '../../../../../server/src/utils/signupSources.js';
import { signupFunnelRows, signupSourcesView } from '@/dev/mock/signupSources';
import { FUNNEL_STEPS, STEP_WORDS, shareOf, sourceWords } from '@/utils/admin/signupSources';

const NOW = new Date('2026-12-10T12:00:00Z');
const daysAgo = (n) => new Date(NOW.getTime() - n * 86_400_000).toISOString();

describe('the funnel', () => {
  it('has the server’s steps, each with its words', () => {
    expect(FUNNEL_STEPS).toEqual(server.FUNNEL_STEPS);
    for (const step of FUNNEL_STEPS) expect(STEP_WORDS[step]).toBeTruthy();
  });

  it('shapes rows as the server does', () => {
    const row = (source, recent, n) => ({ source, recent, ...Object.fromEntries(FUNNEL_STEPS.map((step, i) => [step, Math.max(0, n - i)])) });
    const rows = [row('shared-map', true, 5), row('shared-map', false, 3), row('google', false, 9), row('', false, 20), row('vs', true, 9)];
    expect(signupSourcesView(rows)).toEqual(server.signupSourcesView(rows));
    expect(signupSourcesView([])).toEqual(server.signupSourcesView([]));
  });

  it('counts the store’s accounts at each step, as the server’s query', () => {
    const db = {
      users: [
        { id: 'a', signupSource: 'shared-map', emailVerified: true, createdAt: daysAgo(2) },
        { id: 'b', signupSource: 'shared-map', emailVerified: false, createdAt: daysAgo(40) },
        { id: 'c', createdAt: daysAgo(1) },
      ],
      maps: [
        { id: 'm1', ownerId: 'a', linkAccess: 'RESTRICTED' },
        { id: 'm2', ownerId: 'b', linkAccess: 'RESTRICTED' },
      ],
      travellers: [{ mapId: 'm2', birthCountryCode: 'IE' }],
      // b's only visit is their birthplace: no country marked
      visits: [
        { mapId: 'm1', countryCode: 'FR', status: 'VISITED' },
        { mapId: 'm2', countryCode: 'IE', status: 'VISITED' },
        { mapId: 'm2', countryCode: 'JP', status: 'WANT_TO_GO' },
      ],
      photos: [{ uploaderId: 'a' }],
      trips: [{ mapId: 'm2', linkAccess: 'ANYONE_WITH_LINK' }],
      invites: [{ invitedById: 'c' }],
      planTrials: [{ userId: 'a' }],
      subscriptions: [
        { userId: 'a', status: 'trialing' },
        { userId: 'c', status: 'active' },
      ],
    };
    const view = signupSourcesView(signupFunnelRows(db, NOW));
    const [shared, none] = view.sources;
    expect(shared.source).toBe('shared-map');
    expect(shared.allTime).toEqual({ signedUp: 2, verified: 1, markedCountry: 1, addedPhoto: 1, shared: 1, trial: 1, paying: 0 });
    expect(shared.recent).toEqual({ signedUp: 1, verified: 1, markedCountry: 1, addedPhoto: 1, shared: 0, trial: 1, paying: 0 });
    expect(none).toMatchObject({ source: null, allTime: { signedUp: 1, verified: 1, shared: 1, paying: 1 } });
  });
});

describe('the words', () => {
  it('names each kind, shows a tag as written, and says when none was noted', () => {
    for (const source of [...server.SHARE_PAGE_SOURCES, ...server.REFERRER_SOURCES, server.DIRECT_SOURCE]) {
      expect(sourceWords(source)).not.toMatch(/^Tag /);
    }
    expect(sourceWords('creator')).toBe('A creator’s link (tag “creator”)');
    expect(sourceWords('spring-post')).toBe('Tag “spring-post”');
    expect(sourceWords(null)).toBe('Not noted (before 10 Dec 2026)');
  });

  it('gives a share of the whole, or a dash with none', () => {
    expect(shareOf(1, 3)).toBe('33%');
    expect(shareOf(0, 0)).toBe('–');
  });
});
