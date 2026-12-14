// The monthly photo themes switched off (14 Dec 2026, the user's wish; src/utils/constants/features.js):
// every theme route answers 404 (the admin's after its own 401 and 403, failureAnswers.test.js),
// a photo's reply has no themes, the badges list none, and a new challenge can't count theme
// photos. A theme and its entries already saved stay in the database. themes.test.js tests
// the themes switched on.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

// A month no other file uses, so this file's theme never clashes with theirs
const MONTH = new Date('1998-05-01T00:00:00Z');

afterAll(async () => {
  await prisma.photoTheme.deleteMany({ where: { month: MONTH } });
  await cleanUp();
});

describe('the monthly photo themes, switched off', () => {
  let owner;
  let map;
  let photo;
  let theme;
  beforeAll(async () => {
    owner = await signUp('Themes off owner');
    map = await defaultMapOf(owner.agent);
    photo = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'FR' })).photo;
    theme = await prisma.photoTheme.create({ data: { month: MONTH, title: 'Switched off doors' } });
    await prisma.photoThemeEntry.create({ data: { themeId: theme.id, photoId: photo.id, mapId: map.id, enteredById: owner.user.id } });
  });

  it('answers 404 for this month’s theme, a map’s albums and entering a photo', async () => {
    expect((await anon().get('/api/themes')).status).toBe(404);
    expect((await owner.agent.get('/api/themes')).status).toBe(404);
    expect((await owner.agent.get(`/api/maps/${map.id}/themes`)).status).toBe(404);
    expect((await owner.agent.get(`/api/maps/${map.id}/themes/${theme.id}/photos`)).status).toBe(404);
    expect((await owner.agent.put(`/api/photos/${photo.id}/themes/${theme.id}`)).status).toBe(404);
    expect((await owner.agent.delete(`/api/photos/${photo.id}/themes/${theme.id}`)).status).toBe(404);
    // The entry made before is kept
    expect(await prisma.photoThemeEntry.count({ where: { themeId: theme.id } })).toBe(1);
  });

  it('answers 404 through a share link', async () => {
    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const { shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`));
    expect((await anon().get(`/api/shared/${shareCode}/themes`)).status).toBe(404);
    expect((await anon().get(`/api/shared/${shareCode}/themes/${theme.id}/photos`)).status).toBe(404);
    // The link itself still opens
    expect((await anon().get(`/api/shared/${shareCode}`)).status).toBe(200);
  });

  it('answers an admin 404 on the theme pages’ routes', async () => {
    const admin = await signUp('Themes off admin');
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
    expect((await admin.agent.get('/api/users/admin/themes')).status).toBe(404);
    expect((await admin.agent.post('/api/users/admin/themes').send({ month: '2027-01', title: 'Nope' })).status).toBe(404);
    expect((await admin.agent.post('/api/users/admin/themes/suggested')).status).toBe(404);
    expect((await admin.agent.patch(`/api/users/admin/themes/${theme.id}`).send({ title: 'Nope' })).status).toBe(404);
    expect((await admin.agent.delete(`/api/users/admin/themes/${theme.id}`)).status).toBe(404);
    expect(await prisma.photoTheme.count({ where: { id: theme.id } })).toBe(1);
  });

  it('gives a photo no themes, and the badges none of theirs', async () => {
    const opened = data(await owner.agent.get(`/api/photos/${photo.id}`)).photo;
    expect(opened.themes).toEqual([]);
    const { badges } = data(await owner.agent.get(`/api/maps/${map.id}/badges`));
    expect(badges.length).toBeGreaterThan(0);
    expect(badges.filter((badge) => badge.group === 'themes' || badge.key.startsWith('themes-'))).toEqual([]);
    expect((await owner.agent.get(`/api/maps/${map.id}/badges/themes-3`)).status).toBe(404);
  });

  it('refuses a new challenge counting theme photos', async () => {
    const body = { title: 'Theme photos', measure: 'THEME_PHOTOS', startsOn: '2026-01-01', endsOn: '2026-12-31', mapId: map.id };
    expect((await owner.agent.post('/api/challenges').send(body)).status).toBe(400);
    const landmarks = await owner.agent.post('/api/challenges').send({ ...body, measure: 'LANDMARKS' });
    expect(landmarks.status).toBe(201);
    await owner.agent.delete(`/api/challenges/${data(landmarks).challenge.id}`);
  });
});
