import React, { useState } from 'react';
// Components
import Button from '@/components/common/Button';
// Utils
import {
  BOUNTY_STATUS_LABELS,
  bountyPlanWords,
  bountyStatusWords,
  creatorAccountWords,
  money,
  payableBounties,
} from '@/utils/admin/creatorPayouts';

// What needs an admin first: held, then payable, then the rest by how far along
const STATUS_ORDER = ['HELD', 'PAYABLE', 'WAITING', 'EARNING', 'PAID', 'CANCELLED'];
const STATUS_TONES = { HELD: 'tone-warn', PAYABLE: 'tone-good', WAITING: 'tone-info', EARNING: 'tone-info', PAID: 'tone-good', CANCELLED: 'tone-danger' };
const SHOWN_FIRST = 10;
const count = (n) => Number(n || 0).toLocaleString('en-GB');

/**
 * One creator's code on the payouts page: the code, its label and the creator's account, what it
 * brought and earned (payable now, paid so far), "Mark paid" for what's payable, and each
 * follower's bounty with where it stands; a held one (the same card as another follower's) with
 * "Pay it" and "Cancel it". `busyId` is the bounty being changed.
 */
function CreatorPayoutItem({ creator, rules, busyId, onMarkPaid, onRelease, onCancel }) {
  const [showAll, setShowAll] = useState(false);
  const headingId = `creator-${creator.id}-heading`;
  const due = payableBounties(creator);
  const currency = rules?.currency;
  const sorted = [...(creator.bounties || [])].sort((a, b) => STATUS_ORDER.indexOf(a.status) - STATUS_ORDER.indexOf(b.status));
  const shown = showAll ? sorted : sorted.slice(0, SHOWN_FIRST);

  return (
    <article
      className='grid content-start gap-3 border-2 border-dashed border-poster-brown/60 bg-paper-cream px-4 py-4'
      aria-labelledby={headingId}
      data-creator-payout={creator.code}
    >
      <div className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2'>
        <div className='grid min-w-0 gap-1'>
          <h3 id={headingId} className='break-all font-travel text-2xl uppercase leading-tight tracking-wide text-poster-red-deep'>
            {creator.code}
          </h3>
          <p className='break-words text-sm'>{creator.label}</p>
          <p className='break-words text-sm' data-creator-account>
            {creatorAccountWords(creator)}
          </p>
        </div>
        <span className={`rounded border px-2 py-0.5 text-xs font-semibold ${creator.active ? 'tone-good' : 'tone-danger'}`}>
          {creator.active ? 'On' : 'Off'}
        </span>
      </div>

      <dl className='grid grid-cols-2 gap-2 border-t-2 border-dashed border-poster-brown/40 pt-3 text-center sm:grid-cols-4'>
        {[
          ['Sign-ups', count(creator.signUps)],
          ['Paying', count(creator.paying)],
          ['Payable now', money(creator.payableCents, currency)],
          ['Paid so far', money(creator.paidCents, currency)],
        ].map(([label, value]) => (
          <div key={label} className='grid gap-0.5'>
            <dt className='text-xs uppercase tracking-wide text-colour9'>{label}</dt>
            <dd className='font-travel text-2xl leading-none' data-creator-total={label}>
              {value}
            </dd>
          </div>
        ))}
      </dl>

      {due.length ? (
        <div className='grid justify-end'>
          <Button small onClick={() => onMarkPaid(creator)} ariaLabel={`Mark ${money(creator.payableCents, currency)} paid to ${creator.code}`}>
            Mark {money(creator.payableCents, currency)} paid
          </Button>
        </div>
      ) : null}

      {sorted.length ? (
        <ul className='grid gap-2' aria-label={`Followers of ${creator.code}`}>
          {shown.map((bounty) => (
            <li
              key={bounty.id}
              className='grid gap-2 border-t border-dashed border-poster-brown/40 pt-2 text-sm sm:grid-cols-[minmax(0,1fr)_auto] sm:items-center'
              data-bounty-status={bounty.status}
            >
              <div className='grid min-w-0 gap-0.5'>
                <p className='break-words'>
                  <span className='font-semibold'>{bounty.follower || 'An account since deleted'}</span> · {bountyPlanWords(bounty)}
                </p>
                <p className='break-words'>
                  <span className={`mr-2 rounded border px-1.5 py-0.5 text-xs font-semibold ${STATUS_TONES[bounty.status] || ''}`}>
                    {BOUNTY_STATUS_LABELS[bounty.status] || bounty.status}
                  </span>
                  {bountyStatusWords(bounty, rules)}
                </p>
              </div>
              {bounty.status === 'HELD' ? (
                <div className='grid grid-row justify-end gap-2'>
                  <Button
                    small
                    busy={busyId === bounty.id}
                    ariaLabel={`Pay ${creator.code} for ${bounty.follower || 'this follower'}`}
                    onClick={() => onRelease(bounty)}
                  >
                    Pay it
                  </Button>
                  <Button
                    small
                    danger
                    disabled={busyId === bounty.id}
                    ariaLabel={`Cancel ${creator.code}’s bounty for ${bounty.follower || 'this follower'}`}
                    onClick={() => onCancel(bounty, creator)}
                  >
                    Cancel it
                  </Button>
                </div>
              ) : null}
            </li>
          ))}
        </ul>
      ) : (
        <p className='text-sm'>No follower has paid yet.</p>
      )}

      {sorted.length > SHOWN_FIRST && !showAll ? (
        <div className='grid justify-center'>
          <Button small quiet onClick={() => setShowAll(true)}>
            Show all {count(sorted.length)}
          </Button>
        </div>
      ) : null}
    </article>
  );
}

export default CreatorPayoutItem;
