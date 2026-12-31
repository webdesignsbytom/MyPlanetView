// Mock mode only: the contact form, and the admin pages (users, contact forms, and the
// developer audit log) with a few fake rows. Switch roles from the mock badge.
import { fail, ok, route } from '../mockAdapter';
import { getDb, me, newId, normaliseShareCode, session } from '../store';
import { CONTACT_IMAGE_MAX_AGE_MS, UPLOAD_IMAGE_EXTENSIONS, mockUpload } from '../uploads';
import { mockGiftView, mockOverview, mockReferralView } from '../adminOverview';
import { signupFunnelRows, signupSourcesView } from '../signupSources';
import { mockPriceNumbers } from '../priceNumbers';
import { clearTwoStep, twoStepOf, TWO_STEP_MESSAGES } from '../twoStep';
import { STAFF_MESSAGES, adminRefusalMessage, isAdminSession, isDeveloperSession, staffRefusal } from '../staffAccounts';
import { clamp } from '../../../utils/functions/numbers.js';
import { tidyEmail } from '../../../utils/functions/email.js';

// As the server's normalizeEmail (utils/sanitize.js): one plain address, at most 254
const EMAIL_ADDRESS = /^[^\s@<>()[\]\\,;:"]+@[^\s@<>()[\]\\,;:"]+\.[^\s@<>()[\]\\,;:".]+$/;
const cleanEmail = (value) => {
  const email = typeof value === 'string' ? tidyEmail(value) : '';
  return email.length <= 254 && EMAIL_ADDRESS.test(email) ? email : null;
};

// As the server: a confirmed contact image, uploaded within the hour, on no other form
function usableContactImage(key) {
  const upload = typeof key === 'string' ? mockUpload(key) : null;
  if (!upload?.confirmed || upload.resource !== 'contact' || !UPLOAD_IMAGE_EXTENSIONS[upload.contentType]) return false;
  if (Date.now() - upload.createdAt > CONTACT_IMAGE_MAX_AGE_MS) return false;
  return !getDb().contactForms.some((c) => c.imageKey === key);
}

const isAdmin = isAdminSession;
const isDeveloper = isDeveloperSession;
const forbidden = () => (session.signedIn ? fail(403, adminRefusalMessage()) : fail(401, 'No valid session. Please sign in.'));
const adminUser = (user) => {
  const { id, name, email, emailVerified, role, isActive, image, createdAt, updatedAt } = user;
  return { id, name, email, emailVerified, role, isActive, image, createdAt, updatedAt, twoFactorEnabled: twoStepOf(user).on };
};
// The server's EVENT_MESSAGES.cannotActOnSelf
const CANNOT_ACT_ON_SELF = "You can't change your own role or status, or delete yourself, from the admin panel.";
const person = (id) => {
  const u = getDb().users.find((x) => x.id === id);
  return u ? { id: u.id, name: u.name, email: u.email } : null;
};
const eventView = (e) => ({ ...e, actor: person(e.actorId), target: person(e.targetId) });

function page(list, query) {
  const pageNo = Math.max(Number(query.page) || 1, 1);
  const pageSize = clamp(Number(query.pageSize) || 20, 1, 100);
  return { items: list.slice((pageNo - 1) * pageSize, pageNo * pageSize), total: list.length, page: pageNo, pageSize };
}

export function registerAdminRoutes() {
  // Contact
  route('POST', '/api/contact/create-new-contact-form', ({ body }) => {
    const name = String(body.name || '').trim();
    const email = cleanEmail(body.email);
    const message = String(body.message || '').trim();
    if (!name || !message) return fail(400, 'Malformed data.');
    if (!email) return fail(400, 'Enter a valid email address.');
    if (body.imageKey && !usableContactImage(body.imageKey)) {
      return fail(400, 'The attached image has expired or can’t be used. Please attach it again.');
    }
    const contactForm = { id: newId(), name, email, message: message.slice(0, 2000), imageKey: body.imageKey || null, createdAt: new Date().toISOString() };
    getDb().contactForms.unshift(contactForm);
    return ok({ contactForm }, 201);
  });
  route('GET', '/api/contact/get-all-contact-forms', () => (isAdmin() ? ok({ contactForms: getDb().contactForms }) : forbidden()));
  route('DELETE', '/api/contact/delete-contact-form/:id', ({ params }) => {
    if (!isAdmin()) return forbidden();
    getDb().contactForms = getDb().contactForms.filter((c) => c.id !== params.id);
    return ok({ message: 'Success: Contact form deleted' });
  });
  route('DELETE', '/api/contact/delete-all-contact-forms', () => {
    if (!isAdmin()) return forbidden();
    getDb().contactForms = [];
    return ok({ message: 'Success: All contact forms deleted' });
  });

  // Admin users
  route('GET', '/api/users/admin/get-all-users', ({ query }) => {
    if (!isAdmin()) return forbidden();
    const search = String(query.search || '').toLowerCase();
    const list = getDb().users.filter(
      (u) =>
        (!search || u.name.toLowerCase().includes(search) || u.email.toLowerCase().includes(search)) &&
        (!query.role || u.role === query.role) &&
        (!query.status || (query.status === 'active') === u.isActive),
    );
    const { items, total, page: pageNo, pageSize } = page(list, query);
    return ok({ users: items.map(adminUser), total, page: pageNo, pageSize });
  });
  route('PATCH', '/api/users/admin/change-user-role', ({ body }) => {
    if (!isAdmin()) return forbidden();
    const user = getDb().users.find((u) => u.id === body.userId);
    if (!user) return fail(404, 'User not found.');
    if (user.id === me().id) return fail(403, 'You cannot change your own role.');
    const refusal = staffRefusal(user, me());
    if (refusal) return fail(403, refusal);
    if (!['USER', 'ADMIN', 'DEVELOPER'].includes(body.newRole)) return fail(400, 'Unknown role.');
    if (body.newRole === 'DEVELOPER' && me().role !== 'DEVELOPER') return fail(403, 'Only a developer can grant developer.');
    if (body.newRole === 'ADMIN' && me().role !== 'DEVELOPER') return fail(403, STAFF_MESSAGES.adminRoleRestricted);
    user.role = body.newRole;
    return ok({ user: adminUser(user) });
  });
  // Two-step sign-in taken off an account whose app and backup codes are lost (31 Dec 2026): staff
  // accounts are a developer's, as every other staff change; they're signed out everywhere
  // (nothing to do here, as mock mode is one person)
  route('PATCH', '/api/users/admin/reset-two-step/:userId', ({ params }) => {
    if (!isAdmin()) return forbidden();
    const user = getDb().users.find((u) => u.id === params.userId);
    if (!user) return fail(404, 'User not found.');
    if (user.id === me().id) return fail(403, CANNOT_ACT_ON_SELF);
    const refusal = staffRefusal(user, me());
    if (refusal) return fail(403, refusal);
    if (!twoStepOf(user).on) return fail(400, TWO_STEP_MESSAGES.twoStepAlreadyOff);
    clearTwoStep(user);
    return ok({ user: adminUser(user) });
  });
  for (const [path, isActive] of [['deactivate-user', false], ['reactivate-user', true]]) {
    route('PATCH', `/api/users/admin/${path}/:userId`, ({ params }) => {
      if (!isAdmin()) return forbidden();
      const user = getDb().users.find((u) => u.id === params.userId);
      if (!user) return fail(404, 'User not found.');
      if (user.id === me().id) return fail(403, 'You cannot change your own status.');
      const refusal = staffRefusal(user, me());
      if (refusal) return fail(403, refusal);
      user.isActive = isActive;
      return ok({ user: adminUser(user) });
    });
  }
  route('DELETE', '/api/users/admin/delete-user-by-id/:userId', ({ params }) => {
    if (!isAdmin()) return forbidden();
    if (params.userId === me().id) return fail(403, 'You cannot delete yourself.');
    const refusal = staffRefusal(getDb().users.find((u) => u.id === params.userId), me());
    if (refusal) return fail(403, refusal);
    getDb().users = getDb().users.filter((u) => u.id !== params.userId);
    return ok({ message: 'User deleted.' });
  });

  // Audit log (developer only)
  route('GET', '/api/events/get-paginated-events', ({ query }) => {
    if (!isDeveloper()) return forbidden();
    const search = String(query.search || '').toLowerCase();
    const list = getDb().events.filter(
      (e) =>
        (!query.level || e.level === query.level) &&
        (!query.domain || e.domain === query.domain) &&
        (!query.status || e.status === query.status) &&
        (!search || e.message.toLowerCase().includes(search)),
    );
    const { items, total, page: pageNo, pageSize } = page(list, query);
    return ok({ events: items.map(eventView), total, page: pageNo, pageSize });
  });
  route('PATCH', '/api/events/update-event-status/:eventId', ({ params, body }) => {
    if (!isDeveloper()) return forbidden();
    const event = getDb().events.find((e) => e.id === params.eventId);
    if (!event) return fail(404, 'Event not found.');
    event.status = body.status || event.status;
    return ok({ event: eventView(event) });
  });
  route('DELETE', '/api/events/delete-event/:eventId', ({ params }) => {
    if (!isDeveloper()) return forbidden();
    getDb().events = getDb().events.filter((e) => e.id !== params.eventId);
    return ok({ message: 'Event deleted.', id: params.eventId });
  });
  route('DELETE', '/api/events/delete-all-events', () => {
    if (!isDeveloper()) return forbidden();
    const count = getDb().events.length;
    getDb().events = [];
    return ok({ message: 'All events deleted.', count });
  });

  // The overview, gifts by code and referral rewards (docs/API.md "Admin"; ../adminOverview.js)
  route('GET', '/api/users/admin/overview', () => (isAdmin() ? ok({ overview: mockOverview(getDb()) }) : forbidden()));
  // Sign-ups by source and the funnel (docs/API.md "Where sign-ups come from"; ../signupSources.js)
  route('GET', '/api/users/admin/sign-up-sources', () =>
    isAdmin() ? ok({ signupSources: signupSourcesView(signupFunnelRows(getDb())) }) : forbidden(),
  );
  // The paying members, how free trials end and the months (docs/history/HISTORY.md job 21; ../priceNumbers.js)
  route('GET', '/api/users/admin/price-numbers', () => (isAdmin() ? ok({ priceNumbers: mockPriceNumbers(getDb()) }) : forbidden()));
  route('GET', '/api/users/admin/gifts', ({ query }) => {
    if (!isAdmin()) return forbidden();
    const db = getDb();
    const typed = typeof query.code === 'string' ? query.code.trim() : '';
    if (typed) {
      const code = normaliseShareCode(typed);
      if (!code) return fail(400, 'That gift code doesn’t exist. Check it and try again.');
      return ok({ gifts: (db.gifts || []).filter((gift) => gift.code === code).map((gift) => mockGiftView(db, gift)) });
    }
    const bought = (db.gifts || []).filter((gift) => gift.paidAt).sort((a, b) => String(b.paidAt).localeCompare(String(a.paidAt)));
    return ok({ gifts: bought.slice(0, 30).map((gift) => mockGiftView(db, gift)) });
  });
  route('GET', '/api/users/admin/referrals', () => {
    if (!isAdmin()) return forbidden();
    const db = getDb();
    const rewards = [...(db.referralRewards || [])].sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)));
    return ok({ rewards: rewards.slice(0, 50).map((reward) => mockReferralView(db, reward)) });
  });
}
