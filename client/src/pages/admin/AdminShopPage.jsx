import React, { useCallback, useEffect, useState } from 'react';
// Api
import { getAdminShopOrders } from '@/api/shopApi';
// Constants
import { ADMIN_SHOP_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import AdminShopOrderItem from '@/components/admin/shop/AdminShopOrderItem';
// Utils
import { statusWords } from '@/utils/shop/shopWords';

// The filters: every order paid or after (no drafts), then each status
const FILTERS = [null, 'PAID', 'SENT', 'SHIPPED', 'FAILED', 'CANCELLED', 'REFUNDED', 'DRAFT'];
const filterLabel = (status) => (status ? statusWords(status).label : 'All paid');
const filterCount = (counts, status) =>
  status ? (counts[status] ?? 0) : Object.entries(counts).reduce((sum, [key, n]) => (key === 'DRAFT' ? sum : sum + n), 0);

/**
 * The print shop's orders (ADMIN or DEVELOPER; docs/API.md "The print shop"): the newest 200, by
 * status, each with its buyer, address, money and Printful's side; a paid order sent to Printful
 * again, or any refunded.
 */
function AdminShopPage() {
  const pageHelmet = helmetData[ADMIN_SHOP_PAGE_URL];
  const [status, setStatus] = useState(null);
  const [state, setState] = useState({ orders: null, counts: {}, open: true, error: '' });

  const load = useCallback(async () => {
    setState((was) => ({ ...was, orders: null, error: '' }));
    try {
      const page = await getAdminShopOrders(status);
      setState({ orders: page.orders || [], counts: page.counts || {}, open: page.open !== false, error: '' });
    } catch (err) {
      setState((was) => ({ ...was, orders: [], error: err.friendlyMessage || 'The orders couldn’t be loaded.' }));
    }
  }, [status]);

  useEffect(() => {
    load();
  }, [load]);

  const changed = (order) => setState((was) => ({ ...was, orders: (was.orders || []).map((o) => (o.id === order.id ? order : o)) }));

  return (
    <>
      <HelmetItem
        PageName={pageHelmet.pageName}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        additionalMeta={pageHelmet.additionalMeta || []}
        structuredData={pageHelmet.structuredData || []}
        canonicalPath={ADMIN_SHOP_PAGE_URL}
      />
      <AppPageShell width='max-w-6xl' mainProps={{ 'aria-labelledby': 'admin-shop-page-heading' }}>
        <PageTitleCard page='Head office' title='Print shop orders' headingId='admin-shop-page-heading' subtitle='Paid orders, newest first: what Printful is doing with each, and what it left us.' />
        {!state.open ? (
          <p role='status' className='ticket-edge bg-paper-cream px-6 py-4' data-admin-shop-closed=''>
            The shop is closed: set PRINTFUL_API_KEY and PRINTFUL_STORE_ID, with payments on, to take orders.
          </p>
        ) : null}
        <PaperCard
          title='Orders'
          titleId='admin-shop-orders-heading'
          action={
            <Button small quiet onClick={load} ariaLabel='Reload the orders'>
              Reload
            </Button>
          }
        >
          <fieldset className='grid gap-2'>
            <legend className='text-sm font-medium'>Show</legend>
            <div className='grid grid-row-wrap gap-2 pt-2'>
              {FILTERS.map((filter) => (
                <button
                  key={filter ?? 'ALL'}
                  type='button'
                  aria-pressed={status === filter}
                  onClick={() => setStatus(filter)}
                  className={`btn-paper text-sm [--btn-leading:1.25rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.25rem] [--btn-size:1rem] ${status === filter ? 'border-poster-red-deep text-poster-red-deep' : ''}`}
                  data-admin-shop-filter={filter ?? 'ALL'}
                >
                  {filterLabel(filter)} ({filterCount(state.counts, filter)})
                </button>
              ))}
            </div>
          </fieldset>
          <section className='grid gap-4' aria-label='List of orders' aria-busy={state.orders === null ? 'true' : 'false'}>
            {state.error ? (
              <p className='text-center text-status-critical' role='alert'>
                {state.error}
              </p>
            ) : state.orders === null ? (
              <div className='grid place-items-center py-4'>
                <LoadingSpinner lg />
              </div>
            ) : state.orders.length === 0 ? (
              <p className='text-center'>No orders here.</p>
            ) : (
              <ul className='grid gap-3 lg:grid-cols-2'>
                {state.orders.map((order) => (
                  <AdminShopOrderItem key={order.id} order={order} onChanged={changed} />
                ))}
              </ul>
            )}
          </section>
        </PaperCard>
      </AppPageShell>
    </>
  );
}

export default AdminShopPage;
