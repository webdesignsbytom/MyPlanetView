// The mock's creator payout routes (docs/API.md "Creator payouts"), as the server answers them.
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { BOUNTY_MESSAGES } from '@/dev/mock/creatorBounties';
import { db, freshStore, get, post, registerAllRoutes, signOut, testUser } from '../mockApi';

beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

const asAdmin = () => (testUser().role = 'ADMIN');
const sam = async () => (await get('/api/users/admin/creator-payouts')).data.creators.find((c) => c.code === 'SAMTRAVELS');
const idOf = (name) => db().creatorBounties.find((b) => b.followerName === name).id;

describe('creator payouts', () => {
  it('are for admins only', async () => {
    expect((await get('/api/users/admin/creator-payouts')).status).toBe(403);
    expect((await post('/api/users/admin/creator-bounties/paid', { bountyIds: [idOf('Riley Shaw')], note: 'x' })).status).toBe(403);
    expect((await post(`/api/users/admin/creator-bounties/${idOf('Ben Silva')}/release`)).status).toBe(403);
    signOut();
    expect((await get('/api/users/admin/creator-payouts')).status).toBe(401);
  });

  it('list each creator’s code with its bounties and totals', async () => {
    asAdmin();
    const { data } = await get('/api/users/admin/creator-payouts');
    expect(data.rules.cents).toEqual({ REGULAR: 500, PREMIUM: 1000 });
    expect(await sam()).toMatchObject({ code: 'SAMTRAVELS', active: true, payableCents: 1500, paidCents: 500 });
    expect((await sam()).bounties).toHaveLength(7);
  });

  it('mark one creator’s payable bounties paid with the payment’s reference, once', async () => {
    asAdmin();
    const ids = [idOf('Riley Shaw'), idOf('Noor Haddad')];
    expect((await post('/api/users/admin/creator-bounties/paid', { bountyIds: ids, note: ' ' })).message).toBe(BOUNTY_MESSAGES.bountyNoteMissing);
    expect((await post('/api/users/admin/creator-bounties/paid', { bountyIds: [], note: 'x' })).message).toBe(BOUNTY_MESSAGES.bountiesInvalid);
    expect((await post('/api/users/admin/creator-bounties/paid', { bountyIds: [...ids, idOf('Kim Lee')], note: 'x' })).status).toBe(409);
    const paid = await post('/api/users/admin/creator-bounties/paid', { bountyIds: ids, note: 'PayPal 7XK2' });
    expect(paid.data).toEqual({ paid: { count: 2, cents: 1500 } });
    expect(await sam()).toMatchObject({ payableCents: 0, paidCents: 2000 });
    expect((await post('/api/users/admin/creator-bounties/paid', { bountyIds: ids, note: 'PayPal 7XK2' })).message).toBe(BOUNTY_MESSAGES.bountiesNotPayable);
  });

  it('pay or cancel a held bounty', async () => {
    asAdmin();
    const ben = idOf('Ben Silva');
    expect((await post(`/api/users/admin/creator-bounties/${ben}/release`)).data).toEqual({ bounty: { id: ben, status: 'WAITING' } });
    expect((await post(`/api/users/admin/creator-bounties/${ben}/cancel`)).message).toBe(BOUNTY_MESSAGES.bountyNotHeld);
    db().creatorBounties.find((b) => b.id === ben).heldAt = new Date().toISOString();
    expect((await post(`/api/users/admin/creator-bounties/${ben}/cancel`)).data).toEqual({ bounty: { id: ben, status: 'CANCELLED' } });
    expect((await post('/api/users/admin/creator-bounties/bounty-nope/release')).message).toBe(BOUNTY_MESSAGES.bountyNotFound);
  });
});
