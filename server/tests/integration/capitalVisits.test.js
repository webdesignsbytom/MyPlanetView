// The capital cities checklist (docs/API.md "Capital cities"; 10 Dec 2026, docs/history/HISTORY.md job 19):
// an editor ticks a capital "been here", which marks its place visited; everyone on the map, and
// a share link, sees the ticks; only editors get what the photos suggest.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';
import { CAPITALS } from '../../src/utils/capitals.js';

afterAll(cleanUp);

const keyOf = (name) => CAPITALS.find((capital) => capital.name === name).key;
const PARIS = 'Q90';

describe('capital cities ticked "been here"', () => {
  let owner;
  let viewer;
  let stranger;
  let unverified;
  let map;
  const been = (key, mapId = map.id) => `/api/maps/${mapId}/capitals/${key}/been`;
  const ticksOf = async (who) => data(await who.agent.get(`/api/maps/${map.id}`)).map.tickedCapitalKeys;
  const suggestionsOf = async (who) => {
    const res = await who.agent.get(`/api/maps/${map.id}/capitals/suggestions`);
    expect(res.status).toBe(200);
    return data(res).suggestions;
  };

  beforeAll(async () => {
    [owner, viewer, stranger] = await Promise.all([signUp('CapitalOwner'), signUp('CapitalViewer'), signUp('CapitalStranger')]);
    unverified = await signUp('CapitalUnverified', { verified: false });
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
  });

  // 26 Dec 2026, the user's choice: Israel's, Palestine's two and Western Sahara's on the list
  it('ticks Jerusalem, East Jerusalem, Ramallah and Laayoune in their own places', async () => {
    const placeOf = async (key) => data(await owner.agent.put(been(key))).countryCode;
    expect(await placeOf('Q1218')).toBe('IL');
    expect(await placeOf('Q212938')).toBe('PS');
    expect(await placeOf('Q158119')).toBe('PS');
    expect(await placeOf('Q47837')).toBe('EH');
    for (const key of ['Q1218', 'Q212938', 'Q158119', 'Q47837']) expect((await owner.agent.delete(been(key))).status).toBe(200);
  });

  it('ticks one, marking its place visited, and everyone on the map sees it', async () => {
    expect(await ticksOf(owner)).toEqual([]);
    const res = await owner.agent.put(been(PARIS));
    expect(res.status).toBe(200);
    expect(data(res)).toEqual({ capitalKey: PARIS, been: true, countryCode: 'FR' });
    // Again is fine
    expect((await owner.agent.put(been(PARIS))).status).toBe(200);
    expect(await ticksOf(owner)).toEqual([PARIS]);
    expect(await ticksOf(viewer)).toEqual([PARIS]);
    expect(await prisma.countryVisit.findFirst({ where: { mapId: map.id, countryCode: 'FR' } })).toMatchObject({ status: 'VISITED', source: 'MANUAL' });
  });

  it('puts a UK capital in its nation on a map that splits the UK, else in the UK', async () => {
    expect(map.splitUk ?? data(await owner.agent.get(`/api/maps/${map.id}`)).map.splitUk).toBe(true);
    const edinburgh = keyOf('Edinburgh');
    expect(data(await owner.agent.put(been(edinburgh)))).toEqual({ capitalKey: edinburgh, been: true, countryCode: 'XC' });
    expect(await prisma.countryVisit.count({ where: { mapId: map.id, countryCode: 'XC' } })).toBe(1);

    const other = data(await owner.agent.post('/api/maps').send({ name: 'Unsplit', groupType: 'SOLO', travellers: [{ name: 'Me' }] })).map;
    expect((await owner.agent.patch(`/api/maps/${other.id}`).send({ splitUk: false })).status).toBe(200);
    expect(data(await owner.agent.put(been(edinburgh, other.id))).countryCode).toBe('GB');
    expect(await prisma.countryVisit.count({ where: { mapId: other.id, countryCode: 'GB' } })).toBe(1);
  });

  it('unticks one; the place stays visited', async () => {
    expect(data(await owner.agent.delete(been(PARIS)))).toEqual({ capitalKey: PARIS, been: false });
    expect(await ticksOf(owner)).toEqual([keyOf('Edinburgh')]);
    expect(await prisma.countryVisit.count({ where: { mapId: map.id, countryCode: 'FR' } })).toBe(1);
  });

  it('is for editors with a verified email; an unknown capital is a 404, and so is no role', async () => {
    expect((await viewer.agent.put(been(PARIS))).status).toBe(403);
    expect((await viewer.agent.delete(been(PARIS))).status).toBe(403);
    expect((await stranger.agent.put(been(PARIS))).status).toBe(404);
    expect((await anon().put(been(PARIS))).status).toBe(401);
    const own = await defaultMapOf(unverified.agent);
    expect((await unverified.agent.put(been(PARIS, own.id))).status).toBe(403);
    for (const bad of ['Q1', 'q90', 'Paris']) expect((await owner.agent.put(been(bad))).status, bad).toBe(404);
    expect(await prisma.capitalVisit.count({ where: { mapId: map.id } })).toBe(1);
  });

  it('suggests the capitals the photos were taken near, to editors only', async () => {
    const rome = keyOf('Rome');
    expect(await suggestionsOf(owner)).toEqual([]);
    // Two photos by the Pantheon, one in Florence
    for (const [latitude, longitude] of [
      [41.8986, 12.4769],
      [41.9009, 12.4833],
      [43.7731, 11.256],
    ]) {
      expect((await uploadPhoto(owner.agent, map.id, { latitude, longitude, countryCode: 'IT' })).status).toBe(201);
    }
    expect(await suggestionsOf(owner)).toEqual([{ key: rome, photos: 2 }]);
    // Viewers and anyone else get none: the photos' positions are the editors' alone
    expect((await viewer.agent.get(`/api/maps/${map.id}/capitals/suggestions`)).status).toBe(403);
    expect((await stranger.agent.get(`/api/maps/${map.id}/capitals/suggestions`)).status).toBe(404);
    // Ticked, it's no longer suggested
    expect((await owner.agent.put(been(rome))).status).toBe(200);
    expect(await suggestionsOf(owner)).toEqual([]);
  });

  it('shows through a share link, which has no suggestions route', async () => {
    expect((await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(200);
    const code = data(await owner.agent.get(`/api/maps/${map.id}/sharing`)).shareCode;
    const shared = data(await anon().get(`/api/shared/${code}`)).map;
    expect(shared.tickedCapitalKeys).toEqual([keyOf('Edinburgh'), keyOf('Rome')]);
    expect((await anon().get(`/api/shared/${code}/capitals/suggestions`)).status).toBe(404);
  });

  it('earns the capitals badges, and tells their story in the order ticked', async () => {
    for (const name of ['Madrid', 'Berlin', 'Vienna']) expect((await owner.agent.put(been(keyOf(name)))).status).toBe(200);
    const { badges } = data(await owner.agent.get(`/api/maps/${map.id}/badges`));
    expect(badges.find((b) => b.key === 'capitals-5')).toMatchObject({ have: 5, need: 5, earnedAt: expect.any(String) });
    expect(badges.find((b) => b.key === 'capitals-25')).toMatchObject({ have: 5, need: 25, earnedAt: null });
    const res = await owner.agent.get(`/api/maps/${map.id}/badges/capitals-5`);
    expect(res.status).toBe(200);
    const { story } = data(res);
    expect(story).toMatchObject({ kind: 'capitals', need: 5, have: 5, earnedWith: 4 });
    expect(story.items.map((i) => i.key)).toEqual(['Edinburgh', 'Rome', 'Madrid', 'Berlin', 'Vienna'].map(keyOf));
    expect(story.items[0]).toMatchObject({ code: 'XC', on: expect.stringMatching(/^\d{4}-\d{2}-\d{2}$/) });
  });

  it('goes in "Your data"', async () => {
    const exported = data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map;
    expect(exported.capitalsBeenTo[0]).toEqual({ key: keyOf('Edinburgh'), name: 'Edinburgh', countryCode: 'GB', since: expect.any(String) });
    expect(exported.capitalsBeenTo.map((c) => c.name)).toEqual(['Edinburgh', 'Rome', 'Madrid', 'Berlin', 'Vienna']);
  });
});
