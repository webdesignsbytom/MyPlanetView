// A trip's `canLeave` (controllers/trips.js tripReply, controllers/helpers/views.js tripDetailView;
// 1 Jan 2027, the browser test run's finding 39): Ella, a viewer of Riley's map who isn't on the
// trip herself, was offered "Remove me from this trip", which answered "That person doesn't have
// access". The reply now says whether the caller has their own TripMember row. Against the real
// database: tests/integration/trips.test.js "a trip-only editor"
import { beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('../src/domain/trips.js', async (importOriginal) => ({
  ...(await importOriginal()),
  findTripDetail: vi.fn(),
  findTripMember: vi.fn(),
  findTripLinksOnUsersMaps: vi.fn(async () => []),
  hasEditableMapOtherThan: vi.fn(async () => false),
}));
vi.mock('../src/services/travel/plans.js', async (importOriginal) => ({ ...(await importOriginal()), loadUploadRules: vi.fn(async () => ({ locked: false })) }));

const { findTripDetail, findTripMember } = await import('../src/domain/trips.js');
const { tripView } = await import('../src/controllers/trips.js');
const { tripDetailView } = await import('../src/controllers/helpers/views.js');

const TRIP_ID = '7d2e9a10-2222-4b3c-8d4e-000000000003';
const detail = {
  id: TRIP_ID,
  mapId: '0b6f4c1e-1111-4a2b-9c3d-000000000001',
  map: { name: 'Riley’s travels', splitUk: false, ownerId: 'riley', travellers: [] },
  title: 'Lisbon weekend',
  description: null,
  status: 'COMPLETED',
  startDate: new Date('2026-05-01'),
  endDate: new Date('2026-05-03'),
  coverPhoto: null,
  coverPhotoId: null,
  travellers: [],
  companions: [],
  stops: [],
};

beforeEach(() => {
  vi.mocked(findTripDetail).mockReset().mockResolvedValue(detail);
  vi.mocked(findTripMember).mockReset().mockResolvedValue(null);
});

describe('tripDetailView canLeave', () => {
  it('is true only with the caller’s own trip row', async () => {
    expect((await tripDetailView(detail, 'VIEWER', { mapRole: 'VIEWER', tripMember: { role: 'VIEWER' } })).canLeave).toBe(true);
    expect((await tripDetailView(detail, 'VIEWER', { mapRole: 'VIEWER' })).canLeave).toBe(false);
    expect((await tripDetailView(detail, 'VIEWER', { mapRole: 'VIEWER', tripMember: null })).canLeave).toBe(false);
  });
});

// 2 Jan 2027, the user: "give editors sharing too": the map's editors manage a trip's sharing, as its
// owner and co-owners do; someone on the trip alone (their trip role EDITOR) doesn't
describe('tripDetailView canManageSharing', () => {
  it('goes by the role on the trip’s map, never the trip role', async () => {
    for (const mapRole of ['OWNER', 'CO_OWNER', 'EDITOR']) {
      expect((await tripDetailView(detail, mapRole, { mapRole })).canManageSharing).toBe(true);
    }
    expect((await tripDetailView(detail, 'VIEWER', { mapRole: 'VIEWER' })).canManageSharing).toBe(false);
    // On the trip alone as an editor, and a map viewer who edits the trip
    expect((await tripDetailView(detail, 'EDITOR', { mapRole: null, tripMember: { role: 'EDITOR' } })).canManageSharing).toBe(false);
    expect((await tripDetailView(detail, 'EDITOR', { mapRole: 'VIEWER', tripMember: { role: 'EDITOR' } })).canManageSharing).toBe(false);
    // Through a share link: no map role
    expect((await tripDetailView(detail, 'VIEWER')).canManageSharing).toBe(false);
  });
});

describe('tripView for the caller', () => {
  it('a viewer of the map who isn’t on the trip: can’t leave it, and can open the map', async () => {
    const trip = await tripView(TRIP_ID, 'VIEWER', 'VIEWER', { forUser: 'ella' });
    expect(findTripMember).toHaveBeenCalledWith(TRIP_ID, 'ella');
    expect(trip).toMatchObject({ role: 'VIEWER', canLeave: false, canOpenMap: true, mapName: 'Riley’s travels' });
  });

  it('someone on the trip itself: can leave it, whether or not they’re on the map', async () => {
    vi.mocked(findTripMember).mockResolvedValue({ role: 'EDITOR' });
    expect(await tripView(TRIP_ID, 'EDITOR', null, { forUser: 'guest' })).toMatchObject({ canLeave: true, canOpenMap: false });
    expect(await tripView(TRIP_ID, 'EDITOR', 'VIEWER', { forUser: 'both' })).toMatchObject({ canLeave: true, canOpenMap: true });
  });

  it('the map’s owner: nothing to leave', async () => {
    expect(await tripView(TRIP_ID, 'OWNER', 'OWNER', { forUser: 'riley' })).toMatchObject({ canLeave: false });
  });

  it('through a share link (no caller): never asks, never offers it', async () => {
    const trip = await tripView(TRIP_ID, 'VIEWER');
    expect(findTripMember).not.toHaveBeenCalled();
    expect(trip.canLeave).toBe(false);
  });
});
