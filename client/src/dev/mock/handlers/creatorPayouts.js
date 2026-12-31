// Mock mode only: creator payouts (docs/API.md "Creator payouts"), the admins' page
// (ADMIN or DEVELOPER; open it with ?mockRole=ADMIN). The rules are dev/mock/creatorBounties.js;
// no payment earns a bounty here (no Stripe), so the store's are the seed's.
import { fail, ok, route } from '../mockAdapter';
import { me, session } from '../store';
import { adminRefusalMessage, isAdminSession } from '../staffAccounts';
import { BOUNTY_MESSAGES, bountyStatus, creatorPayouts, decideHeldBounty, markBountiesPaid, parseMarkPaid } from '../creatorBounties';

const isAdmin = isAdminSession;
const forbidden = () => (session.signedIn ? fail(403, adminRefusalMessage()) : fail(401, 'No valid session. Please sign in.'));
// The mock's ids aren't all UUIDs: any id of the store's shape
const isId = (id) => /^[\w-]{1,64}$/.test(id);

const decide = (pay) => ({ params }) => {
  if (!isAdmin()) return forbidden();
  const result = isId(params.bountyId) ? decideHeldBounty(params.bountyId, { pay }) : null;
  if (!result) return fail(404, BOUNTY_MESSAGES.bountyNotFound);
  if (result.notHeld) return fail(409, BOUNTY_MESSAGES.bountyNotHeld);
  return ok({ bounty: { id: result.id, status: bountyStatus(result) } });
};

export function registerCreatorPayoutRoutes() {
  route('GET', '/api/users/admin/creator-payouts', () => {
    if (!isAdmin()) return forbidden();
    return ok(creatorPayouts());
  });

  route('POST', '/api/users/admin/creator-bounties/paid', ({ body }) => {
    if (!isAdmin()) return forbidden();
    const parsed = parseMarkPaid(body, isId);
    if (!parsed.ok) return fail(400, BOUNTY_MESSAGES[parsed.message]);
    const result = markBountiesPaid({ ...parsed.data, paidById: me().id });
    if (!result.ok) return fail(409, BOUNTY_MESSAGES.bountiesNotPayable);
    return ok({ paid: { count: result.count, cents: result.cents } });
  });

  route('POST', '/api/users/admin/creator-bounties/:bountyId/release', decide(true));
  route('POST', '/api/users/admin/creator-bounties/:bountyId/cancel', decide(false));
}
