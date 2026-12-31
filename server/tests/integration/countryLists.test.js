// Every country ticket's first pages in one reply (controllers/countryLists.js; docs/API.md
// "Country lists"): the same pages, and the same rules, as the photo and moment lists
import { afterAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

describe('country lists', () => {
  it('answers each country’s first page as its own list would, hidden ones for editors only', async () => {
    const owner = await signUp('ListsOwner');
    const map = await defaultMapOf(owner.agent);
    const france = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'FR', caption: 'Paris' })).photo;
    const hidden = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'FR', caption: 'Hidden' })).photo;
    expect((await owner.agent.patch(`/api/photos/${hidden.id}`).send({ hidden: true })).status).toBe(200);
    await uploadPhoto(owner.agent, map.id, { countryCode: 'IT', caption: 'Rome' });
    const moment = await owner.agent
      .post(`/api/maps/${map.id}/moments`)
      .send({ kind: 'SAW_OR_DID', title: 'Up the Eiffel Tower', countryCode: 'FR' });
    expect(moment.status).toBe(201);

    const lists = (agent, base, query = '?photos=FR,IT,ES&moments=FR&limit=12&display=1') => agent.get(`${base}/country-lists${query}`);
    const mine = data(await lists(owner.agent, `/api/maps/${map.id}`));
    expect(Object.keys(mine.photos).sort()).toEqual(['ES', 'FR', 'IT']);
    expect(mine.photos.FR.photos.map((p) => p.id).sort()).toEqual([france.id, hidden.id].sort());
    // An empty first page says so (its total; 17 Dec 2026)
    expect(mine.photos.ES).toEqual({ photos: [], nextCursor: null, total: 0 });
    expect(mine.moments.FR.moments.map((m) => m.title)).toEqual(['Up the Eiffel Tower']);
    // The same as the photo list's own first page
    const single = data(await owner.agent.get(`/api/maps/${map.id}/photos?country=FR&limit=12&display=1`));
    expect(mine.photos.FR.photos.map((p) => p.id)).toEqual(single.photos.map((p) => p.id));

    // A share link: map links only, never a hidden photo
    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const code = data(await owner.agent.get(`/api/maps/${map.id}/sharing`)).shareCode;
    const linked = data(await lists(anon(), `/api/shared/${code}`));
    expect(linked.photos.FR.photos.map((p) => p.id)).toEqual([france.id]);
    expect(linked.photos.FR.photos[0]).not.toHaveProperty('latitude');

    // No role: 404; a bad list: 400
    const stranger = await signUp('ListsStranger');
    expect((await lists(stranger.agent, `/api/maps/${map.id}`)).status).toBe(404);
    expect((await lists(owner.agent, `/api/maps/${map.id}`, '?photos=FR,xx')).status).toBe(400);
    expect((await lists(owner.agent, `/api/maps/${map.id}`, '?photos=ZZ')).status).toBe(400);
  });

  // 31 Dec 2026 (the audit's SPD-1): every country's page from one numbered query per kind
  it('pages, counts and orders each country as its own list does, for many countries at once', async () => {
    const owner = await signUp('ListsPager');
    const map = await defaultMapOf(owner.agent);
    for (const caption of ['One', 'Two', 'Three']) await uploadPhoto(owner.agent, map.id, { countryCode: 'PT', caption });
    await uploadPhoto(owner.agent, map.id, { countryCode: 'GR', caption: 'Athens' });
    const moment = async (body) => {
      const res = await owner.agent.post(`/api/maps/${map.id}/moments`).send({ kind: 'SAW_OR_DID', countryCode: 'PT', ...body });
      expect(res.status).toBe(201);
      return data(res).moment;
    };
    // Oldest first, the undated one last, and a hidden one for editors only
    await moment({ title: 'Undated' });
    await moment({ title: 'Later', happenedOn: '2021-05-02' });
    await moment({ title: 'Earlier', happenedOn: '2019-03-01' });
    const hidden = await moment({ title: 'Hidden', happenedOn: '2020-01-01' });
    expect((await owner.agent.patch(`/api/moments/${hidden.id}`).send({ hidden: true })).status).toBe(200);

    // 60 codes, most of them with nothing on the map
    const many = ['PT', 'GR', 'ES', 'DE', 'NL', 'BE', 'AT', 'CH', 'PL', 'CZ', 'HU', 'SE', 'NO', 'DK', 'FI', 'IE', 'IS', 'HR', 'SI', 'SK',
      'RO', 'BG', 'RS', 'BA', 'ME', 'AL', 'MK', 'TR', 'CY', 'MT', 'EE', 'LV', 'LT', 'UA', 'MD', 'GE', 'AM', 'MA', 'TN', 'EG',
      'JP', 'KR', 'CN', 'TH', 'VN', 'IN', 'NP', 'LK', 'ID', 'MY', 'SG', 'PH', 'AU', 'NZ', 'CA', 'US', 'MX', 'BR', 'AR', 'CL'];
    const query = `?photos=${many.join(',')}&moments=${many.join(',')}&limit=2&display=1&momentLimit=2`;
    const lists = data(await owner.agent.get(`/api/maps/${map.id}/country-lists${query}`));
    expect(Object.keys(lists.photos)).toEqual(many);
    expect(Object.keys(lists.moments)).toEqual(many);

    // Each page is the one its own list gives: the same photos, the same next page, the same total
    for (const code of ['PT', 'GR']) {
      const own = data(await owner.agent.get(`/api/maps/${map.id}/photos?country=${code}&limit=2&display=1`));
      expect(lists.photos[code].photos.map((p) => p.id)).toEqual(own.photos.map((p) => p.id));
      expect(lists.photos[code].nextCursor).toBe(own.nextCursor);
      expect(lists.photos[code].total).toBe(own.total);
    }
    expect(lists.photos.PT).toMatchObject({ total: 3 });
    expect(lists.photos.PT.nextCursor).not.toBeNull();
    expect(lists.photos.GR).toMatchObject({ nextCursor: null, total: 1 });
    expect(lists.photos.JP).toEqual({ photos: [], nextCursor: null, total: 0 });

    // The editor's moments: the hidden one too, two to a page, oldest first
    const ownMoments = data(await owner.agent.get(`/api/maps/${map.id}/moments?country=PT&limit=2`));
    expect(lists.moments.PT.moments.map((m) => m.title)).toEqual(['Earlier', 'Hidden']);
    expect(lists.moments.PT.moments.map((m) => m.id)).toEqual(ownMoments.moments.map((m) => m.id));
    expect(lists.moments.PT.nextCursor).toBe(ownMoments.nextCursor);
    expect(lists.moments.GR).toEqual({ moments: [], nextCursor: null });

    // A share link's viewer: no hidden moment, and the undated one last
    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const code = data(await owner.agent.get(`/api/maps/${map.id}/sharing`)).shareCode;
    const linked = data(await anon().get(`/api/shared/${code}/country-lists?moments=PT&momentLimit=10`));
    expect(linked.moments.PT.moments.map((m) => m.title)).toEqual(['Earlier', 'Later', 'Undated']);
    expect(linked.moments.PT.nextCursor).toBeNull();
  });
});
