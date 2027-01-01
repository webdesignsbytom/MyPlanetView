import React, { useCallback, useEffect, useState } from 'react';
// Api
import { getAdminShopOrders } from '@/api/shopApi';
// Constants
import { ADMIN_SHOP_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
// Icons
import { FaBoxOpen } from 'react-icons/fa';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import PageNote from '@/components/common/PageNote';
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import AdminShopOrderItem from '@/components/admin/shop/AdminShopOrderItem';
import AdminStatusFilter from '@/components/admin/AdminStatusFilter';
// Utils
import { statusWords } from '@/utils/shop/shopWords';

// The filters: every order paid or after (no drafts), then each status
const FILTERS = [null, 'PAID', 'SENT', 'SHIPPED', 'FAILED', 'CANCELLED', 'REFUNDED', 'DRAFT'];
const filterLabel = (status) => (status ? statusWords(status).label : 'All paid');
const filterCount = (counts, status) =>
  status ? (counts[status] ?? 0) : Object.entries(counts).reduce((sum, [key, n]) => (key === 'DRAFT' ? sum : sum + n), 0);
// The filter's choices by id, "ALL" for every order paid or after
const filterChoices = (counts) => FILTERS.map((status) => ({ id: status ?? 'ALL', label: filterLabel(status), count: filterCount(counts, status) }));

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
          <PageNote role='status' data-admin-shop-closed=''>
            The shop is closed: set PRINTFUL_API_KEY and PRINTFUL_STORE_ID, with payments on, to take orders.
          </PageNote>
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
          <AdminStatusFilter
            id='admin-shop-status'
            choices={filterChoices(state.counts)}
            value={status ?? 'ALL'}
            onChange={(id) => setStatus(id === 'ALL' ? null : id)}
            mark='admin-shop-filter'
          />
          <section className='grid gap-4' aria-label='List of orders' aria-busy={state.orders === null ? 'true' : 'false'}>
            {state.error ? (
              <p className='text-center text-status-critical' role='alert'>
                {state.error}
              </p>
            ) : state.orders === null ? (
              <PanelEmptyState busy shape='card' icon={<FaBoxOpen />} title='Loading the orders…' />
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
