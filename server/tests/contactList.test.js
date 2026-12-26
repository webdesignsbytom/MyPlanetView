// The admins' list of contact forms (GET /api/contact/get-all-contact-forms) is a read: it
// answers with the forms and writes nothing to the event log, while a failure still goes in it
// (audit 4, 26 Dec 2026). contactAdmin.test.js checks the same on the real app.
import { beforeEach, describe, expect, it, vi } from 'vitest';

const db = vi.hoisted(() => ({ forms: [], error: null }));

vi.mock('../src/domain/contact.js', () => ({
  createContactFormInDB: vi.fn(),
  findAllContactForms: vi.fn(async () => {
    if (db.error) throw db.error;
    return db.forms;
  }),
  deleteContactFormById: vi.fn(),
  findContactFormImageKeys: vi.fn(),
  deleteAllContactFormsFromDB: vi.fn(),
}));
// No database: an event write fails, and the log swallows it like the real one
vi.mock('../src/prisma.js', () => ({
  prisma: { appEvent: { create: vi.fn(async () => { throw new Error('no database'); }) } },
}));
vi.mock('../src/utils/events/logEvent.js', () => ({
  logEvent: vi.fn((promise) => {
    Promise.resolve(promise).catch(() => {});
  }),
}));
vi.mock('../src/services/email/emailHandler.js', () => ({ sendContactEmail: vi.fn() }));
vi.mock('../src/services/s3/mediaService.js', () => ({ isUsableContactImage: vi.fn(), hardDeleteObject: vi.fn() }));

const { logEvent } = await import('../src/utils/events/logEvent.js');
const { getAllContactFormsHandler } = await import('../src/controllers/contact.js');

function fakeRes() {
  const res = { statusCode: 200, body: undefined };
  res.status = (code) => {
    res.statusCode = code;
    return res;
  };
  res.json = (body) => {
    res.body = body;
    return res;
  };
  return res;
}

const admin = { id: 'admin-1', role: 'ADMIN' };

beforeEach(() => {
  db.forms = [];
  db.error = null;
  vi.mocked(logEvent).mockClear();
});

describe('the contact forms list', () => {
  it('answers with every form and writes nothing to the event log', async () => {
    db.forms = [{ id: 'form-2' }, { id: 'form-1' }];
    const res = fakeRes();
    await getAllContactFormsHandler({ user: admin }, res);
    expect(res.statusCode).toBe(200);
    expect(res.body.data.contactForms).toEqual([{ id: 'form-2' }, { id: 'form-1' }]);
    expect(logEvent).not.toHaveBeenCalled();
  });

  it('an empty list is an answer too, with nothing logged', async () => {
    const res = fakeRes();
    await getAllContactFormsHandler({ user: admin }, res);
    expect(res.statusCode).toBe(200);
    expect(res.body.data.contactForms).toEqual([]);
    expect(logEvent).not.toHaveBeenCalled();
  });

  it('still logs a failure, once', async () => {
    db.error = new Error('database down');
    const res = fakeRes();
    await getAllContactFormsHandler({ user: admin }, res);
    expect(res.statusCode).toBe(500);
    expect(logEvent).toHaveBeenCalledTimes(1);
  });
});
