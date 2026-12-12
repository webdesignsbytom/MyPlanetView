// Creator payouts (docs/API.md "Creator payouts"; ADMIN or DEVELOPER): what each creator's
// code has earned, and marking it paid. Each function returns the payload (`res.data.data`);
// errors keep the client's `friendlyMessage`.
import client from './client';
import { ADMIN_CREATOR_BOUNTIES_API, ADMIN_CREATOR_PAYOUTS_API } from '@/utils/constants/apiRoutes';

const data = (promise) => promise.then((res) => res.data?.data ?? {});
const enc = encodeURIComponent;

/** -> `{ creators, rules }`: each creator's code with its bounties and totals, and the rules' numbers */
export const getCreatorPayouts = () => data(client.get(ADMIN_CREATOR_PAYOUTS_API));

/** One creator's payable bounties paid together, `note` the PayPal or Wise reference -> `{ paid: { count, cents } }` */
export const markBountiesPaid = (bountyIds, note) => data(client.post(`${ADMIN_CREATOR_BOUNTIES_API}/paid`, { bountyIds, note }));

/** A bounty held for the same card as another follower's: paid as any other -> `{ bounty: { id, status } }` */
export const releaseBounty = (bountyId) => data(client.post(`${ADMIN_CREATOR_BOUNTIES_API}/${enc(bountyId)}/release`));

/** A held bounty cancelled for good -> `{ bounty: { id, status } }` */
export const cancelBounty = (bountyId) => data(client.post(`${ADMIN_CREATOR_BOUNTIES_API}/${enc(bountyId)}/cancel`));
