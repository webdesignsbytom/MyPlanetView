import React from 'react';
import { Link } from 'react-router-dom';
// Utils
import { shopOrderPath } from '@/utils/constants/routes';
import { formatDay } from '@/utils/functions/dates';
import { countryName } from '@/utils/map/countries';
import { formatPence } from '@/utils/shop/shopRules';
import { statusWords } from '@/utils/shop/shopWords';

/** An order in "Your orders" (docs/API.md "The print shop"): what, to whom, where it's got to */
function ShopOrderItem({ order }) {
  const status = statusWords(order.status);
  return (
    <li className='grid gap-1 py-3' data-shop-order-item={order.id} data-shop-status={order.status}>
      <Link to={shopOrderPath(order.id)} className='font-semibold text-colour6 underline underline-offset-2 hover:brightness-75'>
        {order.quantity > 1 ? `${order.quantity} × ` : ''}
        {order.name}
      </Link>
      <span className='text-sm'>
        {status.label} · {formatPence(order.totalPence, order.currency)} · {order.reference}
      </span>
      <span className='text-sm opacity-85'>
        {order.recipient ? `To ${order.recipient.name}, ${countryName(order.recipient.countryCode)}` : 'Delivered'}
        {order.paidAt ? ` · ordered ${formatDay(order.paidAt)}` : ''}
      </span>
      {order.trackingUrl ? (
        <a href={order.trackingUrl} target='_blank' rel='noopener noreferrer' className='inline-block py-0.5 text-sm text-colour6 underline underline-offset-2 hover:brightness-75'>
          Track the parcel (opens in a new tab)
        </a>
      ) : null}
    </li>
  );
}

export default ShopOrderItem;
