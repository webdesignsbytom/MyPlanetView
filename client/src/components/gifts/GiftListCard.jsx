import React from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaGift } from 'react-icons/fa';
// Components
import ShareLinkBox from '@/components/common/ShareLinkBox';
import StubTicket from '@/components/common/StubTicket';
// Utils
import { giftPath } from '@/utils/constants/routes';
import { GIFT_PENDING_NOTE, GIFT_STATUS_WORDS, giftTitle } from '@/utils/gifts/giftWords';
import { formatDay } from '@/utils/functions/dates';
import { giftShare } from '@/utils/sharing/shareLinks';

// A gift's status as a rubber stamp, tilted, in the ticket's gold: filled faintly while it's
// ready to give, plain while its payment's on its way, faded once it's used or refunded (the
// challenges list's stamps, components/challenges/ChallengeListCard.jsx)
const STATUS_LOOK = {
  READY: 'border-atlas-gold bg-atlas-gold/15 text-atlas-gold',
  PENDING: 'border-atlas-gold-muted text-atlas-gold',
  REDEEMED: 'border-atlas-gold-muted text-atlas-gold-muted',
  REFUNDED: 'border-atlas-gold-muted text-atlas-gold-muted',
};

// "Open the gift" at the small buttons' size, so it and "Copy link" and "Share" beside it are one
// size (Button's `small`)
const OPEN_SIZE = '[--btn-leading:1.25rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.25rem] [--btn-size:1rem] pointer-coarse:[--btn-pad-y:0.5rem]';

// Its code, the day it was bought and the day it was redeemed, as a boarding pass's fields: a
// small gold label over each value. The code spans the row on a phone, where it's too wide to
// share it
function GiftFields({ gift }) {
  const fields = [
    // No code until its payment's through (a bank debit's, docs/API.md "Late payments")
    ...(gift.code ? [{ key: 'code', label: 'Code', value: gift.code }] : []),
    ...(gift.paidAt ? [{ key: 'bought', label: 'Bought', value: formatDay(gift.paidAt) }] : []),
    ...(gift.redeemedAt ? [{ key: 'redeemed', label: 'Redeemed', value: formatDay(gift.redeemedAt) }] : []),
  ];
  if (!fields.length) return null;
  return (
    <dl className='grid grid-cols-2 gap-x-6 gap-y-3 md:auto-cols-max md:grid-flow-col md:grid-cols-none md:gap-x-10'>
      {fields.map(({ key, label, value }) => (
        <div key={key} data-gift-field={key} className={`grid content-start gap-0.5 ${key === 'code' ? 'col-span-2 md:col-span-1' : ''}`}>
          <dt className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{label}</dt>
          <dd className={key === 'code' ? 'font-mono text-lg font-semibold tracking-widest' : 'text-sm font-semibold'}>{value}</dd>
        </div>
      ))}
    </dl>
  );
}

// The gifts you've bought (docs/API.md "Gifts"), newest first (1 Jan 2027, the user's wish: "have
// the data in a ticket"): the heading on the page's ground, then each gift a ticket
// (common/StubTicket: its stub the gift stamped, its number and a barcode), its title and who it's
// for, where it stands stamped beside it, its code and dates as a boarding pass's fields. One still
// to give has its page (to print or send on) and its link to copy or send (the share dialog) along
// the foot; one paid by a bank debit says when its code comes. In none, a blank ticket.
function GiftListCard({ gifts }) {
  return (
    <section aria-labelledby='your-gifts-heading' data-gift-list='' className='grid content-start gap-4 text-ground-ink'>
      <h2 id='your-gifts-heading' className='ground-inset text-3xl font-bold leading-tight text-ground-title sm:text-4xl'>
        Your gifts
      </h2>
      {gifts.length ? (
        <ul className='grid gap-4'>
          {gifts.map((gift, index) => (
            <StubTicket key={gift.id} icon={FaGift} number={index + 1} data-gift-code={gift.code ?? undefined} data-gift-status={gift.status}>
              <div className='grid gap-4'>
                <div className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-4'>
                  <h3 className='break-words text-xl font-bold leading-tight sm:text-2xl'>
                    {giftTitle(gift)}
                    {gift.toName ? ` for ${gift.toName}` : ''}
                  </h3>
                  <span
                    data-gift-stamp=''
                    className={`-rotate-6 rounded-md border-2 border-double px-2.5 py-1 text-2xs font-bold uppercase tracking-xl ${STATUS_LOOK[gift.status] || STATUS_LOOK.REDEEMED}`}
                  >
                    {GIFT_STATUS_WORDS[gift.status] ?? gift.status}
                  </span>
                </div>
                <GiftFields gift={gift} />
                {gift.status === 'PENDING' ? <p className='text-sm'>{GIFT_PENDING_NOTE}</p> : null}
                {gift.status === 'READY' ? (
                  <div className='grid gap-2 border-t border-dashed border-atlas-gold-muted pt-4 sm:auto-cols-max sm:grid-flow-col sm:items-start' data-gift-actions=''>
                    <Link to={giftPath(gift.code)} className={`btn-poster grid-row justify-center gap-2 ${OPEN_SIZE}`}>
                      <FaGift aria-hidden='true' className='self-center' />
                      <span>Open the gift</span>
                    </Link>
                    <ShareLinkBox {...giftShare({ link: `${window.location.origin}${giftPath(gift.code)}`, gift })} />
                  </div>
                ) : null}
              </div>
            </StubTicket>
          ))}
        </ul>
      ) : (
        <StubTicket as='div' icon={FaGift} number={1} data-gift-none=''>
          <p>None yet. Gifts you buy show here, with their codes.</p>
        </StubTicket>
      )}
    </section>
  );
}

export default GiftListCard;
