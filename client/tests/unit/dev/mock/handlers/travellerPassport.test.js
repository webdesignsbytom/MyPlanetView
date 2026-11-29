// Mock mode's traveller passport page (dev/mock/passport.js passportTravellerView and the PATCH
// in handlers/passport.js; 25 Nov 2026): the server's rules over the store.
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { HOME_MAP, SAM_MAP, db, freshStore, get, patch, registerAllRoutes, setVerified } from '../mockApi';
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

// 26 Nov 2026, the user's wish: the passport's cover colour
describe('the passport’s cover colour in the mock', () => {
  it('is the owner’s to choose, for everyone who opens it, and null goes back to the plan’s', async () => {
    let passport = (await get(`/api/maps/${HOME_MAP}/passport`)).data.passport;
    expect(passport.map).toMatchObject({ passportColour: null, canChooseCover: true });
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportColour: 'PINK' })).status).toBe(400);
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportColour: 'GREEN' })).status).toBe(200);
    passport = (await get(`/api/maps/${HOME_MAP}/passport`)).data.passport;
    expect(passport.map.passportColour).toBe('GREEN');
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportColour: null })).status).toBe(200);
    expect((await get(`/api/maps/${HOME_MAP}/passport`)).data.passport.map.passportColour).toBeNull();
    // Sam's map, which the test user only views
    expect((await get(`/api/maps/${SAM_MAP}/passport`)).data.passport.map.canChooseCover).toBe(false);
  });

  // 27 Nov 2026, the user's wish: "we need an option for silver or gold lettering"
  it('takes gold or silver lettering apart from the colour, and null goes back to the plan’s', async () => {
    const lettering = async () => (await get(`/api/maps/${HOME_MAP}/passport`)).data.passport.map.passportLettering;
    expect(await lettering()).toBeNull();
    const bad = await patch(`/api/maps/${HOME_MAP}`, { passportLettering: 'BRONZE' });
    expect(bad.status).toBe(400);
    expect(bad.body.message).toBe(EVENT_MESSAGES.invalidPassportLettering);
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportLettering: 'GOLD' })).status).toBe(200);
    expect(await lettering()).toBe('GOLD');
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportColour: 'TAN' })).status).toBe(200);
    expect(await lettering()).toBe('GOLD');
    expect((await get(`/api/users/export/maps/${HOME_MAP}`)).data.map).toMatchObject({ passportColour: 'TAN', passportLettering: 'GOLD' });
    expect((await patch(`/api/maps/${HOME_MAP}`, { passportLettering: null })).status).toBe(200);
    expect(await lettering()).toBeNull();
  });
});
