// Mock mode only: influencer codes (docs/API.md, "Promo codes"). The public check before
// signing up, and the admin's list, new code and changes (ADMIN or DEVELOPER; switch roles
// from the mock badge, or open a page with ?mockRole=ADMIN). The sign-up itself is in
// handlers/account.js; the free days are a trial on the first paid Checkout (handlers/billing.js).
import { fail, nothingToChange, ok, route } from '../mockAdapter';
import { getDb, me, newId, session } from '../store';
import { adminRefusalMessage, isAdminSession } from '../staffAccounts';
import { PROMO_MESSAGES, parsePromoCodeInput, promoCodeView, usablePromoCode } from '../promoCodes';
import { codeTrialDays } from '@/utils/plans/promoCodes';

const isAdmin = isAdminSession;
const forbidden = () => (session.signedIn ? fail(403, adminRefusalMessage()) : fail(401, 'No valid session. Please sign in.'));
// As the server's withCreator: the creator's address as their account's id
function withCreator({ creatorEmail, ...data }) {
  if (creatorEmail === undefined) return { data };
  if (creatorEmail === null) return { data: { ...data, creatorId: null } };
  const user = getDb().users.find((u) => String(u.email).toLowerCase() === creatorEmail);
  return user ? { data: { ...data, creatorId: user.id } } : { unknown: true };
}

const newestFirst = (a, b) => String(b.createdAt).localeCompare(String(a.createdAt)) || String(b.id).localeCompare(String(a.id));

export function registerPromoCodeRoutes() {
  // Anyone: a usable code and its offer (no label), else 404
  route('GET', '/api/promo-codes/:code', ({ params }) => {
    const promo = usablePromoCode(params.code);
    if (!promo) return fail(404, PROMO_MESSAGES.invalid);
    // A member's invite code says who it's from, by first name (docs/API.md "Give a month, get a month")
    const owner = promo.ownerId ? getDb().users.find((u) => u.id === promo.ownerId) : null;
    return ok({
      promoCode: {
        code: promo.code,
        freePlan: promo.freePlan ?? null,
        trialDays: codeTrialDays(promo),
        fromFriend: owner ? String(owner.name || '').trim().split(/\s+/)[0] || null : null,
      },
    });
  });

  route('GET', '/api/users/admin/promo-codes', () => {
    if (!isAdmin()) return forbidden();
    const db = getDb();
    // The admins' codes only: members' invite codes are their own
    return ok({ promoCodes: [...(db.promoCodes || [])].filter((p) => !p.ownerId).sort(newestFirst).map(promoCodeView) });
  });

  route('POST', '/api/users/admin/promo-codes', ({ body }) => {
    if (!isAdmin()) return forbidden();
    const parsed = parsePromoCodeInput(body);
    if (!parsed.ok) return fail(400, PROMO_MESSAGES[parsed.message]);
    const db = getDb();
    db.promoCodes = db.promoCodes || [];
    if (db.promoCodes.some((p) => p.code === parsed.data.code)) return fail(409, PROMO_MESSAGES.taken);
    const resolved = withCreator(parsed.data);
    if (resolved.unknown) return fail(400, PROMO_MESSAGES.creatorUnknown);
    const promo = {
      id: newId(),
      active: true,
      maxUses: null,
      endsAt: null,
      ...resolved.data,
      createdById: me().id,
      createdAt: new Date().toISOString(),
    };
    db.promoCodes.push(promo);
    return ok({ promoCode: promoCodeView(promo) }, 201);
  });

  // The code itself never changes (it's in people's posts); `active: false` turns it off
  route('PATCH', '/api/users/admin/promo-codes/:promoCodeId', ({ params, body }) => {
    if (!isAdmin()) return forbidden();
    const promo = (getDb().promoCodes || []).find((p) => p.id === params.promoCodeId && !p.ownerId);
    if (!promo) return fail(404, PROMO_MESSAGES.notFound);
    // As the server's PROMO_CODE_CHANGE_FIELDS
    const nothing = nothingToChange(body, ['code', 'label', 'maxUses', 'endsAt', 'freePlan', 'creatorEmail', 'active']);
    if (nothing) return nothing;
    const parsed = parsePromoCodeInput(body, { existing: promo });
    if (!parsed.ok) return fail(400, PROMO_MESSAGES[parsed.message]);
    const resolved = withCreator(parsed.data);
    if (resolved.unknown) return fail(400, PROMO_MESSAGES.creatorUnknown);
    Object.assign(promo, resolved.data);
    // As the server, the reply carries no counts
    const { signUps: _s, verified: _v, trials: _t, paying: _p, ...view } = promoCodeView(promo);
    return ok({ promoCode: view });
  });
}
