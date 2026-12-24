// A traveller's passport page (25 Nov 2026, the user's wish: "improve passport page for user
// avatars and info"; docs/API.md "Passport"): their photo (one of the map's, cropped, else
// their account's picture), their signature, the date of birth for editors only, when they
// were added and when they started travelling, as editors, viewers and share links see them.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

describe('a traveller’s passport page', () => {
  let owner;
  let editor;
  let viewer;
  let stranger;
  let map;
  let me;
  let photo;
  let other;
  let strangersPhoto;

  const passportOf = async (agent) => data(await agent.get(`/api/maps/${map.id}/passport`)).passport;
  const travellerIn = (passport) => passport.travellers.find((t) => t.id === me.id);
  const update = (body, agent = owner.agent, id = me.id) => agent.patch(`/api/maps/${map.id}/travellers/${id}/passport`).send(body);

  beforeAll(async () => {
    [owner, editor, viewer, stranger] = await Promise.all([
      signUp('PassportPageOwner'),
      signUp('PassportPageEditor'),
      signUp('PassportPageViewer'),
      signUp('PassportPageStranger'),
    ]);
    map = await defaultMapOf(owner.agent);
    await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: editor.email, role: 'EDITOR' });
    await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' });
    me = data(await owner.agent.get(`/api/maps/${map.id}`)).map.travellers[0];
    await owner.agent.patch(`/api/maps/${map.id}/travellers/${me.id}`).send({ birthCountryCode: 'GB', birthDate: '1990-01-14' });
    photo = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'FR', caption: 'Me in Paris' })).photo;
    other = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'IT' })).photo;
    strangersPhoto = data(await uploadPhoto(stranger.agent, (await defaultMapOf(stranger.agent)).id, { countryCode: 'DE' })).photo;
  });

  it('starts with the details the map has: born, home, the date of birth for editors, the day of issue', async () => {
    const passport = await passportOf(owner.agent);
    expect(passport.map).toMatchObject({ homeCountryCode: 'GB', canEdit: true });
    const traveller = travellerIn(passport);
    expect(traveller).toMatchObject({
      name: me.name,
      birthCountryCode: 'GB',
      birthDate: '1990-01-14',
      issuedOn: expect.stringMatching(/^\d{4}-\d{2}-\d{2}$/),
      travellingSince: null,
      photo: null,
      signature: null,
    });
    // Never the account it's linked to
    expect(traveller).not.toHaveProperty('userId');
    expect(traveller).not.toHaveProperty('user');
  });

  it('uses a linked traveller’s own account picture until a photo is chosen', async () => {
    await prisma.user.update({ where: { id: owner.user.id }, data: { image: 'https://media.example.test/avatars/me.webp' } });
    expect(travellerIn(await passportOf(owner.agent)).photo).toEqual({
      source: 'ACCOUNT',
      photoId: null,
      url: 'https://media.example.test/avatars/me.webp',
      width: null,
      height: null,
      focusX: 0.5,
      focusY: 0.5,
      zoom: 1,
    });
  });

  it('takes one of the map’s photos, cropped, from an editor', async () => {
    expect((await update({ photo: { photoId: photo.id, focusX: 0.25, focusY: 0.4, zoom: 2 } }, editor.agent)).status).toBe(200);
    const shown = travellerIn(await passportOf(owner.agent)).photo;
    expect(shown).toMatchObject({ source: 'MAP', photoId: photo.id, focusX: 0.25, focusY: 0.4, zoom: 2 });
    expect(shown.url).toContain('display-');
    // The reply is the traveller as their page shows them
    const res = await update({ photo: { photoId: photo.id, focusX: 0.3, focusY: 0.4, zoom: 2 } });
    expect(data(res).traveller.photo).toMatchObject({ source: 'MAP', focusX: 0.3 });
  });

  it('refuses another map’s photo, a hidden one, a crop outside the photo, and anyone but an editor', async () => {
    expect((await update({ photo: { photoId: strangersPhoto.id } })).status).toBe(400);
    expect((await update({ photo: { photoId: photo.id, zoom: 9 } })).status).toBe(400);
    expect((await update({ photo: 'me.jpg' })).status).toBe(400);
    expect((await owner.agent.patch(`/api/photos/${other.id}`).send({ hidden: true })).status).toBe(200);
    expect((await update({ photo: { photoId: other.id } })).status).toBe(400);
    expect((await update({})).status).toBe(400);
    expect((await update({ photo: null }, viewer.agent)).status).toBe(403);
    expect((await update({ photo: null }, stranger.agent)).status).toBe(404);
    expect((await update({ photo: null }, owner.agent, '00000000-0000-4000-8000-000000000000')).status).toBe(404);
    const unverified = await signUp('PassportPageUnverified', { verified: false });
    const ownMap = await defaultMapOf(unverified.agent);
    const ownTraveller = data(await unverified.agent.get(`/api/maps/${ownMap.id}`)).map.travellers[0];
    expect((await unverified.agent.patch(`/api/maps/${ownMap.id}/travellers/${ownTraveller.id}/passport`).send({ signature: null })).status).toBe(403);
  });

  it('takes a drawn signature, written the same way, and refuses anything else', async () => {
    const res = await update({ signature: 'M10 60 L40 30 L 70.25 65 M90 50L120 40' });
    expect(res.status).toBe(200);
    expect(data(res).traveller.signature).toBe('M10 60L40 30L70.3 65M90 50L120 40');
    expect((await update({ signature: 'M10 10' })).status).toBe(400);
    expect((await update({ signature: '<path d="M1 1L2 2"/>' })).status).toBe(400);
    expect((await update({ signature: 'M10 10L999 10' })).status).toBe(400);
  });

  it('says when they started travelling: their first trip that isn’t still planned', async () => {
    const trip = (title, startDate, endDate, status) =>
      owner.agent.post(`/api/maps/${map.id}/trips`).send({ title, startDate, endDate, status, travellerIds: [me.id] });
    expect((await trip('Lisbon', '2014-05-01', '2014-05-08', 'COMPLETED')).status).toBe(201);
    expect((await trip('Next year', '2027-03-01', '2027-03-08', 'PLANNED')).status).toBe(201);
    expect(travellerIn(await passportOf(owner.agent)).travellingSince).toBe('2014-05-01');
  });

  it('shows viewers and share links the photo and signature, never the date of birth', async () => {
    const forViewer = await passportOf(viewer.agent);
    expect(forViewer.map.canEdit).toBe(false);
    const traveller = travellerIn(forViewer);
    expect(traveller).not.toHaveProperty('birthDate');
    expect(traveller.photo).toMatchObject({ source: 'MAP', photoId: photo.id });
    expect(traveller.signature).toBe('M10 60L40 30L70.3 65M90 50L120 40');

    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const { shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`));
    const shared = data(await anon().get(`/api/shared/${shareCode}/passport`)).passport;
    expect(shared.map.canEdit).toBe(false);
    expect(travellerIn(shared)).toMatchObject({ photo: { source: 'MAP' }, signature: expect.any(String), travellingSince: '2014-05-01' });
    expect(travellerIn(shared)).not.toHaveProperty('birthDate');
  });

  it('keeps a photo hidden later for editors, the account picture for the rest', async () => {
    expect((await owner.agent.patch(`/api/photos/${photo.id}`).send({ hidden: true })).status).toBe(200);
    expect(travellerIn(await passportOf(owner.agent)).photo.source).toBe('MAP');
    expect(travellerIn(await passportOf(viewer.agent)).photo.source).toBe('ACCOUNT');
    expect((await owner.agent.patch(`/api/photos/${photo.id}`).send({ hidden: false })).status).toBe(200);
  });

  // 27 Nov 2026, the user's wish: "Passport needs first name last name"
  it('takes a last name, the passport’s surname, shown to everyone the first name is, and clears it', async () => {
    const setLast = (lastName, agent = owner.agent) => agent.patch(`/api/maps/${map.id}/travellers/${me.id}`).send({ lastName });
    expect((await setLast(42)).status).toBe(400);
    expect((await setLast('Brock', viewer.agent)).status).toBe(403);
    const saved = await setLast('  Brock <b>Smith</b> ');
    expect(saved.status).toBe(200);
    expect(data(saved).traveller).toMatchObject({ name: me.name, lastName: 'Brock Smith' });
    expect(data(await owner.agent.get(`/api/maps/${map.id}`)).map.travellers.find((t) => t.id === me.id)).toMatchObject({ lastName: 'Brock Smith' });
    expect(travellerIn(await passportOf(owner.agent)).lastName).toBe('Brock Smith');
    expect(travellerIn(await passportOf(viewer.agent)).lastName).toBe('Brock Smith');
    expect(data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map.travellers.find((t) => t.id === me.id).lastName).toBe('Brock Smith');
    // Changing anything else keeps it; "" or null clears it
    await owner.agent.patch(`/api/maps/${map.id}/travellers/${me.id}`).send({ favouriteCountryCode: 'IT' });
    expect(travellerIn(await passportOf(owner.agent)).lastName).toBe('Brock Smith');
    expect(data(await setLast('')).traveller.lastName).toBeNull();
    expect(data(await setLast('Brock')).traveller.lastName).toBe('Brock');
    expect(data(await setLast(null)).traveller.lastName).toBeNull();
    // A new map's travellers come with theirs, or none
    const made = await owner.agent.post('/api/maps').send({
      name: 'Our travels',
      groupType: 'COUPLE',
      travellers: [{ name: 'Tom', lastName: 'Brock' }, { name: 'Gigie' }],
    });
    expect(made.status).toBe(201);
    const travellers = data(await owner.agent.get(`/api/maps/${data(made).map.id}`)).map.travellers;
    expect(travellers.map((t) => [t.name, t.lastName])).toEqual([
      ['Tom', 'Brock'],
      ['Gigie', null],
    ]);
    expect((await owner.agent.delete(`/api/maps/${data(made).map.id}`)).status).toBe(200);
  });

  // 27 Nov 2026, the user's wish: "Passport also needs nationality"
  it('takes a nationality, a country, shown to everyone, marking no visit, and clears it', async () => {
    const setNationality = (nationalityCode, agent = owner.agent) =>
      agent.patch(`/api/maps/${map.id}/travellers/${me.id}`).send({ nationalityCode });
    expect((await setNationality('ZZ')).status).toBe(400);
    for (const special of ['AQ', 'XN', 'XS']) {
      const refused = await setNationality(special);
      expect(refused.status).toBe(400);
      expect(refused.body.message).toBe('Choose a country for a nationality.');
    }
    expect((await setNationality('IE', viewer.agent)).status).toBe(403);
    const visitsBefore = data(await owner.agent.get(`/api/maps/${map.id}`)).map.visits.map((v) => v.countryCode);
    expect(visitsBefore).not.toContain('PH');
    expect(data(await setNationality('PH')).traveller.nationalityCode).toBe('PH');
    const mapNow = data(await owner.agent.get(`/api/maps/${map.id}`)).map;
    expect(mapNow.travellers.find((t) => t.id === me.id).nationalityCode).toBe('PH');
    // Never a visit: a nationality isn't somewhere they've been
    expect(mapNow.visits.map((v) => v.countryCode)).not.toContain('PH');
    expect(travellerIn(await passportOf(viewer.agent)).nationalityCode).toBe('PH');
    expect(data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map.travellers.find((t) => t.id === me.id).nationalityCode).toBe('PH');
    // A UK nation is the UK's, as a traveller's other places
    expect(data(await setNationality('XC')).traveller.nationalityCode).toBe('GB');
    expect(data(await setNationality('')).traveller.nationalityCode).toBeNull();
    expect(data(await setNationality('PH')).traveller.nationalityCode).toBe('PH');
    expect(data(await setNationality(null)).traveller.nationalityCode).toBeNull();
  });

  it('comes with the owner’s data', async () => {
    const exported = data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map;
    expect(exported.travellers.find((t) => t.id === me.id)).toMatchObject({
      passportPhoto: { photoId: photo.id, focusX: 0.3, focusY: 0.4, zoom: 2 },
      signature: 'M10 60L40 30L70.3 65M90 50L120 40',
    });
  });

  it('lets go of a photo deleted, and takes both off with null', async () => {
    expect((await owner.agent.delete(`/api/photos/${photo.id}`)).status).toBe(200);
    expect(await prisma.traveller.findUnique({ where: { id: me.id }, select: { portraitPhotoId: true } })).toEqual({ portraitPhotoId: null });
    expect(travellerIn(await passportOf(owner.agent)).photo.source).toBe('ACCOUNT');
    expect((await update({ photo: null, signature: null })).status).toBe(200);
    expect(await prisma.traveller.findUnique({ where: { id: me.id }, select: { portraitFocusX: true, signature: true } })).toEqual({
      portraitFocusX: null,
      signature: null,
    });
  });

  // 26 Nov 2026, the user's wish: "add choosing passport colour, just the cover colour"
  it('lets the owner choose the cover’s colour, for everyone who opens it', async () => {
    expect((await passportOf(owner.agent)).map).toMatchObject({ passportColour: null, canChooseCover: true });
    expect((await passportOf(editor.agent)).map.canChooseCover).toBe(false);
    const choose = (passportColour, agent = owner.agent) => agent.patch(`/api/maps/${map.id}`).send({ passportColour });
    expect((await choose('ORANGE')).status).toBe(400);
    expect((await choose('green')).status).toBe(400);
    expect((await choose('GREEN', editor.agent)).status).toBe(403);
    expect((await choose('GREEN')).status).toBe(200);
    expect((await passportOf(viewer.agent)).map.passportColour).toBe('GREEN');
    const { shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`));
    expect(data(await anon().get(`/api/shared/${shareCode}/passport`)).passport.map).toMatchObject({ passportColour: 'GREEN', canChooseCover: false });
    expect(data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map.passportColour).toBe('GREEN');
    // Back to the plan's own
    expect((await choose(null)).status).toBe(200);
    expect((await passportOf(owner.agent)).map.passportColour).toBeNull();
  });

  // 27 Nov 2026, the user's wish: "we need an option for silver or gold lettering"
  it('lets the owner choose gold, silver or bronze lettering, for everyone who opens it', async () => {
    expect((await passportOf(owner.agent)).map.passportLettering).toBeNull();
    const choose = (passportLettering, agent = owner.agent) => agent.patch(`/api/maps/${map.id}`).send({ passportLettering });
    for (const bad of ['COPPER', 'silver', '']) {
      const res = await choose(bad);
      expect(res.status).toBe(400);
      expect(res.body.message).toBe('Choose gold, silver or bronze lettering for the passport.');
    }
    expect((await choose('SILVER', editor.agent)).status).toBe(403);
    expect((await choose('SILVER')).status).toBe(200);
    expect((await passportOf(viewer.agent)).map.passportLettering).toBe('SILVER');
    const { shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`));
    expect(data(await anon().get(`/api/shared/${shareCode}/passport`)).passport.map.passportLettering).toBe('SILVER');
    expect(data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map.passportLettering).toBe('SILVER');
    // The colour and the lettering are chosen apart: one leaves the other as it was
    expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ passportColour: 'TAN' })).status).toBe(200);
    expect((await passportOf(owner.agent)).map).toMatchObject({ passportColour: 'TAN', passportLettering: 'SILVER' });
    expect((await choose('GOLD')).status).toBe(200);
    expect((await choose(null)).status).toBe(200);
    expect((await passportOf(owner.agent)).map).toMatchObject({ passportColour: 'TAN', passportLettering: null });
    // Pink (19 Dec 2026, the user's wish: "add a pink passport option"), seen through the link too
    expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ passportColour: 'PINK' })).status).toBe(200);
    expect((await passportOf(viewer.agent)).map.passportColour).toBe('PINK');
    expect(data(await anon().get(`/api/shared/${shareCode}/passport`)).passport.map.passportColour).toBe('PINK');
    // Purple with bronze lettering (21 Dec 2026, the user's wishes: "need 1 more colour for
    // passports", "i need bronze lettering option"), seen through the link and kept in "Your data"
    expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ passportColour: 'PURPLE', passportLettering: 'BRONZE' })).status).toBe(200);
    expect((await passportOf(viewer.agent)).map).toMatchObject({ passportColour: 'PURPLE', passportLettering: 'BRONZE' });
    expect(data(await anon().get(`/api/shared/${shareCode}/passport`)).passport.map).toMatchObject({ passportColour: 'PURPLE', passportLettering: 'BRONZE' });
    expect(data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map).toMatchObject({ passportColour: 'PURPLE', passportLettering: 'BRONZE' });
  });

  // 24 Dec 2026, the user's wish: four scrapbook books, each a cover and a page design; a map's
  // scrapbook is one book, chosen on the first visit and seen by everyone who opens it
  it('lets the owner choose the scrapbook’s book, for everyone who opens it', async () => {
    expect((await passportOf(owner.agent)).map).toMatchObject({ scrapbookDesign: null, canChooseScrapbook: true });
    expect((await passportOf(editor.agent)).map.canChooseScrapbook).toBe(false);
    expect((await passportOf(viewer.agent)).map).toMatchObject({ scrapbookDesign: null, canChooseScrapbook: false });
    const choose = (scrapbookDesign, agent = owner.agent) => agent.patch(`/api/maps/${map.id}`).send({ scrapbookDesign });
    for (const bad of ['ATLAS', 'journal', '', 3]) {
      const res = await choose(bad);
      expect(res.status).toBe(400);
      expect(res.body.message).toBe("Choose one of the scrapbook's designs.");
    }
    expect((await choose('JOURNAL', editor.agent)).status).toBe(403);
    expect((await choose('JOURNAL', viewer.agent)).status).toBe(403);
    expect((await passportOf(owner.agent)).map.scrapbookDesign).toBeNull();
    expect((await choose('JOURNAL')).status).toBe(200);
    expect((await passportOf(viewer.agent)).map.scrapbookDesign).toBe('JOURNAL');
    expect((await passportOf(editor.agent)).map.scrapbookDesign).toBe('JOURNAL');
    const { shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`));
    expect(data(await anon().get(`/api/shared/${shareCode}/passport`)).passport.map).toMatchObject({ scrapbookDesign: 'JOURNAL', canChooseScrapbook: false });
    expect(data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map.scrapbookDesign).toBe('JOURNAL');
    // The book is chosen apart from the passport's cover: one leaves the other as it was
    expect((await choose('NIGHT')).status).toBe(200);
    expect((await passportOf(owner.agent)).map).toMatchObject({ scrapbookDesign: 'NIGHT', passportColour: 'PURPLE', passportLettering: 'BRONZE' });
    // Back to not chosen
    expect((await choose(null)).status).toBe(200);
    expect((await passportOf(owner.agent)).map.scrapbookDesign).toBeNull();
    expect(data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map.scrapbookDesign).toBeNull();
  });

  it('keeps a crop and a signature in shape, by the database’s own checks too', async () => {
    await expect(prisma.traveller.update({ where: { id: me.id }, data: { portraitZoom: 5 } })).rejects.toThrow();
    await expect(prisma.traveller.update({ where: { id: me.id }, data: { portraitPhotoId: other.id, portraitFocusX: null } })).rejects.toThrow();
    await expect(prisma.traveller.update({ where: { id: me.id }, data: { signature: '' } })).rejects.toThrow();
  });
});
