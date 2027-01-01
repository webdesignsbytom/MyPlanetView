// "Download my data": the file's shape (src/utils/dataExport.js), pure.
import { describe, expect, it } from 'vitest';
import {
  encodeExportCursor,
  exportAccountView,
  exportFileName,
  exportFileOf,
  exportMapView,
  exportPhotoView,
  exportUploadView,
  mapBinFields,
  onBinnedMapFields,
  pageOf,
  parseExportCursor,
  photoFileName,
} from '../src/utils/dataExport.js';
import { MAP_BIN_DAYS, binPurgeAt } from '../src/utils/mapBin.js';
import { DAY_MS } from '../src/utils/time.js';

const ID = '3f6c1a2b-0000-4000-8000-000000000001';
const variant = (size, contentType = 'image/jpeg') => ({ size, width: 100, height: 80, media: { key: `k-${size}`, contentType, bytes: 1234 } });

describe('cursors and pages', () => {
  it('round-trips a cursor, and refuses one that can’t be one', () => {
    const createdAt = new Date('2026-06-01T12:00:00.000Z');
    const cursor = encodeExportCursor({ id: ID, createdAt });
    expect(parseExportCursor(cursor)).toEqual({ ok: true, value: { createdAt, id: ID } });
    expect(parseExportCursor(undefined)).toEqual({ ok: true, value: null });
    for (const bad of ['x', `abc.${ID}`, '123.not-a-uuid', `.${ID}`, ['1']]) expect(parseExportCursor(bad).ok).toBe(false);
  });

  it('pages: one extra row means there’s another page, cursored at the last row kept', () => {
    const rows = [1, 2, 3].map((n) => ({ id: ID.replace(/1$/, String(n)), createdAt: new Date(n * 1000) }));
    expect(pageOf(rows, 3)).toEqual({ rows, nextCursor: null });
    expect(pageOf(rows, 2)).toEqual({ rows: rows.slice(0, 2), nextCursor: encodeExportCursor(rows[1]) });
  });
});

describe('photos', () => {
  const photo = {
    id: ID,
    kind: 'PHOTO',
    caption: 'Tram',
    takenAt: new Date('2026-05-01T10:00:00Z'),
    createdAt: new Date('2026-05-02T10:00:00Z'),
    countryCode: 'PT',
    latitude: 38.7,
    longitude: -9.1,
    hidden: false,
    width: 4000,
    height: 3000,
    uploaderId: 'me',
    uploader: { name: 'Me' },
    variants: [variant('THUMB', 'image/webp'), variant('DISPLAY', 'image/webp'), variant('PRINT')],
    landmarks: [{ landmarkId: 'lm', source: 'GPS', confirmed: true, confirmedAt: new Date('2026-05-03T00:00:00Z'), distanceM: 40, landmark: { name: 'Belém Tower' } }],
  };

  it('links the best copy kept: the original, else the print copy; a video has none', () => {
    expect(exportFileOf({ ...photo, variants: [...photo.variants, variant('ORIGINAL', 'image/png')] }).size).toBe('ORIGINAL');
    expect(exportFileOf(photo).size).toBe('PRINT');
    expect(exportFileOf({ ...photo, kind: 'VIDEO', variants: [] })).toBeNull();
    expect(exportFileName(photo, exportFileOf(photo))).toBe('photo-2026-05-01-3f6c1a2b.jpg');
  });

  // The photo viewer's download is named the same (17 Dec 2026, the user's report)
  it('names a photo file by its day, else the day uploaded, its id and its type', () => {
    expect(photoFileName(photo, 'png')).toBe('photo-2026-05-01-3f6c1a2b.png');
    expect(photoFileName({ id: ID, takenAt: null, createdAt: new Date('2026-12-17T09:00:00Z') }, undefined)).toBe('photo-2026-12-17-3f6c1a2b.jpg');
    expect(photoFileName({ id: ID, takenAt: null, createdAt: null }, 'webp')).toBe('photo-undated-3f6c1a2b.webp');
  });

  it('keeps the position, the landmarks and who uploaded it', () => {
    const view = exportPhotoView(photo, { userId: 'me', fileUrl: 'https://signed' });
    expect(view).toMatchObject({
      latitude: 38.7,
      uploadedByYou: true,
      uploadedBy: 'Me',
      landmarks: [{ landmarkId: 'lm', name: 'Belém Tower', confirmed: true, confirmedAt: '2026-05-03T00:00:00.000Z' }],
      file: { copy: 'PRINT', contentType: 'image/jpeg', url: 'https://signed' },
    });
    const video = exportPhotoView({ ...photo, kind: 'VIDEO', durationS: 42, videoState: 'READY', variants: [] }, { userId: 'you' });
    expect(video).toMatchObject({ file: null, lengthSeconds: 42, uploadedByYou: false });
    expect(video.fileNote).toMatch(/Mux/);
  });
});

describe('the account and a map', () => {
  it('says which plan is in force, and lists the maps and trips', () => {
    const now = new Date('2026-11-16T00:00:00Z');
    const view = exportAccountView({
      user: { id: 'u', name: 'Ann', email: 'ann@example.com', emailVerified: true, createdAt: now },
      profile: { username: null, homeCountryCode: 'GB', mapSettings: { style: 'animated' }, promoCode: { code: 'SAMTRAVELS' }, promoTrialUsedAt: null },
      subscription: null,
      grants: [{ plan: 'PREMIUM', startsAt: new Date('2026-01-01Z'), endsAt: new Date('2027-01-01Z'), reason: 'Creator' }],
      ownedMaps: [{ id: 'm', name: 'Mine', isDefault: true, createdAt: now }],
      mapMemberships: [{ role: 'VIEWER', createdAt: now, map: { id: 'o', name: 'Theirs', owner: { name: 'Bo' } } }],
      tripMemberships: [],
      photosOnOtherMaps: 0,
      now,
    });
    expect(view.plan.inForce).toEqual({ id: 'PREMIUM', name: 'First Class', from: 'COMPLIMENTARY' });
    expect(view.account).toMatchObject({ homeCountryCode: 'GB', signedUpWithPromoCode: 'SAMTRAVELS', mapSettings: { style: 'animated' } });
    expect(view.mapsSharedWithYou).toEqual([{ id: 'o', name: 'Theirs', owner: 'Bo', role: 'VIEWER', since: now.toISOString() }]);
    expect(view.linksWorkUntil).toBe('2026-11-23T00:00:00.000Z');
  });

  it('puts each trip’s stops, travellers and people with the trip, and dates as days', () => {
    const empty = { members: [], invites: [], tripMembers: [], tripInvites: [], tripLinks: [], moments: [], momentTravellers: [], momentPhotos: [], goals: [], badges: [], stampPhotos: [] };
    const view = exportMapView(
      {
        ...empty,
        map: { id: 'm', name: 'Mine', createdAt: new Date(0), updatedAt: new Date(0) },
        travellers: [{ id: 't', name: 'Ann', userId: 'u', createdAt: new Date(0) }],
        visits: [{ countryCode: 'PT', status: 'VISITED', source: 'MANUAL', firstVisitedOn: new Date('2019-04-02T00:00:00Z'), createdAt: new Date(0), updatedAt: new Date(0) }],
        trips: [{ id: 'trip', title: 'Lisbon', status: 'COMPLETED', startDate: new Date('2019-04-01T00:00:00Z'), endDate: null, createdAt: new Date(0), updatedAt: new Date(0) }],
        stops: [
          { id: 's', tripId: 'trip', position: 0, countryCode: 'PT', landmarkId: 'lm', landmark: { name: 'Belém Tower' }, latitude: null, longitude: null },
          // An imported step's exact spot (2 Jan 2027): the owner's export keeps it
          { id: 's2', tripId: 'trip', position: 1, countryCode: 'PT', placeName: 'Sintra', latitude: 38.7975, longitude: -9.3904 },
        ],
        tripTravellers: [{ tripId: 'trip', travellerId: 't' }],
        photoCount: 0,
      },
      { userId: 'u' }
    );
    expect(view.travellers[0]).toMatchObject({ isYou: true, linkedToAnAccount: true });
    expect(view.countries[0].firstVisitedOn).toBe('2019-04-02');
    expect(view.trips[0]).toMatchObject({
      startDate: '2019-04-01',
      endDate: null,
      travellerIds: ['t'],
      stops: [
        { landmarkName: 'Belém Tower', placeName: null, spot: null },
        { placeName: 'Sintra', spot: { latitude: 38.7975, longitude: -9.3904 } },
      ],
    });
  });

  // 15 Dec 2026: a moment's people met there, by name, go with it
  it('gives each moment the people met there, and none for one without', () => {
    const moment = (id, extra = {}) => ({ id, kind: 'MEAL', title: 'Dinner', text: null, happenedOn: null, datePrecision: null, countryCode: 'ID', landmarkId: null, placeName: null, latitude: null, longitude: null, spotShared: false, tripId: null, hidden: false, bucketItemId: null, createdAt: new Date(0), updatedAt: new Date(0), ...extra });
    const view = exportMapView(
      {
        members: [], invites: [], tripMembers: [], tripInvites: [], tripLinks: [], momentTravellers: [], momentPhotos: [], goals: [], badges: [], stampPhotos: [], trips: [], stops: [], tripTravellers: [], visits: [],
        map: { id: 'm', name: 'Mine', createdAt: new Date(0), updatedAt: new Date(0) },
        travellers: [],
        moments: [moment('a', { peopleMet: ['Ketut', 'Made'] }), moment('b', { peopleMet: undefined })],
        photoCount: 0,
      },
      { userId: 'u' }
    );
    expect(view.moments.map((m) => m.peopleMet)).toEqual([['Ketut', 'Made'], []]);
  });

  // 2 Jan 2027, the user: a landmark ticked "been here" has the day they were there
  it('gives each landmark ticked "been here" the day they were there, as a day, beside when it was ticked', () => {
    const view = exportMapView(
      {
        members: [], invites: [], tripMembers: [], tripInvites: [], tripLinks: [], momentTravellers: [], momentPhotos: [], goals: [], badges: [], stampPhotos: [], trips: [], stops: [], tripTravellers: [], visits: [], moments: [],
        map: {
          id: 'm',
          name: 'Mine',
          createdAt: new Date(0),
          updatedAt: new Date(0),
          landmarkVisits: [
            { landmarkId: 'l1', createdAt: new Date('2026-12-30T10:00:00Z'), beenOn: new Date('2019-07-14'), landmark: { name: 'Colosseum', countryCode: 'IT' } },
            { landmarkId: 'l2', createdAt: new Date('2026-12-31T10:00:00Z'), beenOn: null, landmark: { name: 'Big Ben', countryCode: 'GB' } },
          ],
        },
        travellers: [],
        photoCount: 0,
      },
      { userId: 'u' }
    );
    expect(view.landmarksBeenTo).toEqual([
      { landmarkId: 'l1', name: 'Colosseum', countryCode: 'IT', since: '2026-12-30T10:00:00.000Z', beenOn: '2019-07-14' },
      { landmarkId: 'l2', name: 'Big Ben', countryCode: 'GB', since: '2026-12-31T10:00:00.000Z', beenOn: null },
    ]);
  });
});

// 2 Jan 2027, the browser test run's finding 45: a map in the bin was listed like any other; the
// user: "yes add the deleted date note to my data download"
describe('maps in the bin', () => {
  const deletedAt = new Date('2027-01-01T10:00:00Z');
  const goes = '2027-01-31T10:00:00.000Z';
  const now = new Date('2027-01-02T00:00:00Z');
  const account = (extra) =>
    exportAccountView({
      user: { id: 'u', name: 'Ann', email: 'ann@example.com', emailVerified: true, createdAt: now },
      profile: null,
      subscription: null,
      grants: [],
      ownedMaps: [],
      mapMemberships: [],
      tripMemberships: [],
      photosOnOtherMaps: 0,
      now,
      ...extra,
    });

  it('goes for good on the clean-up’s own day: MAP_BIN_DAYS after it was deleted', () => {
    const fields = mapBinFields(deletedAt);
    expect(fields.goesForGoodAt).toBe(binPurgeAt(deletedAt).toISOString());
    expect(Date.parse(fields.goesForGoodAt) - deletedAt.getTime()).toBe(MAP_BIN_DAYS * DAY_MS);
    expect(fields).toEqual({
      deletedAt: '2027-01-01T10:00:00.000Z',
      goesForGoodAt: goes,
      binNote: 'Deleted on 1 Jan 2027 and in the bin. It goes for good on 31 Jan 2027, unless you restore it from Your maps before then.',
    });
  });

  it('gives a live map none of it', () => {
    expect(mapBinFields(null)).toEqual({});
    expect(mapBinFields(undefined, 'member')).toEqual({});
    expect(onBinnedMapFields(null, 'trip')).toEqual({});
  });

  it('marks a map you own in the bin in mapsYouOwn, and leaves a live one as it was', () => {
    const view = account({
      ownedMaps: [
        { id: 'live', name: 'Mine', isDefault: true, createdAt: now, deletedAt: null },
        { id: 'old', name: 'My map', isDefault: false, createdAt: now, deletedAt },
      ],
    });
    expect(view.mapsYouOwn[0]).toEqual({ id: 'live', name: 'Mine', isDefault: true, createdAt: now.toISOString() });
    expect(view.mapsYouOwn[1]).toMatchObject({ id: 'old', deletedAt: deletedAt.toISOString(), goesForGoodAt: goes, binNote: expect.stringContaining('restore it from Your maps') });
  });

  it('marks a map shared with you that its owner binned, saying who can save it', () => {
    const shared = (role, map) => ({ role, createdAt: now, map: { id: role, name: 'Theirs', owner: { name: 'Bo' }, ...map } });
    const view = account({
      mapMemberships: [shared('VIEWER', { deletedAt }), shared('CO_OWNER', { deletedAt }), shared('EDITOR', { deletedAt: null })],
    });
    const [viewer, coOwner, live] = view.mapsSharedWithYou;
    expect(viewer.binNote).toBe('Deleted by its owner on 1 Jan 2027 and in the bin. It goes for good on 31 Jan 2027, unless they restore it before then.');
    expect(coOwner.binNote).toBe(
      'Deleted by its owner on 1 Jan 2027 and in the bin. It goes for good on 31 Jan 2027, unless they restore it or you keep it from Your maps before then.'
    );
    expect(coOwner).toMatchObject({ deletedAt: deletedAt.toISOString(), goesForGoodAt: goes });
    expect(live).toEqual({ id: 'EDITOR', name: 'Theirs', owner: 'Bo', role: 'EDITOR', since: now.toISOString() });
  });

  it('marks a trip shared with you on a map in the bin, and a live one not', () => {
    const trip = (id, deleted) => ({ role: 'VIEWER', createdAt: now, trip: { id, title: 'Rome', map: { name: 'Theirs', owner: { name: 'Bo' }, deletedAt: deleted } } });
    const [binned, live] = account({ tripMemberships: [trip('a', deletedAt), trip('b', null)] }).tripsSharedWithYou;
    expect(binned).toMatchObject({
      mapDeletedAt: deletedAt.toISOString(),
      goesForGoodAt: goes,
      binNote: 'Its map was deleted on 1 Jan 2027 and is in the bin. The trip goes for good with it on 31 Jan 2027, unless the map is restored before then.',
    });
    expect(live).not.toHaveProperty('binNote');
    expect(live).not.toHaveProperty('mapDeletedAt');
  });

  it('marks the map’s own export, and your photo or video on someone else’s map in the bin', () => {
    const rows = { members: [], invites: [], tripMembers: [], tripInvites: [], tripLinks: [], moments: [], momentTravellers: [], momentPhotos: [], goals: [], badges: [], stampPhotos: [], trips: [], stops: [], tripTravellers: [], visits: [], travellers: [], photoCount: 0 };
    const map = (deleted) => exportMapView({ ...rows, map: { id: 'm', name: 'My map', createdAt: now, updatedAt: now, deletedAt: deleted } }, { userId: 'u' });
    expect(map(deletedAt)).toMatchObject({ deletedAt: deletedAt.toISOString(), goesForGoodAt: goes, binNote: expect.stringMatching(/^Deleted on 1 Jan 2027/) });
    expect(map(null)).not.toHaveProperty('goesForGoodAt');

    const photo = { id: ID, kind: 'PHOTO', createdAt: now, uploaderId: 'u', variants: [], mapId: 'o', map: { name: 'Theirs', owner: { name: 'Bo' }, deletedAt } };
    expect(exportUploadView(photo, { userId: 'u' })).toMatchObject({ mapId: 'o', mapDeletedAt: deletedAt.toISOString(), goesForGoodAt: goes, binNote: expect.stringContaining('The photo goes for good') });
    expect(exportUploadView({ ...photo, kind: 'VIDEO' }, { userId: 'u' }).binNote).toContain('The video goes for good');
    expect(exportUploadView({ ...photo, map: { ...photo.map, deletedAt: null } }, { userId: 'u' })).not.toHaveProperty('binNote');
  });
});
