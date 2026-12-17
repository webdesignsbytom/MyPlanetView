import React, { useState } from 'react';
// Api
import { refundAdminShopOrder, sendAdminShopOrder } from '@/api/shopApi';
// Components
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
// Utils
import { formatDay } from '@/utils/functions/dates';
import { countryName } from '@/utils/map/countries';
import { formatPence } from '@/utils/shop/shopRules';
import { addressLines, statusWords } from '@/utils/shop/shopWords';
import { ADMIN_ROW } from '@/utils/layout/adminStyles';

const row = (label, value) =>
  value === null || value === undefined || value === '' ? null : (
    <>
      <dt className='font-medium'>{label}</dt>
      <dd className='min-w-0 break-words'>{value}</dd>
    </>
  );

/**
 * A print shop order on the admins' page (docs/API.md "The print shop"): what, who bought it,
 * where it goes, what it cost and left us, and Printful's side (its order, status, tries and
 * last error). A paid order not yet with Printful can be sent again; any paid one refunded in
 * full (Printful asked to stop it first), after asking.
 */
function AdminShopOrderItem({ order, onChanged }) {
  const [busy, setBusy] = useState(null);
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState('');
  const [note, setNote] = useState('');
  const money = (pence) => (pence === null || pence === undefined ? null : formatPence(pence, order.currency));

  const send = async () => {
    setBusy('send');
    setError('');
    setNote('');
    try {
      const answer = await sendAdminShopOrder(order.id);
      onChanged(answer.order);
      setNote(answer.sent ? 'Sent to Printful.' : `Printful refused it: ${answer.error || 'no reason given'}.`);
    } catch (err) {
      setError(err.friendlyMessage || 'It couldn’t be sent.');
    } finally {
      setBusy(null);
    }
  };

  const refund = async () => {
    setBusy('refund');
    setError('');
    setNote('');
    try {
      const answer = await refundAdminShopOrder(order.id);
      onChanged(answer.order);
      setAsking(false);
      setNote(answer.printfulStopped ? 'Refunded, and Printful stopped it.' : `Refunded. ${answer.printfulNote || ''}`.trim());
    } catch (err) {
      setError(err.friendlyMessage || 'It couldn’t be refunded.');
    } finally {
      setBusy(null);
    }
  };

  return (
    <li className={ADMIN_ROW} data-admin-shop-order={order.id} data-shop-status={order.status}>
      <div className='grid gap-0.5'>
        <span className='font-semibold'>
          {order.reference} · {order.quantity} × {order.name}
        </span>
        <span className='text-sm'>
          {statusWords(order.status).label}
          {order.printfulStatus ? ` · Printful: ${order.printfulStatus}` : ''}
        </span>
      </div>
      <dl className='grid grid-cols-[auto_minmax(0,1fr)] gap-x-4 gap-y-1 text-sm'>
        {row('Buyer', order.buyer ? `${order.buyer.name} <${order.buyer.email}>` : 'Account deleted')}
        {row('To', order.recipient ? addressLines(order.recipient, countryName).join(', ') : 'Forgotten after the claims window')}
        {row('Phone', order.recipient?.phone)}
        {row('Gift note', order.giftNote)}
        {row('Paid', money(order.totalPence))}
        {row('Printful’s cost', money(order.costPence))}
        {row('Left for us', money(order.profitPence))}
        {row('Ordered', order.paidAt ? formatDay(order.paidAt) : null)}
        {row('Posted', order.shippedAt ? formatDay(order.shippedAt) : null)}
        {row('Tracking', order.trackingNumber ? `${order.carrier ? `${order.carrier} ` : ''}${order.trackingNumber}` : null)}
        {row('Printful order', order.printfulOrderId)}
        {row('Tries', order.sendAttempts ? String(order.sendAttempts) : null)}
        {row('Last error', order.lastError)}
        {row('Print file', order.hasPrintFile ? null : 'Gone')}
      </dl>
      <InlineAlert>{error}</InlineAlert>
      {note ? (
        <p role='status' className='text-sm text-status-good'>
          {note}
        </p>
      ) : null}
      <div className='grid gap-2 sm:grid-cols-2'>
        {order.status === 'PAID' ? (
          <Button small onClick={send} busy={busy === 'send'} disabled={Boolean(busy)}>
            Send to Printful
          </Button>
        ) : null}
        {order.status !== 'DRAFT' && order.status !== 'REFUNDED' && !asking ? (
          <Button small quiet onClick={() => setAsking(true)} disabled={Boolean(busy)}>
            Refund…
          </Button>
        ) : null}
      </div>
      {asking ? (
        <div className='grid gap-2' role='group' aria-label='Refund this order?'>
          <p className='text-sm'>
            Refund {money(order.totalPence)} to {order.buyer?.name || 'the buyer'}? Printful is asked to stop it first; once it’s being
            printed, its cost isn’t refunded to us.
          </p>
          <div className='grid gap-2 sm:grid-cols-2'>
            <Button small danger onClick={refund} busy={busy === 'refund'}>
              Yes, refund it
            </Button>
            <Button small quiet onClick={() => setAsking(false)} disabled={Boolean(busy)}>
              Keep it
            </Button>
          </div>
        </div>
      ) : null}
    </li>
  );
}

export default AdminShopOrderItem;
