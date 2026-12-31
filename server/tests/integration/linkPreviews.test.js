// Link previews (29 Nov 2026, the user's wish; docs/API.md "Link previews"): a share link sent
// in a chat shows its own title, words and picture. The site's host sends the chat apps' bots
// to GET /api/previews/page?path=…, which answers the app shell with the link's own tags, and
// the picture is GET /api/previews/image/… (signed). Only what the link's page shows someone
// signed out; nothing for a map or trip whose link is off, or a code that opens nothing.
import { afterAll, afterEach, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, signUp, uploadPhoto } from './helpers.js';
import { forgetAppShell } from '../../src/services/previews/linkPreviews.js';

afterAll(cleanUp);
// Nothing answers at localhost:5173 in CI, but a developer's machine may have the site running
// there, whose page isn't the app shell these tests expect: no app shell unless a test gives one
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

const DAY_MS = 24 * 60 * 60 * 1000;
const day = (offset) => new Date(Date.now() + offset * DAY_MS).toISOString().slice(0, 10);
const page = (path) => anon().get('/api/previews/page').query({ path });
const meta = (html, property) => {
  const match = new RegExp(`<meta (?:property|name)="${property}" content="([^"]*)"`).exec(html);
  return match ? match[1].replace(/&amp;/g, '&').replace(/&quot;/g, '"') : null;
};
// A picture's bytes, as they came
const binary = (res, done) => {
  const chunks = [];
  res.on('data', (chunk) => chunks.push(chunk));
  res.on('end', () => done(null, Buffer.concat(chunks)));
};
const imagePathOf = (html) => new URL(meta(html, 'og:image')).pathname + new URL(meta(html, 'og:image')).search;

describe('link previews', () => {
  let owner;
  let map;
  let shareCode;

  beforeAll(async () => {
    owner = await signUp('PreviewOwner');
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${map.id}/visits/quick-fill`).send({ countryCodes: ['FR', 'IT', 'JP'] })).status).toBe(200);
    ({ shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`)));
  });

  it('a map’s link has none while its link is off', async () => {
    expect((await page(`/shared/${shareCode}`)).status).toBe(404);
  });

  it('a map’s link: its name, its counts and its picture, as anyone with the link sees it', async () => {
    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const res = await page(`/shared/${shareCode}`);
    expect(res.status).toBe(200);
    expect(res.headers['content-type']).toMatch(/^text\/html/);
    expect(res.headers['cache-control']).toBe('public, max-age=300, s-maxage=300');
    expect(meta(res.text, 'og:title')).toBe(map.name);
    expect(meta(res.text, 'og:description')).toBe('3 countries · 2 continents. A travel map on My Planet View.');
    expect(meta(res.text, 'og:url')).toBe(`http://localhost:5173/shared/${shareCode}`);
    expect(meta(res.text, 'twitter:card')).toBe('summary_large_image');
    // No app shell to read here (nothing at localhost:5173): a page of its own, linking to the map
    expect(res.text).toContain(`<a href="http://localhost:5173/shared/${shareCode}">`);

    const picture = await anon().get(imagePathOf(res.text)).buffer(true).parse(binary);
    expect(picture.status).toBe(200);
    expect(picture.headers['content-type']).toBe('image/png');
    expect(picture.headers['cache-control']).toBe('public, max-age=3600, s-maxage=86400');
    expect(picture.body.readUInt32BE(16)).toBe(1200);
  });

  it('answers the app shell with the link’s own head, so a person sent there gets the page', async () => {
    const shell =
      '<!doctype html><html><head><title>My Planet View</title><meta data-rh="" property="og:title" content="The site" /><script type="module" src="/assets/index-x.js"></script></head><body><div id="root"></div></body></html>';
    vi.spyOn(globalThis, 'fetch').mockImplementation((url, options) =>
      String(url) === 'http://localhost:5173/app-shell.html' ? Promise.resolve(new Response(shell, { status: 200 })) : realFetch(url, options),
    );
    const res = await page(`/shared/${shareCode.toLowerCase()}`);
    expect(res.status).toBe(200);
    expect(res.text).toContain('<script type="module" src="/assets/index-x.js"></script>');
    expect(res.text).not.toContain('The site');
    expect(meta(res.text, 'og:title')).toBe(map.name);
    // The site's page, under the site's own policy: not the API's, which would stop its scripts
    // (31 Dec 2026, the audit's SEC-6)
    expect(res.headers['content-security-policy']).toBeUndefined();
  });

  it('the picture’s address is signed: a changed one, or a map whose link went off, has none', async () => {
    const path = imagePathOf((await page(`/shared/${shareCode}`)).text);
    expect((await anon().get(path.replace(/t=[^&]+/, 't=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'))).status).toBe(404);
    expect((await anon().get(path.replace('/map/', '/trip/'))).status).toBe(404);
    expect((await anon().get(path.replace(/\/map\/[^.]+/, '/map/not-an-id'))).status).toBe(404);
    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'RESTRICTED' });
    expect((await anon().get(path)).status).toBe(404);
    expect((await page(`/shared/${shareCode}`)).status).toBe(404);
    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
  });

  it('a trip’s link: its title, days and places', async () => {
    const trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Grand tour', startDate: '2026-04-01', endDate: '2026-04-14' })).trip;
    for (const countryCode of ['FR', 'IT']) expect((await owner.agent.post(`/api/trips/${trip.id}/stops`).send({ countryCode })).status).toBe(201);
    await owner.agent.patch(`/api/trips/${trip.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const code = data(await owner.agent.get(`/api/trips/${trip.id}/sharing`)).shareCode;
    const res = await page(`/shared/${code}`);
    expect(meta(res.text, 'og:title')).toBe('Grand tour');
    expect(meta(res.text, 'og:description')).toBe('1 Apr – 14 Apr 2026 · France and Italy. A trip on My Planet View.');
    expect((await anon().get(imagePathOf(res.text))).status).toBe(200);
  });

  it('a challenge and a comparison: who started it, by first name, and how many are in', async () => {
    const challenge = data(
      await owner.agent.post('/api/challenges').send({ title: 'Most countries', measure: 'COUNTRIES', startsOn: day(-5), endsOn: day(20), mapId: map.id }),
    ).challenge;
    const res = await page(`/challenges/join/${challenge.joinCode}`);
    expect(res.status).toBe(200);
    expect(meta(res.text, 'og:title')).toBe('PreviewOwner challenges you: Most countries');
    expect(meta(res.text, 'og:description')).toMatch(/^A friends challenge on My Planet View, .+\. 1 person in the race so far: join and try to win\.$/);

    const group = data(await owner.agent.post('/api/vs').send({ title: 'The Gang', mapId: map.id })).group;
    const vs = await page(`/travel-showdown/join/${group.joinCode}`);
    expect(meta(vs.text, 'og:title')).toBe('PreviewOwner wants to compare travels: The Gang');
    expect((await anon().get(imagePathOf(vs.text))).status).toBe(200);
  });

  it('a slideshow counts only the photos anyone with its link sees; a postcard says where it’s from', async () => {
    const shown = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'FR' })).photo;
    const hidden = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'IT' })).photo;
    const show = data(await owner.agent.post(`/api/maps/${map.id}/photo-shows`).send({ title: 'Paris and Rome', photoIds: [shown.id, hidden.id] })).show;
    // Hidden after it was made: the show's link no longer plays it
    expect((await owner.agent.patch(`/api/photos/${hidden.id}`).send({ hidden: true })).status).toBe(200);
    const res = await page(`/show/${show.code}`);
    expect(meta(res.text, 'og:title')).toBe('Paris and Rome');
    expect(meta(res.text, 'og:description')).toBe('A slideshow of 1 photo on My Planet View.');

    const card = data(await owner.agent.post('/api/postcards').send({ kind: 'COUNTRY', countryCode: 'FR', style: 'classic', message: 'Bonjour!', fromName: 'Sam' })).postcard;
    const postcard = await page(`/postcard/${card.code}`);
    expect(meta(postcard.text, 'og:title')).toBe('A postcard from France');
    expect(meta(postcard.text, 'og:description')).toBe('From Sam, sent with My Planet View. Open it to turn it over.');
  });

  it('nothing for a code that opens nothing, another page, or no address', async () => {
    expect((await page('/shared/ZZZZ-ZZZZ-ZZZZ')).status).toBe(404);
    expect((await page('/challenges/join/ZZZZ-ZZZZ-ZZZZ')).status).toBe(404);
    expect((await page('/map')).status).toBe(404);
    expect((await page(`/invite/${shareCode}`)).status).toBe(404);
    expect((await anon().get('/api/previews/page')).status).toBe(404);
    expect((await anon().get('/api/previews/image/nothing/x.png?v=a&t=b')).status).toBe(404);
  });
});
