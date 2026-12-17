// The print shop's orders for the admins (src/pages/admin/AdminShopPage.jsx): by status, each
// with its buyer, money and Printful's side; a paid one sent again, any refunded after asking.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import AdminShopPage from '@/pages/admin/AdminShopPage';
import { getAdminShopOrders, refundAdminShopOrder, sendAdminShopOrder } from '@/api/shopApi';
import { ADMIN_SHOP_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';

vi.mock('@/api/shopApi', () => ({ getAdminShopOrders: vi.fn(), sendAdminShopOrder: vi.fn(), refundAdminShopOrder: vi.fn() }));

const order = (id, status, extra = {}) => ({
  id,
  reference: `SO-${id.toUpperCase().padEnd(8, '0')}`,
  status,
  name: 'Poster, 21 × 30 cm',
  quantity: 1,
  recipient: { name: 'Gran', address1: '12 Harbour Row', city: 'Whitby', countryCode: 'GB', zip: 'YO21 1AA', phone: '01947 600000' },
  giftNote: null,
  currency: 'gbp',
  totalPence: 2516,
  costPence: 1240,
  profitPence: 1172,
  buyer: { id: 'user-1', name: 'Charlie Reid', email: 'test@myplanetview.local' },
  printfulOrderId: null,
  printfulStatus: null,
  sendAttempts: 0,
  lastError: null,
  hasPrintFile: true,
  paidAt: '2026-12-10T10:00:00.000Z',
  shippedAt: null,
  ...extra,
});
const PAID = order('paid1', 'PAID', { sendAttempts: 2, lastError: 'Printful: invalid address' });
const POSTED = order('post1', 'SHIPPED', { printfulOrderId: '91002345', printfulStatus: 'fulfilled', trackingNumber: 'JD0146', carrier: 'Royal Mail' });

const open = () => renderPage(<AdminShopPage />, { path: ADMIN_SHOP_PAGE_URL, auth: signedIn({ role: 'ADMIN' }) });
const item = (id) => document.querySelector(`[data-admin-shop-order="${id}"]`);

beforeEach(() => {
  vi.clearAllMocks();
  getAdminShopOrders.mockResolvedValue({ orders: [PAID, POSTED], counts: { PAID: 1, SHIPPED: 1, DRAFT: 4 }, open: true });
});

describe('AdminShopPage', () => {
  it('has one main and one h1, and every paid order with its money and Printful’s side', async () => {
    open();
    await waitFor(() => expect(item('paid1')).toBeTruthy());
    expect(onlyMain().count).toBe(1);
    expect(headings()).toEqual(['Print shop orders']);
    expect(getAdminShopOrders).toHaveBeenCalledWith(null);
    expect(document.querySelector('[data-admin-shop-filter="ALL"]').textContent).toBe('All paid (2)');
    expect(document.querySelector('[data-admin-shop-filter="DRAFT"]').textContent).toBe('Waiting for payment (4)');
    const paid = item('paid1');
    expect(paid.textContent).toContain('Charlie Reid <test@myplanetview.local>');
    expect(paid.textContent).toContain('Gran, 12 Harbour Row, Whitby YO21 1AA, United Kingdom');
    expect(paid.textContent).toContain('£25.16');
    expect(paid.textContent).toContain('£11.72');
    expect(paid.textContent).toContain('Printful: invalid address');
    expect(item('post1').textContent).toContain('Posted · Printful: fulfilled');
    expect(item('post1').textContent).toContain('Royal Mail JD0146');
    expect(screen.getAllByText('Send to Printful')).toHaveLength(1);
    expect(document.querySelector('[data-admin-shop-closed]')).toBeNull();
  });

  it('shows one status when asked', async () => {
    open();
    await waitFor(() => expect(item('paid1')).toBeTruthy());
    fireEvent.click(document.querySelector('[data-admin-shop-filter="SHIPPED"]'));
    await waitFor(() => expect(getAdminShopOrders).toHaveBeenLastCalledWith('SHIPPED'));
    expect(document.querySelector('[data-admin-shop-filter="SHIPPED"]').getAttribute('aria-pressed')).toBe('true');
  });

  // 17 Dec 2026, the user's report from a phone: the eight buttons squeezed into one row were
  // circles with their words spilling out; a phone has the site's dropdown
  it('on a phone, picks the status from a dropdown, “All paid” first', async () => {
    open();
    await waitFor(() => expect(item('paid1')).toBeTruthy());
    const select = screen.getByLabelText('Show');
    expect(select.closest('.sm\\:hidden')).not.toBeNull();
    expect(select.value).toBe('ALL');
    expect(select.options[0].textContent).toBe('All paid (2)');
    fireEvent.change(select, { target: { value: 'REFUNDED' } });
    await waitFor(() => expect(getAdminShopOrders).toHaveBeenLastCalledWith('REFUNDED'));
    fireEvent.change(select, { target: { value: 'ALL' } });
    await waitFor(() => expect(getAdminShopOrders).toHaveBeenLastCalledWith(null));
  });

  it('sends a paid order to Printful again', async () => {
    sendAdminShopOrder.mockResolvedValue({ order: { ...PAID, status: 'SENT', sendAttempts: 3, lastError: null }, sent: true, error: null });
    open();
    await waitFor(() => expect(item('paid1')).toBeTruthy());
    fireEvent.click(screen.getByText('Send to Printful'));
    expect(await screen.findByText('Sent to Printful.')).toBeTruthy();
    expect(sendAdminShopOrder).toHaveBeenCalledWith('paid1');
    expect(item('paid1').getAttribute('data-shop-status')).toBe('SENT');
  });

  it('refunds an order only once asked twice', async () => {
    refundAdminShopOrder.mockResolvedValue({ order: { ...POSTED, status: 'REFUNDED' }, printfulStopped: false, printfulNote: 'It had been posted already.' });
    open();
    await waitFor(() => expect(item('post1')).toBeTruthy());
    fireEvent.click(item('post1').querySelector('button'));
    expect(screen.getByText(/Refund £25.16 to Charlie Reid\?/)).toBeTruthy();
    fireEvent.click(screen.getByText('Keep it'));
    expect(refundAdminShopOrder).not.toHaveBeenCalled();
    fireEvent.click(item('post1').querySelector('button'));
    fireEvent.click(screen.getByText('Yes, refund it'));
    expect(await screen.findByText('Refunded. It had been posted already.')).toBeTruthy();
    expect(refundAdminShopOrder).toHaveBeenCalledWith('post1');
    expect(item('post1').getAttribute('data-shop-status')).toBe('REFUNDED');
  });

  it('says the shop is closed until Printful is set up', async () => {
    getAdminShopOrders.mockResolvedValue({ orders: [], counts: {}, open: false });
    open();
    expect(await screen.findByText(/set PRINTFUL_API_KEY and PRINTFUL_STORE_ID/)).toBeTruthy();
    expect(screen.getByText('No orders here.')).toBeTruthy();
  });
});
