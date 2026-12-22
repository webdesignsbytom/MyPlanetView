import React, { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
// Api
import { getCreatorPayouts, releaseBounty } from '@/api/creatorPayoutsApi';
// Constants
import { ADMIN_PROMO_CODES_PAGE_URL } from '@/utils/constants/routes';
// Icons
import { FaBullhorn } from 'react-icons/fa';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import CreatorPayoutItem from './CreatorPayoutItem';
import MarkPaidDialog from './MarkPaidDialog';
import CancelBountyDialog from './CancelBountyDialog';
// Utils
import { downloadCsv, dueCsv, dueCsvName, money, payoutRuleWords } from '@/utils/admin/creatorPayouts';

/**
 * Creator payouts (docs/API.md "Creator payouts"): how a creator earns, what's due across them
 * all with the file to pay from, then each creator's code with its followers' bounties. Marking
 * paid, paying or cancelling a held one reads the list again, as the server decides each status.
 */
function AdminCreatorsMainContainer() {
  const [payouts, setPayouts] = useState(null);
  const [error, setError] = useState(null);
  const [paying, setPaying] = useState(null); // the creator whose payable bounties are being marked paid
  const [cancelling, setCancelling] = useState(null); // { bounty, code }
  const [busyId, setBusyId] = useState(null);
  const [actionError, setActionError] = useState(null);
  const [done, setDone] = useState(null);

  const load = useCallback(() => {
    setError(null);
    return getCreatorPayouts()
      .then((page) => setPayouts({ creators: page.creators || [], rules: page.rules }))
      .catch((err) => setError(err.friendlyMessage || 'The payouts couldn’t be loaded.'));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const creators = payouts?.creators || [];
  const rules = payouts?.rules;
  const dueCents = creators.reduce((sum, creator) => sum + (creator.payableCents || 0), 0);
  const dueCount = creators.filter((creator) => creator.payableCents > 0).length;

  const paid = async (creator) => {
    setPaying(null);
    setDone(`${money(creator.payableCents, rules?.currency)} marked paid to ${creator.code}.`);
    await load();
  };

  const release = async (bounty) => {
    setBusyId(bounty.id);
    setActionError(null);
    setDone(null);
    try {
      await releaseBounty(bounty.id);
      setDone(`The bounty for ${bounty.follower || 'that follower'} will be paid as any other.`);
      await load();
    } catch (err) {
      setActionError(err.friendlyMessage || 'It couldn’t be changed.');
    } finally {
      setBusyId(null);
    }
  };

  const cancelled = async (bounty) => {
    setCancelling(null);
    setDone(`The bounty for ${bounty.follower || 'that follower'} is cancelled.`);
    await load();
  };

  const download = () => downloadCsv(dueCsv(creators), dueCsvName());

  return (
    <>
      <PaperCard
        title='What’s due'
        titleId='admin-creators-due-heading'
        action={
          <Button small quiet onClick={load} ariaLabel='Reload the creator payouts'>
            Reload
          </Button>
        }
      >
        {rules ? <p className='text-sm'>{payoutRuleWords(rules)}</p> : null}
        <p className='text-sm'>
          Pay each creator once a month in dollars, by PayPal or Wise, then mark it paid here with the payment’s reference. A creator’s
          own account (linked on the{' '}
          <Link to={ADMIN_PROMO_CODES_PAGE_URL} className='underline'>
            promo codes page
          </Link>
          ) never earns one, and a code turned off earns nothing more.
        </p>
        {error ? <InlineAlert>{error}</InlineAlert> : null}
        {payouts ? (
          <div className='grid gap-3 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-center'>
            <p className='font-semibold' data-creators-due>
              {dueCents
                ? `${money(dueCents, rules?.currency)} payable now, to ${dueCount === 1 ? 'one creator' : `${dueCount.toLocaleString('en-GB')} creators`}.`
                : 'Nothing is payable now.'}
            </p>
            <Button quiet onClick={download} disabled={!dueCents}>
              Download what’s due (.csv)
            </Button>
          </div>
        ) : null}
        <InlineAlert>{actionError}</InlineAlert>
        {done ? <InlineAlert tone='good'>{done}</InlineAlert> : null}
      </PaperCard>

      <PaperCard title='Creators' titleId='admin-creators-heading'>
        {payouts === null && !error ? (
          <PanelEmptyState busy shape='card' icon={<FaBullhorn />} title='Loading the creators…' />
        ) : null}
        {payouts && !creators.length ? <p className='text-center'>No creator’s code yet: make one on the promo codes page.</p> : null}
        {creators.length ? (
          <ul className='grid gap-3 lg:grid-cols-2' aria-label='Creators’ codes'>
            {creators.map((creator) => (
              <li key={creator.id} className='grid'>
                <CreatorPayoutItem
                  creator={creator}
                  rules={rules}
                  busyId={busyId}
                  onMarkPaid={setPaying}
                  onRelease={release}
                  onCancel={(bounty, owner) => setCancelling({ bounty, code: owner.code })}
                />
              </li>
            ))}
          </ul>
        ) : null}
      </PaperCard>

      {paying ? <MarkPaidDialog creator={paying} onPaid={paid} onClose={() => setPaying(null)} /> : null}
      {cancelling ? (
        <CancelBountyDialog bounty={cancelling.bounty} code={cancelling.code} onCancelled={cancelled} onClose={() => setCancelling(null)} />
      ) : null}
    </>
  );
}

export default AdminCreatorsMainContainer;
