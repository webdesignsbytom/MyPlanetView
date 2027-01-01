// A trip stop's exact spot (2 Jan 2027, the user: "yes keep the exact spot for imported stops"):
// GPS, so only the trip's editors are sent it (controllers/helpers/views.js tripDetailView), as a
// photo's location; the owner's own export keeps it (utils/dataExport.js). Against the real
// database: tests/integration/imports.test.js "keeps each step's exact spot"
import { describe, expect, it, vi } from 'vitest';

vi.mock('../src/services/travel/plans.js', async (importOriginal) => ({ ...(await importOriginal()), loadUploadRules: vi.fn(async () => ({ locked: false })) }));

const { tripDetailView } = await import('../src/controllers/helpers/views.js');

const stop = (over = {}) => ({
  id: 's1',
  position: 0,
  countryCode: 'PT',
  landmarkId: null,
  landmark: null,
  placeName: 'Sintra',
  latitude: 38.7975,
  longitude: -9.3904,
  arriveOn: new Date('2026-05-01'),
  leaveOn: null,
  notes: null,
  ...over,
});
const detail = (stops) => ({
  id: '7d2e9a10-2222-4b3c-8d4e-000000000003',
  mapId: '0b6f4c1e-1111-4a2b-9c3d-000000000001',
  map: { name: 'Riley’s travels', splitUk: false, ownerId: 'riley', travellers: [] },
  title: 'Portugal by train',
  description: null,
  status: 'COMPLETED',
  startDate: new Date('2026-05-01'),
  endDate: new Date('2026-05-03'),
  coverPhoto: null,
  coverPhotoId: null,
  travellers: [],
  companions: [],
  stops,
});

describe('tripDetailView: a stop’s exact spot', () => {
  it('goes to the owner, co-owners and editors', async () => {
    for (const role of ['OWNER', 'CO_OWNER', 'EDITOR']) {
      const [s] = (await tripDetailView(detail([stop()]), role, { mapRole: role })).stops;
      expect(s).toMatchObject({ placeName: 'Sintra', latitude: 38.7975, longitude: -9.3904 });
    }
  });

  it('is null for an editor when the stop has none', async () => {
    const [s] = (await tripDetailView(detail([stop({ latitude: null, longitude: null })]), 'EDITOR', { mapRole: 'EDITOR' })).stops;
    expect(s).toMatchObject({ latitude: null, longitude: null });
  });

  it('never goes to a viewer, not even as null', async () => {
    const [s] = (await tripDetailView(detail([stop()]), 'VIEWER', { mapRole: 'VIEWER' })).stops;
    expect(s.placeName).toBe('Sintra');
    expect('latitude' in s).toBe(false);
    expect('longitude' in s).toBe(false);
  });
});
