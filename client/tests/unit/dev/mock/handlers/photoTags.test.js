// Mock mode's photo tags and search (dev/mock/handlers/photoTags.js, the share link's in
// handlers/sharing.js, the list filters in views.js photoPage; docs/API.md "Photo tags and
// search"): the server's routes over the store.
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { HOME_MAP, SAM_MAP, TOM_MAP, db, del, freshStore, get, patch, post, registerAllRoutes, setVerified, signIn, signOut } from '../mockApi';
import { ONE_SHOTS } from '@/utils/oneShots/oneShotItems';

beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

const photo = (id) => db().photos.find((p) => p.id === id);
const setTags = (id, tags) => (photo(id).tags = tags);
const listIds = async (query, url = `/api/maps/${HOME_MAP}/photos`) => (await get(url, query)).data.photos.map((p) => p.id).sort();
const homeMap = () => db().maps.find((m) => m.id === HOME_MAP);
// The map's link, open to anyone
const shareLink = () => {
  homeMap().linkAccess = 'ANYONE_WITH_LINK';
  return homeMap().shareCode;
};

function tagSome() {
  setTags('photo-eiffel', ['Sunset', 'Paris']);
  setTags('photo-dam', ['sunset']);
  setTags('photo-hidden', ['sunset']);
}

describe('a map’s tags', () => {
  it('counts each tag whatever its capitals, hidden photos for editors only', async () => {
    tagSome();
    const { tags } = (await get(`/api/maps/${HOME_MAP}/tags`)).data;
    expect(tags.slice(0, 1)).toEqual([{ tag: 'sunset', count: 3 }]);
    expect(tags).toEqual(expect.arrayContaining([{ tag: 'Paris', count: 1 }, { tag: 'sunrise', count: 1 }]));
    // Through the link, signed out: no hidden photo
    const code = shareLink();
    signOut();
    const shared = (await get(`/api/shared/${code}/tags`)).data.tags;
    signIn();
    expect(shared.find((t) => t.tag.toLowerCase() === 'sunset').count).toBe(2);
  });

  it('is nobody’s business off the map', async () => {
    expect((await get(`/api/maps/${TOM_MAP}/tags`)).status).toBe(404);
    expect((await get('/api/shared/NOPE-NOPE-NOPE/tags')).status).toBe(404);
  });
});

describe('the photo list’s search filters', () => {
  it('lists a tag’s photos, whatever its capitals, with the other filters', async () => {
    tagSome();
    expect(await listIds({ tag: 'SUNSET' })).toEqual(['photo-dam', 'photo-eiffel', 'photo-hidden']);
    expect(await listIds({ tag: '#sunset', country: 'FR' })).toEqual(['photo-eiffel']);
    expect(await listIds({ tag: 'nobody' })).toEqual([]);
    // Through the link: not the hidden one
    const code = shareLink();
    signOut();
    expect(await listIds({ tag: 'sunset' }, `/api/shared/${code}/photos`)).toEqual(['photo-dam', 'photo-eiffel']);
    signIn();
  });

  it('lists the photos whose caption holds the words', async () => {
    photo('photo-dam').caption = 'Bikes by the Dam';
    expect(await listIds({ q: 'BIKES' })).toEqual(['photo-dam']);
  });

  it('lists a moment kind’s photos (a hidden moment’s for editors) and a One Shot’s', async () => {
    db().moments = db().moments.filter((m) => m.kind !== 'CELEBRATION');
    db().moments.push({ id: 'moment-party', mapId: HOME_MAP, kind: 'CELEBRATION', title: 'A party', hidden: true, photoIds: ['photo-dam'] });
    expect(await listIds({ momentKind: 'CELEBRATION' })).toEqual(['photo-dam']);
    const code = shareLink();
    signOut();
    expect(await listIds({ momentKind: 'CELEBRATION' }, `/api/shared/${code}/photos`)).toEqual([]);
    signIn();
    const key = ONE_SHOTS[0].key;
    db().oneShots = db().oneShots.filter((t) => t.itemKey !== key);
    db().oneShots.push({ id: 'tick-test', mapId: HOME_MAP, itemKey: key, photoIds: ['photo-eiffel'] });
    expect(await listIds({ oneShot: key })).toEqual(['photo-eiffel']);
  });

  it('refuses a filter that can’t be', async () => {
    for (const query of [{ tag: '   ' }, { q: '' }, { momentKind: 'SKYDIVE' }, { oneShot: 'unicorn' }]) {
      expect((await get(`/api/maps/${HOME_MAP}/photos`, query)).status).toBe(400);
    }
  });
});

describe('searching the photos', () => {
  it('finds tags, places, trips and captions, as the caller sees the map', async () => {
    tagSome();
    photo('photo-dam').caption = 'Sunny bikes';
    const { results } = (await get(`/api/maps/${HOME_MAP}/photo-search`, { q: 'sun' })).data;
    expect(results.filter((r) => r.kind === 'tag')).toEqual([
      { kind: 'tag', value: 'sunset', label: 'sunset', count: 3 },
      { kind: 'tag', value: 'sunrise', label: 'sunrise', count: 1 },
    ]);
    expect(results.at(-1)).toEqual({ kind: 'caption', value: 'sun', label: 'sun', count: 1 });
    expect((await get(`/api/maps/${HOME_MAP}/photo-search`, { q: 'franc' })).data.results).toEqual(
      expect.arrayContaining([expect.objectContaining({ kind: 'country', value: 'FR', label: 'France' })]),
    );
    // A year by its digits
    const year = String(new Date(photo('photo-eiffel').shotAt ?? photo('photo-eiffel').createdAt).getUTCFullYear());
    expect((await get(`/api/maps/${HOME_MAP}/photo-search`, { q: year })).data.results).toEqual(
      expect.arrayContaining([expect.objectContaining({ kind: 'year', value: year })]),
    );
    // Through the link: the hidden photo isn't counted
    const code = shareLink();
    signOut();
    const shared = (await get(`/api/shared/${code}/photo-search`, { q: 'sunset' })).data.results;
    signIn();
    expect(shared.find((r) => r.kind === 'tag').count).toBe(2);
  });

  it('needs words to search for', async () => {
    expect((await get(`/api/maps/${HOME_MAP}/photo-search`, { q: '  ' })).status).toBe(400);
    expect((await get(`/api/maps/${TOM_MAP}/photo-search`, { q: 'x' })).status).toBe(404);
  });
});

describe('tagging many photos, renaming and deleting a tag', () => {
  it('tags the photos that haven’t it, counting the rest', async () => {
    setTags('photo-dam', ['golden HOUR']);
    setTags('photo-colosseum', Array.from({ length: 20 }, (_, i) => `t${i}`));
    const { data } = await post(`/api/maps/${HOME_MAP}/tags`, { tag: '#Golden hour', photoIds: ['photo-eiffel', 'photo-dam', 'photo-colosseum', 'nope'] });
    expect(data).toMatchObject({ tag: 'Golden hour', tagged: 1, already: 1, full: 1, missing: 1 });
    expect(photo('photo-eiffel').tags).toContain('Golden hour');
    expect(data.tags[0]).toMatchObject({ count: 2 });
  });

  it('renames a tag on every photo, keeping one where a photo had both', async () => {
    setTags('photo-eiffel', ['golden hour', 'Paris', 'dusk']);
    setTags('photo-dam', ['Golden Hour']);
    const { data } = await patch(`/api/maps/${HOME_MAP}/tags`, { from: 'GOLDEN HOUR', to: 'Dusk' });
    expect(data).toMatchObject({ tag: 'Dusk', photos: 2 });
    expect(photo('photo-eiffel').tags).toEqual(['Dusk', 'Paris']);
    expect(photo('photo-dam').tags).toEqual(['Dusk']);
  });

  it('deletes a tag from every photo', async () => {
    tagSome();
    const { data } = await del(`/api/maps/${HOME_MAP}/tags?tag=SUNSET`);
    expect(data.photos).toBe(3);
    expect(photo('photo-eiffel').tags).toEqual(['Paris']);
    expect(data.tags.map((t) => t.tag)).not.toContain('sunset');
  });

  it('needs an editor, a verified email and a tag', async () => {
    expect((await post(`/api/maps/${SAM_MAP}/tags`, { tag: 'x', photoIds: ['photo-dam'] })).status).toBe(403);
    expect((await post(`/api/maps/${TOM_MAP}/tags`, { tag: 'x', photoIds: ['photo-dam'] })).status).toBe(404);
    expect((await post(`/api/maps/${HOME_MAP}/tags`, { tag: '', photoIds: ['photo-dam'] })).status).toBe(400);
    expect((await patch(`/api/maps/${HOME_MAP}/tags`, { from: 'x' })).status).toBe(400);
    expect((await del(`/api/maps/${HOME_MAP}/tags`)).status).toBe(400);
    setVerified(false);
    expect((await post(`/api/maps/${HOME_MAP}/tags`, { tag: 'x', photoIds: ['photo-dam'] })).status).toBe(403);
  });
});
