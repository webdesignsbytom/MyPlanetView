// Mock mode's traveller passport page (dev/mock/passport.js passportTravellerView and the PATCH
// in handlers/passport.js; 25 Nov 2026): the server's rules over the store.
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { receiveMockUpload } from '@/dev/mock/uploads';
import { session } from '@/dev/mock/store';
import { HOME_MAP, SAM_MAP, db, freshStore, get, patch, post, registerAllRoutes, setVerified, stubObjectUrls } from '../mockApi';
import { EVENT_MESSAGES } from '../../../../../../server/src/utils/responses/responses.js';

beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

const route = (id = 'trav-test', map = HOME_MAP) => `/api/maps/${map}/travellers/${id}/passport`;
const curly = (text) => text.replace(/'/g, '’');
const charlie = async () => (await get(`/api/maps/${HOME_MAP}/passport`)).data.passport.travellers.find((t) => t.id === 'trav-test');

describe('a traveller’s passport page in the mock', () => {
  it('has the details the map knows, the date of birth for editors, home and who may change it', async () => {
    const { passport } = (await get(`/api/maps/${HOME_MAP}/passport`)).data;
    expect(passport.map).toMatchObject({ homeCountryCode: 'GB', canEdit: true });
    expect(await charlie()).toMatchObject({
      name: 'Charlie',
      birthCountryCode: 'GB',
      birthDate: '1990-01-14',
      issuedOn: expect.stringMatching(/^\d{4}-\d{2}-\d{2}$/),
      travellingSince: expect.stringMatching(/^\d{4}-\d{2}-\d{2}$/),
      photo: null,
      signature: null,
    });
    // A viewer (the test user on Sam's map) gets no dates of birth and can't change anything
    const sams = (await get(`/api/maps/${SAM_MAP}/passport`)).data.passport;
    expect(sams.map.canEdit).toBe(false);
    expect(sams.travellers[0]).not.toHaveProperty('birthDate');
  });

  it('takes one of the map’s photos, cropped, and a drawn signature', async () => {
    const photo = await patch(route(), { photo: { photoId: 'photo-colosseum', focusX: 0.25, focusY: 0.4, zoom: 2 } });
    expect(photo.status).toBe(200);
    expect(photo.data.traveller.photo).toMatchObject({ source: 'MAP', photoId: 'photo-colosseum', focusX: 0.25, focusY: 0.4, zoom: 2 });
    const signed = await patch(route(), { signature: 'M10 50 L40 30' });
    expect(signed.data.traveller.signature).toBe('M10 50L40 30');
    expect(await charlie()).toMatchObject({ photo: { source: 'MAP' }, signature: 'M10 50L40 30' });
  });

  it('refuses what the server refuses, in its words', async () => {
    const hidden = await patch(route(), { photo: { photoId: 'photo-hidden' } });
    expect(hidden.status).toBe(400);
    expect(hidden.body.message).toBe(curly(EVENT_MESSAGES.passportPhotoInvalid));
    expect((await patch(route(), { photo: { photoId: 'photo-colosseum', zoom: 9 } })).status).toBe(400);
    const badSignature = await patch(route(), { signature: 'M1 1' });
    expect(badSignature.body.message).toBe(curly(EVENT_MESSAGES.signatureInvalid));
    expect((await patch(route(), {})).status).toBe(400);
    expect((await patch(route('nobody'), { signature: null })).status).toBe(404);
    expect([403, 404]).toContain((await patch(route('trav-sam', SAM_MAP), { signature: null })).status);
    setVerified(false);
    expect((await patch(route(), { signature: null })).status).toBe(403);
  });

  it('shows a linked account’s picture until a photo is chosen, and takes both off with null', async () => {
    db().users[0].image = '/avatars/charlie.webp';
    expect((await charlie()).photo).toMatchObject({ source: 'ACCOUNT', url: '/avatars/charlie.webp' });
    await patch(route(), { photo: { photoId: 'photo-dam' }, signature: 'M1 1L9 9' });
    expect((await charlie()).photo.source).toBe('MAP');
    await patch(route(), { photo: null, signature: null });
    expect(await charlie()).toMatchObject({ photo: { source: 'ACCOUNT' }, signature: null });
  });
});

// 11 Dec 2026, the user's wish: "i should also be allowed to upload one"
describe('a passport photo uploaded in the mock', () => {
  beforeEach(() => stubObjectUrls());

  const presign = (body = { contentType: 'image/webp', bytes: 4 }, id = 'trav-test', map = HOME_MAP) =>
    post(`/api/maps/${map}/travellers/${id}/passport/photo/presign`, body);
  async function upload(id = 'trav-test') {
    const signed = await presign(undefined, id);
    expect(signed.status).toBe(200);
    await receiveMockUpload(signed.data.upload.url, new Blob(['abcd']), 'image/webp');
    return signed.data.key;
  }

  it('is presigned as the server’s, in its words, for the map’s editors with a verified address', async () => {
    const signed = await presign();
    expect(signed.data.key).toMatch(/^myplanetview\/portraits\/map-home\/face-.+\.webp$/);
    expect((await presign({ contentType: 'image/heic', bytes: 4 })).body.message).toBe(curly(EVENT_MESSAGES.portraitPictureType));
    expect((await presign({ contentType: 'image/png', bytes: 6 * 1024 * 1024 })).status).toBe(413);
    expect((await presign(undefined, 'nobody')).status).toBe(404);
    expect([403, 404]).toContain((await presign(undefined, 'trav-sam', SAM_MAP)).status);
    setVerified(false);
    expect((await presign()).status).toBe(403);
  });

  it('is saved with its crop, shown as uploaded, re-placed with `current`, and deleted once replaced', async () => {
    const key = await upload();
    const saved = await patch(route(), { photo: { key, focusX: 0.3, zoom: 2 } });
    expect(saved.status).toBe(200);
    expect(saved.data.traveller.photo).toMatchObject({ source: 'UPLOAD', photoId: null, focusX: 0.3, zoom: 2 });
    expect(saved.data.traveller.photo.url).toBe(session.blobs.get(key));
    const moved = await patch(route(), { photo: { current: true, focusX: 0.7, zoom: 1.5 } });
    expect(moved.data.traveller.photo).toMatchObject({ source: 'UPLOAD', focusX: 0.7, zoom: 1.5 });
    // A map photo in its place deletes it
    expect((await patch(route(), { photo: { photoId: 'photo-dam' } })).data.traveller.photo.source).toBe('MAP');
    expect(session.blobs.has(key)).toBe(false);
  });

  it('refuses what the server refuses: another traveller’s, nothing sent, nothing to re-place', async () => {
    const key = await upload();
    expect((await patch(route(), { photo: { key } })).status).toBe(200);
    // One a traveller already uses
    expect((await patch(route('trav-alex'), { photo: { key } })).body.message).toBe(curly(EVENT_MESSAGES.portraitPictureInvalid));
    // Presigned, never sent
    const unsent = (await presign()).data.key;
    expect((await patch(route('trav-alex'), { photo: { key: unsent } })).status).toBe(400);
    const none = await patch(route('trav-alex'), { photo: { current: true } });
    expect(none.status).toBe(400);
    expect(none.body.message).toBe(EVENT_MESSAGES.noPortraitToPlace);
  });
});

// 11 Dec 2026, the user's report: Home was the map's, else the owner's birthplace, the same for everyone
describe('each traveller’s own home in the mock', () => {
  it('is theirs alone, shown on their passport page, never from a birthplace, and a pole is refused', async () => {
    const set = (id, body) => patch(`/api/maps/${HOME_MAP}/travellers/${id}`, body);
    expect((await set('trav-test', { homeCountryCode: 'FR' })).status).toBe(200);
    const travellers = (await get(`/api/maps/${HOME_MAP}/passport`)).data.passport.travellers;
    expect(travellers.find((t) => t.id === 'trav-test').homeCountryCode).toBe('FR');
    // The seed's couple both live in the UK; the other keeps theirs
    expect(travellers.find((t) => t.id === 'trav-alex').homeCountryCode).toBe('GB');
    expect((await set('trav-test', { birthCountryCode: 'AF' })).status).toBe(200);
    expect((await charlie()).homeCountryCode).toBe('FR');
    expect((await set('trav-test', { homeCountryCode: 'XN' })).status).toBe(400);
    expect((await set('trav-test', { homeCountryCode: '' })).data.traveller.homeCountryCode).toBeNull();
  });
});

// 26 Nov 2026, the user's wish: the passport's cover colour
describe('the passport’s cover colour in the mock', () => {
  it('is the owner’s to choose, for everyone who opens it, and null goes back to the plan’s', async () => {
    let passport = (await get(`/api/maps/${HOME_MAP}/passport`)).data.passport;
    expect(passport.map).toMatchObject({ passportColour: null, canChooseCover: true });
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportColour: 'ORANGE' })).status).toBe(400);
    // Pink (19 Dec 2026, the user's wish)
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportColour: 'PINK' })).status).toBe(200);
    expect((await get(`/api/maps/${HOME_MAP}/passport`)).data.passport.map.passportColour).toBe('PINK');
    // Purple (21 Dec 2026, the user's wish: "need 1 more colour for passports")
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportColour: 'PURPLE' })).status).toBe(200);
    expect((await get(`/api/maps/${HOME_MAP}/passport`)).data.passport.map.passportColour).toBe('PURPLE');
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportColour: 'GREEN' })).status).toBe(200);
    passport = (await get(`/api/maps/${HOME_MAP}/passport`)).data.passport;
    expect(passport.map.passportColour).toBe('GREEN');
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportColour: null })).status).toBe(200);
    expect((await get(`/api/maps/${HOME_MAP}/passport`)).data.passport.map.passportColour).toBeNull();
    // Sam's map, which the test user only views
    expect((await get(`/api/maps/${SAM_MAP}/passport`)).data.passport.map.canChooseCover).toBe(false);
  });

  // 27 Nov 2026, the user's wish: "we need an option for silver or gold lettering"
  it('takes gold, silver or bronze lettering apart from the colour, and null goes back to the plan’s', async () => {
    const lettering = async () => (await get(`/api/maps/${HOME_MAP}/passport`)).data.passport.map.passportLettering;
    expect(await lettering()).toBeNull();
    const bad = await patch(`/api/maps/${HOME_MAP}`, { passportLettering: 'COPPER' });
    expect(bad.status).toBe(400);
    expect(bad.body.message).toBe(EVENT_MESSAGES.invalidPassportLettering);
    // Bronze (21 Dec 2026, the user's wish: "i need bronze lettering option")
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportLettering: 'BRONZE' })).status).toBe(200);
    expect(await lettering()).toBe('BRONZE');
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportLettering: 'GOLD' })).status).toBe(200);
    expect(await lettering()).toBe('GOLD');
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportColour: 'TAN' })).status).toBe(200);
    expect(await lettering()).toBe('GOLD');
    expect((await get(`/api/users/export/maps/${HOME_MAP}`)).data.map).toMatchObject({ passportColour: 'TAN', passportLettering: 'GOLD' });
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportLettering: null })).status).toBe(200);
    expect(await lettering()).toBeNull();
  });
});

// 24 Dec 2026, the user's wish: four scrapbook books; a map's scrapbook is one book, chosen on
// the first visit and seen by everyone who opens it
describe('the scrapbook’s book in the mock', () => {
  const homeMap = async () => (await get(`/api/maps/${HOME_MAP}/passport`)).data.passport.map;

  it('is the owner’s to choose, kept apart from the cover, and null goes back to not chosen', async () => {
    expect(await homeMap()).toMatchObject({ scrapbookDesign: null, canChooseScrapbook: true });
    for (const value of ['ATLAS', 'journal', '']) {
      const bad = await patch(`/api/maps/${HOME_MAP}`, { scrapbookDesign: value });
      expect(bad.status).toBe(400);
      expect(bad.body.message).toBe(EVENT_MESSAGES.invalidScrapbookDesign);
    }
    expect((await homeMap()).scrapbookDesign).toBeNull();
    for (const value of ['COLLAGE', 'JOURNAL', 'NIGHT', 'KEEPSAKE']) {
      expect((await patch(`/api/maps/${HOME_MAP}`, { scrapbookDesign: value })).status).toBe(200);
      expect((await homeMap()).scrapbookDesign).toBe(value);
    }
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportColour: 'TAN' })).status).toBe(200);
    expect(await homeMap()).toMatchObject({ passportColour: 'TAN', scrapbookDesign: 'KEEPSAKE' });
    expect((await get(`/api/users/export/maps/${HOME_MAP}`)).data.map.scrapbookDesign).toBe('KEEPSAKE');
    expect((await patch(`/api/maps/${HOME_MAP}`, { scrapbookDesign: null })).status).toBe(200);
    expect((await homeMap()).scrapbookDesign).toBeNull();
    expect((await get(`/api/users/export/maps/${HOME_MAP}`)).data.map.scrapbookDesign).toBeNull();
  });

  it('shows a viewer and the share link the book chosen, with no say over it', async () => {
    db().maps.find((m) => m.id === SAM_MAP).scrapbookDesign = 'NIGHT';
    expect((await get(`/api/maps/${SAM_MAP}/passport`)).data.passport.map).toMatchObject({ scrapbookDesign: 'NIGHT', canChooseScrapbook: false });
    expect((await patch(`/api/maps/${SAM_MAP}`, { scrapbookDesign: 'JOURNAL' })).status).toBe(403);
    expect((await get('/api/shared/SAMG4PYEAR22/passport')).data.passport.map).toMatchObject({ scrapbookDesign: 'NIGHT', canChooseScrapbook: false });
  });
});
