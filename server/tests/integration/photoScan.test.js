// The photo scan from a folder (job 17; docs/API.md "The photo scan"): the browser reads a
// folder's photos and sends only the countries, each with its first visit (the quick fill),
// then the photos chosen, each with its scan key, so a second scan uploads nothing twice.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

const KEY_A = 'scan:photo:0123456789abcdef0123456789abcdef';
const KEY_B = 'scan:photo:fedcba9876543210fedcba9876543210';
const dayOf = (visit) => visit?.firstVisitedOn?.toISOString().slice(0, 10) ?? null;

describe('the scan’s countries, with their first visits', () => {
  let owner;
  let editor;
  let map;
  const fill = (who, body) => who.agent.post(`/api/maps/${map.id}/visits/quick-fill`).send(body);
  const visitOf = (code) => prisma.countryVisit.findUnique({ where: { mapId_countryCode: { mapId: map.id, countryCode: code } } });

  beforeAll(async () => {
    // Not verified yet: the scan's countries need no verified email, as the quick fill's
    owner = await signUp('ScanOwner', { verified: false });
    editor = await signUp('ScanEditor');
    map = await defaultMapOf(owner.agent);
    await prisma.travelMap.update({ where: { id: map.id }, data: { splitUk: false } });
    await prisma.countryVisit.createMany({
      data: [
        // Dated later than the photos: takes the earlier day
        { mapId: map.id, countryCode: 'IT', status: 'LIVED', source: 'MANUAL', firstVisitedOn: new Date('2019-05-01T00:00:00Z') },
        // Dated earlier than the photos: keeps its own
        { mapId: map.id, countryCode: 'ES', status: 'VISITED', source: 'MANUAL', firstVisitedOn: new Date('2001-07-20T00:00:00Z') },
      ],
    });
    await prisma.mapMember.create({ data: { mapId: map.id, userId: editor.user.id, role: 'EDITOR' } });
  });

  it('marks each visited with its first visit, only ever an earlier one', async () => {
    const res = await fill(owner, {
      countryCodes: ['FR', 'IT', 'ES', 'XE', 'XC'],
      // England and Scotland are the UK on this map: it takes the earlier of the two
      firstVisits: { FR: '2015-03-12', IT: '2016-08-02', ES: '2018-04-01', XE: '2012-06-30', XC: '2010-01-02' },
    });
    expect(res.status).toBe(200);
    // France and the UK new; Italy and the UK and France dated
    expect(data(res)).toEqual({ added: 2, dated: 3 });
    expect(dayOf(await visitOf('FR'))).toBe('2015-03-12');
    expect(dayOf(await visitOf('GB'))).toBe('2010-01-02');
    expect(dayOf(await visitOf('IT'))).toBe('2016-08-02');
    expect((await visitOf('IT')).status).toBe('LIVED');
    expect(dayOf(await visitOf('ES'))).toBe('2001-07-20');
  });

  it('never moves a first visit later on a second scan', async () => {
    const res = await fill(owner, { countryCodes: ['FR'], firstVisits: { FR: '2020-01-01' } });
    expect(data(res)).toEqual({ added: 0, dated: 0 });
    expect(dayOf(await visitOf('FR'))).toBe('2015-03-12');
  });

  it('refuses a first visit for a country not sent, a day that isn’t one, or out of range', async () => {
    expect((await fill(owner, { countryCodes: ['PT'], firstVisits: { DE: '2015-03-12' } })).status).toBe(400);
    expect((await fill(owner, { countryCodes: ['PT'], firstVisits: { PT: '2015-02-30' } })).status).toBe(400);
    expect((await fill(owner, { countryCodes: ['PT'], firstVisits: { PT: '1899-12-31' } })).status).toBe(400);
    expect((await fill(owner, { countryCodes: ['PT'], firstVisits: { PT: '2999-01-01' } })).status).toBe(400);
    expect((await fill(owner, { countryCodes: ['PT'], firstVisits: ['2015-03-12'] })).status).toBe(400);
    expect(await visitOf('PT')).toBeNull();
  });

  it('is the owner’s or a co-owner’s, as the quick fill', async () => {
    expect((await fill(editor, { countryCodes: ['DE'], firstVisits: { DE: '2015-03-12' } })).status).toBe(403);
  });
});

describe('the scan’s photos', () => {
  let owner;
  let viewer;
  let map;
  const scanned = (who) => who.agent.get(`/api/maps/${map.id}/imports/scan`);

  beforeAll(async () => {
    owner = await signUp('ScanPhotos');
    viewer = await signUp('ScanPhotosViewer');
    map = await defaultMapOf(owner.agent);
    await prisma.mapMember.create({ data: { mapId: map.id, userId: viewer.user.id, role: 'VIEWER' } });
  });

  it('takes a photo with its scan key once, and lists the scan’s keys only', async () => {
    const first = await uploadPhoto(owner.agent, map.id, { latitude: 48.8584, longitude: 2.2945, importedFrom: KEY_A });
    expect(first.status).toBe(201);
    expect((await uploadPhoto(owner.agent, map.id, { latitude: 41.89, longitude: 12.49, importedFrom: KEY_B })).status).toBe(201);
    // A Polarsteps photo isn't the scan's
    expect((await uploadPhoto(owner.agent, map.id, { latitude: 40.42, longitude: -3.7, importedFrom: 'polarsteps:photo:1/a.jpg' })).status).toBe(201);
    // The same photo again: refused
    expect((await uploadPhoto(owner.agent, map.id, { latitude: 48.8584, longitude: 2.2945, importedFrom: KEY_A })).status).toBe(409);

    const res = await scanned(owner);
    expect(res.status).toBe(200);
    expect(data(res).photos.sort()).toEqual([KEY_A, KEY_B]);
  });

  it('refuses a scan key that isn’t a photo’s', async () => {
    const story = { kind: 'SAW_OR_DID', title: 'Eiffel Tower at night', countryCode: 'FR', happenedOn: '2019-05-07' };
    expect((await owner.agent.post(`/api/maps/${map.id}/moments`).send({ ...story, importedFrom: 'scan:moment:1' })).status).toBe(400);
    // The same moment without it is fine, so the key was the refusal
    expect((await owner.agent.post(`/api/maps/${map.id}/moments`).send(story)).status).toBe(201);
  });

  it('is for the map’s editors: a viewer is refused, anyone else finds nothing', async () => {
    expect((await scanned(viewer)).status).toBe(403);
    const stranger = await signUp('ScanStranger');
    expect((await scanned(stranger)).status).toBe(404);
  });
});
