// Mux refusing a person's video (services/system/muxAlerts.js; 2 Jan 2027, the browser test run's
// finding 49: Mux's account was full, so it refused every upload, the server threw Mux's reason
// away, and nothing told an admin). Against the real app and Postgres: the admins are warned once
// for refusals in a row (the window's row in rate_limit), each refusal is in the audit log with
// Mux's reason, the person still gets the plain message, and a request Mux never saw warns no one.
import { afterAll, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanUp, data, defaultMapOf, givePlan, prisma, sentEmails, signUp } from './helpers.js';
import { MUX_ALERT_KEY, MUX_ALERT_WINDOW_MS, MUX_REFUSED_ACTION } from '../../src/utils/muxAlerts.js';

const REASON = 'invalid_parameters: Free plan limit reached.';
const PLAIN = 'That video couldn’t be uploaded. Please try again later.';
const VIDEO = { bytes: 1000, durationS: 20, contentType: 'video/mp4' };

const muxAlertsTo = (email) => sentEmails().filter((e) => e.kind === 'alert' && e.template === 'muxAlertEmail' && e.to === email);
// The refusals recorded in this test (each test starts with none)
const refusals = () => prisma.appEvent.findMany({ where: { action: MUX_REFUSED_ACTION }, orderBy: { createdAt: 'asc' } });
const waitForRefusals = (count) =>
  vi.waitFor(
    async () => {
      if ((await refusals()).length < count) throw new Error('not recorded yet');
    },
    { timeout: 10_000, interval: 50 }
  );
const refuse = (status, reason = null) => Object.assign(globalThis.__fakeMux, { refusing: status, refusingReason: reason });

describe('Mux refusing videos', () => {
  let owner;
  let admin;
  let map;

  beforeAll(async () => {
    owner = await signUp('MuxOwner');
    admin = await signUp('MuxAdmin');
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
    await givePlan(owner.user.id, { plan: 'PREMIUM' });
    map = await defaultMapOf(owner.agent);
  });
  beforeEach(async () => {
    refuse(null);
    // A fresh window for each test (another file's refusal may have opened one), and no refusals yet
    await prisma.rateLimit.deleteMany({ where: { key: MUX_ALERT_KEY } });
    await prisma.appEvent.deleteMany({ where: { action: MUX_REFUSED_ACTION } });
  });
  afterAll(async () => {
    refuse(null);
    await prisma.rateLimit.deleteMany({ where: { key: MUX_ALERT_KEY } });
    await prisma.appEvent.deleteMany({ where: { action: MUX_REFUSED_ACTION } });
    await cleanUp();
  });

  it('warn the admins once for refusals in a row, recording each with Mux’s reason', async () => {
    const emailsBefore = muxAlertsTo(admin.email).length;
    refuse(400, REASON);
    for (let attempt = 0; attempt < 2; attempt += 1) {
      const res = await owner.agent.post(`/api/maps/${map.id}/videos/upload`).send(VIDEO);
      expect(res.status).toBe(502);
      expect(res.body).toEqual({ status: 'error', message: PLAIN });
    }
    await waitForRefusals(2);

    // One email, with what failed and Mux's reason, and nothing about the person
    const emails = muxAlertsTo(admin.email).slice(emailsBefore);
    expect(emails).toHaveLength(1);
    expect(emails[0].subject).toBe('My Planet View: Mux is refusing videos');
    expect(emails[0].context.lines[0]).toBe(`Mux refused a new upload (400): ${REASON}`);
    expect(emails[0].context.lines.join(' ')).toMatch(/Mux account is full.*API key has stopped working.*No one can add videos/);
    const text = JSON.stringify(emails[0]);
    for (const personal of [owner.email, owner.name, owner.user.id, map.id, map.name].filter(Boolean)) expect(text).not.toContain(personal);

    // Each refusal in the audit log, about Mux rather than the person; only the first warned
    const recorded = await refusals();
    expect(recorded).toHaveLength(2);
    for (const event of recorded) {
      expect(event).toMatchObject({ level: 'ERROR', domain: 'system', statusCode: 502, actorId: null, message: `Mux refused a new upload (400): ${REASON}` });
      expect(event.metadata).toMatchObject({ step: 'upload', muxStatus: 400, reason: REASON });
    }
    expect(recorded.map((event) => event.metadata.adminsWarned).sort()).toEqual([false, true]);

    // The window is kept in the database, for every instance: about 6 hours from now
    const row = await prisma.rateLimit.findUnique({ where: { key: MUX_ALERT_KEY } });
    expect(row.resetAt.getTime() - Date.now()).toBeGreaterThan(MUX_ALERT_WINDOW_MS - 60_000);
    expect(row.resetAt.getTime() - Date.now()).toBeLessThanOrEqual(MUX_ALERT_WINDOW_MS);

    // The person's own entry keeps Mux's reason now too
    const personal = await prisma.appEvent.findFirst({ where: { actorId: owner.user.id, action: 'service-error' }, orderBy: { createdAt: 'desc' } });
    expect(personal.message).toBe(`Start video upload failed: Mux POST /video/v1/uploads failed (400): ${REASON}`);

    // Still in the window: a save Mux can't be asked about is recorded, with no second email
    refuse(null);
    const started = data(await owner.agent.post(`/api/maps/${map.id}/videos/upload`).send(VIDEO));
    refuse(503);
    expect((await owner.agent.post(`/api/maps/${map.id}/videos`).send({ ticket: started.ticket })).status).toBe(502);
    await waitForRefusals(3);
    const [, , save] = await refusals();
    expect(save).toMatchObject({ message: 'Mux refused to check an uploaded video before it was saved (503): Mux gave no reason.' });
    expect(save.metadata).toMatchObject({ step: 'save', muxStatus: 503, reason: null, adminsWarned: false });
    expect(muxAlertsTo(admin.email).slice(emailsBefore)).toHaveLength(1);
  });

  it('warn no one for a request Mux never saw: the wrong file, a video too long, or a plan without videos', async () => {
    const emailsBefore = muxAlertsTo(admin.email).length;
    const economy = await signUp('MuxEconomy');
    const economyMap = await defaultMapOf(economy.agent);
    // Mux would refuse anything that reached it
    refuse(400, REASON);
    expect((await owner.agent.post(`/api/maps/${map.id}/videos/upload`).send({ ...VIDEO, contentType: 'video/webm' })).status).toBe(400);
    expect((await owner.agent.post(`/api/maps/${map.id}/videos/upload`).send({ ...VIDEO, durationS: 181 })).status).toBe(400);
    expect((await economy.agent.post(`/api/maps/${economyMap.id}/videos/upload`).send(VIDEO)).status).toBe(403);
    expect((await owner.agent.post(`/api/maps/${map.id}/videos`).send({ ticket: 'not-a-ticket' })).status).toBe(400);

    // Then one that reached Mux: it is the only refusal recorded and the only warning
    expect((await owner.agent.post(`/api/maps/${map.id}/videos/upload`).send(VIDEO)).status).toBe(502);
    await waitForRefusals(1);
    expect(await refusals()).toHaveLength(1);
    expect(muxAlertsTo(admin.email).slice(emailsBefore)).toHaveLength(1);
  });
});
