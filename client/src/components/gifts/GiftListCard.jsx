import React, { useId } from 'react';
import { Link } from 'react-router-dom';
// Components
import PaperCard from '@/components/common/PaperCard';
import ShareLinkBox from '@/components/common/ShareLinkBox';
// Utils
import { giftPath } from '@/utils/constants/routes';
import { GIFT_STATUS_WORDS, giftTitle } from '@/utils/gifts/giftWords';
import { formatDay } from '@/utils/functions/dates';
import { giftShare } from '@/utils/sharing/shareLinks';

// The gifts you've bought (docs/API.md "Gifts"), newest first: each code, who it's for, where
// it stands, and its page (to print or send on), with its link to copy or send (the share dialog).
function GiftListCard({ gifts }) {
  const uid = useId();

  return (
    <PaperCard strip title='Your gifts' titleId={`${uid}-title`}>
      {gifts.length ? (
        <ul className='grid divide-y divide-dashed divide-poster-brown/50' aria-labelledby={`${uid}-title`}>
          {gifts.map((gift) => (
            <li key={gift.id} className='grid gap-2 py-3' data-gift-code={gift.code ?? undefined} data-gift-status={gift.status}>
              <div className='grid gap-0.5'>
                <span className='font-semibold'>
                  {giftTitle(gift)}
                  {gift.toName ? ` for ${gift.toName}` : ''}
                </span>
                {/* No code until its payment's through (a bank debit's, docs/API.md "Late payments") */}
                {gift.code ? <span className='font-mono text-lg tracking-widest'>{gift.code}</span> : null}
                <span className='text-sm opacity-80'>
                  {GIFT_STATUS_WORDS[gift.status] ?? gift.status}
                  {gift.paidAt ? ` · bought ${formatDay(gift.paidAt)}` : ''}
                  {gift.redeemedAt ? ` · redeemed ${formatDay(gift.redeemedAt)}` : ''}
                </span>
              </div>
              {gift.status === 'READY' ? (
                <ShareLinkBox {...giftShare({ link: `${window.location.origin}${giftPath(gift.code)}`, gift })}>
                  <Link to={giftPath(gift.code)} className='btn-paper text-center'>
                    Open the gift
                  </Link>
                </ShareLinkBox>
              ) : null}
            </li>
          ))}
        </ul>
      ) : (
        <p>None yet. Gifts you buy show here, with their codes.</p>
      )}
    </PaperCard>
  );
}

export default GiftListCard;
