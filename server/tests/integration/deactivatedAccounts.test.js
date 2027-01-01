// Deactivated accounts (docs/API.md "Deactivated accounts"; 1 Jan 2027, the user's choice): an
// admin's deactivation records its day and emails the person how to bring the account back. Signing
// in within 30 days does (userAdmin.test.js; with the code when two-step sign-in is on,
// twoFactor.test.js); after that the daily clean-up deletes it as "Delete my account" does: a map
// shared with an editor passes to them, the rest go with their photos' files.
import { afterAll, describe, expect, it, vi } from 'vitest';
import request from 'supertest';
import { cleanUp, data, defaultMapOf, givePlan, inBucket, prisma, sentEmails, signUp, uploadPhoto } from './helpers.js';
import { formatDay } from '../../src/utils/dates.js';

const { default: app } = await import('../../src/server.js');

afterAll(cleanUp);

const DAY_MS = 24 * 60 * 60 * 1000;
const photoKeys = async (photoId) =>
  (await prisma.photoVariant.findMany({ where: { photoId }, include: { media: true } })).map((v) => v.media.key);
const deactivatedDaysAgo = (person, days) =>
  prisma.user.update({
    where: { id: person.user.id },
    data: { isActive: false, deactivatedAt: days === null ? null : new Date(Date.now() - days * DAY_MS) },
  });
const deactivationEmails = (person) => sentEmails().filter((e) => e.to === person.email && e.template === 'deactivatedEmail');

describe('deactivated accounts', () => {
  it('an admin’s deactivation records its day and emails the person the last day to sign in', async () => {
    const [admin, person] = await Promise.all([signUp('DeactivatingAdmin'), signUp('ToldPerson')]);
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
    const before = Date.now();
    const res = await admin.agent.patch(`/api/users/admin/deactivate-user/${person.user.id}`);
    expect(res.status).toBe(200);
    const at = new Date(data(res).user.deactivatedAt).getTime();
    expect(at).toBeGreaterThanOrEqual(before - 1000);

    await vi.waitFor(() => expect(deactivationEmails(person)).toHaveLength(1));
    const [email] = deactivationEmails(person);
    expect(email.subject).toBe('My Planet View: your account has been deactivated');
    // The day before it's due, so any hour of that day is in time
    expect(email.context).toMatchObject({ lastDay: formatDay(new Date(at + 29 * DAY_MS), { month: 'long' }), days: 30, actionUrl: expect.stringMatching(/\/login$/) });

    // Brought back by an admin, the day goes
    const back = await admin.agent.patch(`/api/users/admin/reactivate-user/${person.user.id}`);
    expect(data(back).user).toMatchObject({ isActive: true, deactivatedAt: null });
  });

  it('the daily clean-up deletes one deactivated over 30 days ago as Delete my account does, and keeps the rest', async () => {
    const [gone, editor, recent, undated] = await Promise.all([signUp('LapsedOwner'), signUp('LapsedEditor'), signUp('RecentlyDeactivated'), signUp('UndatedDeactivated')]);
    const shared = await defaultMapOf(gone.agent);
    expect((await gone.agent.post(`/api/maps/${shared.id}/members`).send({ email: editor.email, role: 'EDITOR' })).status).toBe(201);
    const onShared = data(await uploadPhoto(gone.agent, shared.id, { countryCode: 'FR' })).photo;
    await givePlan(gone.user.id, { extraMaps: 1 });
    const solo = data(await gone.agent.post('/api/maps').send({ name: 'Just me', groupType: 'SOLO', travellers: [{ name: 'Lapsed' }] })).map;
    const onSolo = data(await uploadPhoto(gone.agent, solo.id, { countryCode: 'ES' })).photo;
    const [goneKeys, keptKeys] = await Promise.all([photoKeys(onSolo.id), photoKeys(onShared.id)]);
    expect([...goneKeys, ...keptKeys].every(inBucket)).toBe(true);

    await deactivatedDaysAgo(gone, 31);
    await deactivatedDaysAgo(recent, 29);
    await deactivatedDaysAgo(undated, null);

    vi.stubEnv('CRON_SECRET', 'it-cron-secret');
    const res = await request(app).get('/api/media-services/cron/cleanup-orphans').set('Authorization', 'Bearer it-cron-secret');
    vi.unstubAllEnvs();
    expect(res.status).toBe(200);
    expect(data(res).deactivatedAccountsDeleted).toBeGreaterThanOrEqual(1);
    // Its renewals' pass runs too: with payments off here, nothing to settle (deactivatedRenewal.test.js)
    expect(data(res)).toHaveProperty('deactivatedRenewalsSettled', 0);
    expect(await prisma.user.findUnique({ where: { id: gone.user.id } })).toBeNull();

    // The shared map is the editor's now, with its photo; the other map is gone with its photo's files
    expect(await prisma.travelMap.findUnique({ where: { id: shared.id } })).toMatchObject({ ownerId: editor.user.id });
    expect(await prisma.photo.findUnique({ where: { id: onShared.id } })).toMatchObject({ uploaderId: editor.user.id });
    expect(keptKeys.every(inBucket)).toBe(true);
    expect(await prisma.travelMap.findUnique({ where: { id: solo.id } })).toBeNull();
    expect(await prisma.photo.findUnique({ where: { id: onSolo.id } })).toBeNull();
    expect(goneKeys.some(inBucket)).toBe(false);

    // Within its days, or deactivated before the days were kept: still there
    for (const kept of [recent, undated]) expect(await prisma.user.findUnique({ where: { id: kept.user.id } })).toMatchObject({ isActive: false });
  });
});
