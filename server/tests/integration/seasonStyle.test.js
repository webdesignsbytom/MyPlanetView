// A seasonal map style (docs/API.md "Seasonal map styles"; 3 Dec 2026, the user's wish): the
// owner or a co-owner puts the map in the Christmas style while the season runs, everyone who
// opens it sees it until 31 January, and the map is in its own style again after. Only the
// clock's date is faked (in the past, so the test sessions stay good).
import { afterAll, afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp } from './helpers.js';

afterAll(cleanUp);
afterEach(() => vi.useRealTimers());

const onDay = (iso) => {
  vi.useFakeTimers({ toFake: ['Date'], shouldAdvanceTime: true });
  vi.setSystemTime(new Date(iso));
};

describe('seasonal map styles', () => {
  let owner;
  let editor;
  let viewer;
  let map;
  const mapFor = async (who) => data(await who.agent.get(`/api/maps/${map.id}`)).map;

  beforeAll(async () => {
    [owner, editor, viewer] = await Promise.all([signUp('SeasonOwner'), signUp('SeasonEditor'), signUp('SeasonViewer')]);
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: editor.email, role: 'EDITOR' })).status).toBe(201);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
    expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ style: 'starry' })).status).toBe(200);
  });

  it('has none to start with, and the Christmas map the right way round', async () => {
    expect(await mapFor(viewer)).toMatchObject({ style: 'starry', seasonStyle: null, seasonStyleUntil: null, christmasSwapped: false });
  });

  it('is refused out of season, and to a viewer', async () => {
    onDay('2026-06-10T12:00:00Z');
    const refused = await owner.agent.patch(`/api/maps/${map.id}`).send({ seasonStyle: 'christmas' });
    expect(refused.status).toBe(400);
    expect(refused.body.message).toBe('The Christmas map is offered in December and January.');
    vi.useRealTimers();
    onDay('2025-12-10T12:00:00Z');
    expect((await viewer.agent.patch(`/api/maps/${map.id}`).send({ seasonStyle: 'christmas' })).status).toBe(403);
    expect((await viewer.agent.patch(`/api/maps/${map.id}`).send({ christmasSwapped: true })).status).toBe(403);
    expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ seasonStyle: 'halloween' })).status).toBe(400);
    expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ christmasSwapped: 'yes' })).status).toBe(400);
  });

  it('dresses the map for Christmas until 31 January, for everyone, keeping its own style', async () => {
    onDay('2025-12-10T12:00:00Z');
    const reply = data(await owner.agent.patch(`/api/maps/${map.id}`).send({ seasonStyle: 'christmas' })).map;
    expect(reply).toMatchObject({ style: 'starry', seasonStyle: 'christmas', seasonStyleUntil: '2026-01-31' });
    expect(await mapFor(viewer)).toMatchObject({ style: 'starry', seasonStyle: 'christmas', seasonStyleUntil: '2026-01-31' });
    const row = await prisma.travelMap.findUnique({ where: { id: map.id }, select: { style: true, seasonStyle: true, seasonStyleUntil: true } });
    expect(row).toEqual({ style: 'starry', seasonStyle: 'christmas', seasonStyleUntil: new Date('2026-01-31T00:00:00.000Z') });
  });

  it('switches round, and back', async () => {
    onDay('2025-12-11T12:00:00Z');
    expect(data(await owner.agent.patch(`/api/maps/${map.id}`).send({ christmasSwapped: true })).map.christmasSwapped).toBe(true);
    expect((await mapFor(editor)).christmasSwapped).toBe(true);
  });

  // Its editors dress it and switch it round too (2 Jan 2027, the user: "editors and owners should
  // have pretty much the same powers"); left as the owner had it for the tests after
  it('is put on and switched round by an editor too', async () => {
    onDay('2025-12-12T12:00:00Z');
    const dressed = await editor.agent.patch(`/api/maps/${map.id}`).send({ seasonStyle: 'christmas' });
    expect(dressed.status).toBe(200);
    expect(data(dressed).map).toMatchObject({ style: 'starry', seasonStyle: 'christmas' });
    expect(data(await editor.agent.patch(`/api/maps/${map.id}`).send({ christmasSwapped: false })).map.christmasSwapped).toBe(false);
    expect((await mapFor(viewer)).christmasSwapped).toBe(false);
    expect(data(await editor.agent.patch(`/api/maps/${map.id}`).send({ christmasSwapped: true })).map.christmasSwapped).toBe(true);
  });

  it('shows on a share link and in the owner’s data download', async () => {
    onDay('2026-01-20T12:00:00Z');
    expect((await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(200);
    const { shareCode } = await prisma.travelMap.findUnique({ where: { id: map.id }, select: { shareCode: true } });
    expect(data(await anon().get(`/api/shared/${shareCode}`)).map).toMatchObject({ seasonStyle: 'christmas', christmasSwapped: true });
    expect(data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map).toMatchObject({
      style: 'starry',
      seasonStyle: 'christmas',
      seasonStyleUntil: '2026-01-31',
      christmasSwapped: true,
    });
  });

  it('is over once the season ends, and the map is in its own style again', async () => {
    onDay('2026-02-03T12:00:00Z');
    expect(await mapFor(viewer)).toMatchObject({ style: 'starry', seasonStyle: null, seasonStyleUntil: null });
  });

  it('ends when the owner chooses a style, or none', async () => {
    onDay('2025-12-12T12:00:00Z');
    expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ seasonStyle: 'christmas' })).status).toBe(200);
    expect(data(await owner.agent.patch(`/api/maps/${map.id}`).send({ style: 'old-map' })).map).toMatchObject({ style: 'old-map', seasonStyle: null });
    expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ seasonStyle: 'christmas' })).status).toBe(200);
    expect(data(await owner.agent.patch(`/api/maps/${map.id}`).send({ seasonStyle: null })).map).toMatchObject({ style: 'old-map', seasonStyle: null });
  });

  it('keeps the pop-up’s year in the map settings', async () => {
    expect((await owner.agent.put('/api/users/map-settings').send({ mapSettings: { christmasAsked: 2026 } })).status).toBe(200);
    expect((await owner.agent.put('/api/users/map-settings').send({ mapSettings: { christmasAsked: 'this year' } })).status).toBe(400);
  });
});
