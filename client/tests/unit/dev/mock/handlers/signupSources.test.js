// Mock mode: where sign-ups come from (docs/API.md "Where sign-ups come from"): the sign-up's
// source kept on the account, the shared replies' invite for someone signed out, and the
// admin's counts by source and step.
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { ADMIN, SAM, USER, db, freshStore, get, post, put, registerAllRoutes, signIn, signOut, testUser } from '../mockApi';

beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

const SAM_LINK = 'SAMG4PYEAR22';
const WORLD_TRIP_LINK = 'WRDTRP9FFA4X';

describe('the sign-up’s source', () => {
  const signUp = (extra) => post('/api/auth/sign-up/email', { email: 'new@example.test', password: 'Travel#2026', name: 'Nia', ...extra });

  it('is kept on the account, cleaned as the server cleans it', async () => {
    signOut();
    expect((await signUp({ signupSource: ' Shared-Map ' })).status).toBe(200);
    expect(testUser().signupSource).toBe('shared-map');
  });

  it('is left off for anything else', async () => {
    signOut();
    await signUp({ signupSource: 'https://example.com/?code=ABCD' });
    expect(testUser().signupSource).toBeNull();
  });
});

describe('a share link’s free month', () => {
  it('gives someone signed out the owner’s first name and own code, made once and saved', async () => {
    signOut();
    const { data } = await get(`/api/shared/${SAM_LINK}`);
    expect(data.invite).toEqual({ from: 'Sam', code: expect.stringMatching(/^SAM[2-9A-Z]{4}$/) });
    expect(db().promoCodes.find((p) => p.code === data.invite.code).ownerId).toBe(SAM);
    expect(localStorage.getItem('mpvMockStore.v7')).toContain(data.invite.code);
    expect((await get(`/api/shared/${SAM_LINK}`)).data.invite.code).toBe(data.invite.code);
  });

  it('carries the trip’s map owner’s on a shared trip', async () => {
    signOut();
    const { data } = await get(`/api/shared/${WORLD_TRIP_LINK}`);
    expect(data.resource).toBe('trip');
    expect(data.invite).toEqual({ from: 'Charlie', code: expect.stringMatching(/^CHARLIE/) });
  });

  it('is never for someone signed in', async () => {
    signIn();
    expect((await get(`/api/shared/${SAM_LINK}`)).data.invite).toBeNull();
  });

  it('has no code when the owner turns it off, isn’t verified or is deactivated', async () => {
    expect((await put('/api/users/map-settings', { mapSettings: { offerFreeMonth: false } })).status).toBe(200);
    signOut();
    expect((await get(`/api/shared/${WORLD_TRIP_LINK}`)).data.invite).toEqual({ from: 'Charlie', code: null });
    db().users.find((u) => u.id === SAM).emailVerified = false;
    expect((await get(`/api/shared/${SAM_LINK}`)).data.invite).toEqual({ from: 'Sam', code: null });
    db().users.find((u) => u.id === SAM).emailVerified = true;
    db().users.find((u) => u.id === SAM).isActive = false;
    expect((await get(`/api/shared/${SAM_LINK}`)).data.invite.code).toBeNull();
  });
});

describe('the admin’s sign-ups by source', () => {
  it('is for admins only', async () => {
    expect((await get('/api/users/admin/sign-up-sources')).status).toBe(403);
  });

  it('counts the seeded accounts by source and step', async () => {
    testUser().role = 'ADMIN';
    const { status, data } = await get('/api/users/admin/sign-up-sources');
    expect(status).toBe(200);
    const bySource = Object.fromEntries(data.signupSources.sources.map((s) => [s.source, s.allTime]));
    expect(bySource.creator.signedUp).toBe(2);
    expect(bySource['shared-map']).toMatchObject({ signedUp: 1, verified: 1, shared: 1 });
    // The test user: verified, places marked, photos, shared, paying
    expect(bySource.google).toMatchObject({ signedUp: 1, verified: 1, markedCountry: 1, addedPhoto: 1, shared: 1, paying: 1 });
    // The admin's own account predates sources
    expect(data.signupSources.sources.at(-1).source).toBeNull();
    expect(data.signupSources.totals.allTime.signedUp).toBe(db().users.length);
    expect(db().users.some((u) => u.id === ADMIN && !u.signupSource)).toBe(true);
    expect(USER).toBe(testUser().id);
  });
});
