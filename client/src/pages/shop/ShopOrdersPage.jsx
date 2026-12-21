import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
// Api
import { getMyShopOrders } from '@/api/shopApi';
// Constants
import { SHOP_ORDERS_PAGE_URL, SHOP_PAGE_URL } from '@/utils/constants/routes';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import PaperCard from '@/components/common/PaperCard';
import InlineAlert from '@/components/common/InlineAlert';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import ShopOrderItem from '@/components/shop/ShopOrderItem';
// Utils
import { CLAIMS_WORDS } from '@/utils/shop/shopWords';

/** Your print shop orders (docs/API.md "The print shop"; signed in), newest first */
function ShopOrdersPage() {
  const [state, setState] = useState({ loaded: false, orders: [], error: '' });

  useEffect(() => {
    let live = true;
    getMyShopOrders()
      .then(({ orders = [] }) => live && setState({ loaded: true, orders, error: '' }))
      .catch((err) => live && setState({ loaded: true, orders: [], error: err.friendlyMessage || 'Your orders couldn’t be loaded.' }));
    return () => {
      live = false;
    };
  }, []);

  return (
    <>
      <AppPageHead route={SHOP_ORDERS_PAGE_URL} />
      <AppPageShell width='max-w-3xl' mainProps={{ 'aria-labelledby': 'shop-orders-heading' }}>
        <PageTitleCard page='Print shop' title='Your orders' headingId='shop-orders-heading' />
        <InlineAlert>{state.error}</InlineAlert>
        {!state.loaded ? (
          <div className='grid place-items-center py-10' role='status'>
            <LoadingSpinner md />
            <span className='sr-only'>Loading your orders…</span>
          </div>
        ) : (
          <PaperCard strip title='Orders' titleId='shop-orders-list-title'>
            {state.orders.length ? (
              <ul className='grid divide-y divide-dashed divide-atlas-gold-muted/50' aria-labelledby='shop-orders-list-title' data-shop-orders=''>
                {state.orders.map((order) => (
                  <ShopOrderItem key={order.id} order={order} />
                ))}
              </ul>
            ) : (
              <p data-shop-orders-empty=''>Nothing ordered yet.</p>
            )}
            <p className='text-sm'>{CLAIMS_WORDS}</p>
            <p>
              <Link to={SHOP_PAGE_URL} className='text-colour6 underline underline-offset-2 hover:brightness-75'>
                Back to the print shop
              </Link>
            </p>
          </PaperCard>
        )}
      </AppPageShell>
    </>
  );
}

export default ShopOrdersPage;
