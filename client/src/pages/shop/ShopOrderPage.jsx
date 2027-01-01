import React, { useCallback, useEffect, useState } from 'react';
import { Link, useParams, useSearchParams } from 'react-router-dom';
// Api
import { getMyShopOrder } from '@/api/shopApi';
// Constants
import { CONTACT_PAGE_URL, SHOP_ORDERS_PAGE_URL, SHOP_ORDER_PAGE_URL, SHOP_PAGE_URL } from '@/utils/constants/routes';
// Icons
import { FaBoxOpen } from 'react-icons/fa';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import PaperCard from '@/components/common/PaperCard';
import InlineAlert from '@/components/common/InlineAlert';
import PageNote from '@/components/common/PageNote';
import PageLoading from '@/components/common/PageLoading';
// Utils
import { trackCheckoutPaid } from '@/utils/analytics/siteActions';
import { formatDay } from '@/utils/functions/dates';
import { countryName } from '@/utils/map/countries';
import { formatPence } from '@/utils/shop/shopRules';
import { CLAIMS_WORDS, addressLines, statusWords } from '@/utils/shop/shopWords';

// Back from Checkout, Stripe's word that it's paid can take a moment: asked again after these
const PAID_CHECKS_MS = [3000, 8000, 15000, 30000];

const LINK = 'text-colour6 underline underline-offset-2 hover:brightness-75';

/**
 * One of your print shop orders (docs/API.md "The print shop"; signed in): what it is, where it's
 * going and where it's got to, with the parcel's tracking once posted. Back from Checkout
 * (`?paid=1`) it says thank you and checks again until the payment's through.
 */
function ShopOrderPage() {
  const { orderId } = useParams();
  const [params] = useSearchParams();
  const paid = params.get('paid') === '1';
  const [state, setState] = useState({ loaded: false, order: null, error: '' });

  const load = useCallback(
    () =>
      getMyShopOrder(orderId)
        .then(({ order }) => setState({ loaded: true, order, error: '' }))
        .catch((err) => setState((was) => ({ ...was, loaded: true, error: err.friendlyMessage || 'That order couldn’t be loaded.' }))),
    [orderId],
  );

  // Back from a paid Checkout: the purchase, counted once (utils/analytics/siteActions.js)
  useEffect(() => {
    if (paid) trackCheckoutPaid('print');
  }, [paid]);

  useEffect(() => {
    load();
  }, [load]);

  const waiting = state.order?.status === 'DRAFT';
  useEffect(() => {
    if (!paid || !waiting) return undefined;
    const timers = PAID_CHECKS_MS.map((ms) => window.setTimeout(load, ms));
    return () => timers.forEach((timer) => window.clearTimeout(timer));
  }, [paid, waiting, load]);

  const { order } = state;
  const status = order ? statusWords(order.status) : null;

  return (
    <>
      <AppPageHead route={SHOP_ORDER_PAGE_URL} />
      <AppPageShell width='max-w-3xl' mainProps={{ 'aria-labelledby': 'shop-order-heading' }}>
        <PageTitleCard page='Print shop' title={order ? order.name : 'Your order'} headingId='shop-order-heading' subtitle={order?.reference} />
        {paid ? (
          <PageNote role='status' className='font-medium' data-shop-thanks=''>
            {order?.status === 'PENDING'
              ? 'Thank you. Bank payments take a few days to clear: we’ll email you once yours has.'
              : 'Thank you. A receipt is on its way to your email, and we’ll email again when it’s posted.'}
          </PageNote>
        ) : null}
        <InlineAlert>{state.error}</InlineAlert>
        {!state.loaded ? (
          <PageLoading icon={<FaBoxOpen />} title='Loading your order…' />
        ) : order ? (
          <PaperCard strip title={status.label} titleId='shop-order-status' data-shop-status={order.status}>
            <p>{status.text}</p>
            {order.trackingUrl || order.trackingNumber ? (
              <p data-shop-tracking=''>
                {order.carrier ? `${order.carrier}: ` : ''}
                {order.trackingUrl ? (
                  <a href={order.trackingUrl} target='_blank' rel='noopener noreferrer' className={LINK}>
                    {order.trackingNumber || 'Track the parcel'} (opens in a new tab)
                  </a>
                ) : (
                  order.trackingNumber
                )}
              </p>
            ) : null}
            <dl className='grid grid-cols-[auto_minmax(0,1fr)] gap-x-4 gap-y-2'>
              <dt className='font-medium'>What</dt>
              <dd>
                {order.quantity} × {order.name}
              </dd>
              <dt className='font-medium'>To</dt>
              <dd>
                {order.recipient ? (
                  <address className='not-italic'>
                    {addressLines(order.recipient, countryName).map((line) => (
                      <span key={line} className='block'>
                        {line}
                      </span>
                    ))}
                  </address>
                ) : (
                  'Delivered'
                )}
              </dd>
              {order.giftNote ? (
                <>
                  <dt className='font-medium'>Gift note</dt>
                  <dd className='whitespace-pre-line'>{order.giftNote}</dd>
                </>
              ) : null}
              <dt className='font-medium'>Items</dt>
              <dd>{formatPence(order.itemsPence, order.currency)}</dd>
              <dt className='font-medium'>Postage</dt>
              <dd>{order.postagePence ? formatPence(order.postagePence, order.currency) : 'Free'}</dd>
              <dt className='font-medium'>Total</dt>
              <dd className='font-semibold'>{formatPence(order.totalPence, order.currency)}</dd>
              {order.paidAt ? (
                <>
                  <dt className='font-medium'>Ordered</dt>
                  <dd>{formatDay(order.paidAt)}</dd>
                </>
              ) : null}
              {order.shippedAt ? (
                <>
                  <dt className='font-medium'>Posted</dt>
                  <dd>{formatDay(order.shippedAt)}</dd>
                </>
              ) : null}
            </dl>
            <p className='text-sm'>
              {CLAIMS_WORDS}{' '}
              <Link to={CONTACT_PAGE_URL} className={LINK}>
                Send us a message
              </Link>
              , with {order.reference}.
            </p>
          </PaperCard>
        ) : null}
        <p className='grid gap-2 sm:grid-cols-2'>
          <Link to={SHOP_ORDERS_PAGE_URL} className={LINK}>
            All your orders
          </Link>
          <Link to={SHOP_PAGE_URL} className={LINK}>
            Back to the print shop
          </Link>
        </p>
      </AppPageShell>
    </>
  );
}

export default ShopOrderPage;
