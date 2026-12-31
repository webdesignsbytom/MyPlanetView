// A deactivated account's links (the bug hunt, 1 Jan 2027, the user's choice): while an admin has
// the account deactivated, its maps' share links (and embeds, which open through them), its trips'
// links, slideshows, games and postcards open for no one, and their link previews show nothing.
// The people on its maps keep their own access. Reactivating opens them all again.
import { afterAll, afterEach, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';
import { forgetAppShell } from '../../src/services/previews/linkPreviews.js';

afterAll(cleanUp);
// No app shell for the previews (as linkPreviews.test.js: a developer's machine may have the
// site running at localhost:5173)
const realFetch = globalThis.fetch;
beforeEach(() => {
  vi.spyOn(globalThis, 'fetch').mockImplementation((url, options) =>
    String(url).endsWith('/app-shell.html') ? Promise.resolve(new Response('', { status: 404 })) : realFetch(url, options),
  );
});
afterEach(() => {
  vi.restoreAllMocks();
  forgetAppShell();
});

const page = (path) => anon().get('/api/previews/page').query({ path });
const imagePathOf = (html) => {
  const url = new URL(/<meta property="og:image" content="([^"]*)"/.exec(html)[1].replace(/&amp;/g, '&'));
  return url.pathname + url.search;
};

describe("a deactivated account's links", () => {
  let admin;
  let owner;
  let member;
  let stranger;
  let map;
  let mapCode;
  let tripCode;
  let showCode;
  let gameCode;
  let cardCode;
  let mapPicture;

  beforeAll(async () => {
    [admin, owner, member, stranger] = await Promise.all([signUp('LinksAdmin'), signUp('LinksOwner'), signUp('LinksMember'), signUp('LinksStranger')]);
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(200);
    mapCode = data(await owner.agent.get(`/api/maps/${map.id}/sharing`)).shareCode;
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: member.email, role: 'VIEWER' })).status).toBe(201);

    const trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Lisbon', startDate: '2025-03-01', endDate: '2025-03-08' })).trip;
    expect((await owner.agent.patch(`/api/trips/${trip.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(200);
    tripCode = data(await owner.agent.get(`/api/trips/${trip.id}/sharing`)).shareCode;

    const photos = [];
    for (const countryCode of ['FR', 'IT', 'JP']) photos.push(data(await uploadPhoto(owner.agent, map.id, { countryCode })).photo.id);
    showCode = data(await owner.agent.post(`/api/maps/${map.id}/photo-shows`).send({ title: 'Three places', photoIds: photos })).show.code;
    gameCode = data(await owner.agent.post(`/api/maps/${map.id}/guess-games`).send({ title: 'Where?', photoIds: photos })).game.code;
    cardCode = data(await owner.agent.post('/api/postcards').send({ kind: 'COUNTRY', countryCode: 'FR', style: 'classic', message: 'Bonjour!', fromName: 'Sam' })).postcard.code;
  });

  // What each link answers someone signed out (a stranger signed in, for the map's link too)
  const answers = async () => ({
    map: (await anon().get(`/api/shared/${mapCode}`)).status,
    mapSignedIn: (await stranger.agent.get(`/api/shared/${mapCode}`)).status,
    mapPassport: (await anon().get(`/api/shared/${mapCode}/passport`)).status,
    trip: (await anon().get(`/api/shared/${tripCode}`)).status,
    show: (await anon().get(`/api/show/${showCode}`)).status,
    game: (await anon().get(`/api/guess/${gameCode}`)).status,
    play: (await anon().post(`/api/guess/${gameCode}/plays`)).status,
    postcard: (await anon().get(`/api/postcard/${cardCode}`)).status,
    previews: await Promise.all([`/shared/${mapCode}`, `/shared/${tripCode}`, `/show/${showCode}`, `/guess/${gameCode}`, `/postcard/${cardCode}`].map(async (path) => (await page(path)).status)),
    mapPicture: (await anon().get(mapPicture)).status,
  });
  const OPEN = { map: 200, mapSignedIn: 200, mapPassport: 200, trip: 200, show: 200, game: 200, play: 201, postcard: 200, previews: [200, 200, 200, 200, 200], mapPicture: 200 };
  const CLOSED = { map: 404, mapSignedIn: 404, mapPassport: 404, trip: 404, show: 404, game: 404, play: 404, postcard: 404, previews: [404, 404, 404, 404, 404], mapPicture: 404 };

  it('open for anyone while the account is active', async () => {
    // The picture a chat app was given (its address signed), asked for again later
    mapPicture = imagePathOf((await page(`/shared/${mapCode}`)).text);
    expect(await answers()).toEqual(OPEN);
  });

  it('closed while it is deactivated, the people on its maps keeping their own access', async () => {
    expect((await admin.agent.patch(`/api/users/admin/deactivate-user/${owner.user.id}`)).status).toBe(200);
    expect(await answers()).toEqual(CLOSED);
    expect((await member.agent.get(`/api/maps/${map.id}`)).status).toBe(200);
    expect(data(await member.agent.get(`/api/shared/${mapCode}`)).role).toBe('VIEWER');
    expect((await member.agent.get(`/api/shared/${tripCode}`)).status).toBe(200);
  });

  it('open again once it is reactivated', async () => {
    expect((await admin.agent.patch(`/api/users/admin/reactivate-user/${owner.user.id}`)).status).toBe(200);
    expect(await answers()).toEqual(OPEN);
  });
});
