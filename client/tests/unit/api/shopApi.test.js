import { beforeEach, describe, expect, it, vi } from 'vitest';
import client from '@/api/client';
import {
  getAdminShopOrders,
  getMyShopOrder,
  getMyShopOrders,
  getShopProducts,
  presignShopPrintFile,
  quoteShopOrder,
  refundAdminShopOrder,
  sendAdminShopOrder,
  startShopCheckout,
} from '@/api/shopApi';

vi.mock('@/api/client', async () => {
  const { makeFakeClient } = await import('./fakeClient.js');
  return { default: makeFakeClient(), apiHost: '' };
});

beforeEach(() => client.reset());

describe('shopApi', () => {
  it('reads the catalogue', async () => {
    client.answerWith({ products: [], currency: 'gbp', open: true });
    await expect(getShopProducts()).resolves.toEqual({ products: [], currency: 'gbp', open: true });
    expect(client.get).toHaveBeenCalledWith('/api/shop/products');
  });

  it('presigns a print file, prices an order and starts its Checkout', async () => {
    await presignShopPrintFile({ contentType: 'image/jpeg', bytes: 10 });
    expect(client.post).toHaveBeenCalledWith('/api/shop/print-file/presign', { contentType: 'image/jpeg', bytes: 10 });
    const order = { productKey: 'poster', variantId: 8947, quantity: 1, printFileKey: 'k', recipient: {} };
    await quoteShopOrder(order);
    expect(client.post).toHaveBeenCalledWith('/api/shop/quote', order);
    client.answerWith({ url: 'https://checkout.example.com', orderId: 'o1' });
    await expect(startShopCheckout({ ...order, giftNote: 'Hi' })).resolves.toMatchObject({ orderId: 'o1' });
    expect(client.post).toHaveBeenCalledWith('/api/shop/checkout', { ...order, giftNote: 'Hi' });
  });

  it('reads your orders and one by its id, encoded', async () => {
    await getMyShopOrders();
    expect(client.get).toHaveBeenCalledWith('/api/shop/orders');
    await getMyShopOrder('a b/c');
    expect(client.get).toHaveBeenCalledWith('/api/shop/orders/a%20b%2Fc');
  });

  it('lists the admins’ orders, by status when asked', async () => {
    await getAdminShopOrders();
    expect(client.get).toHaveBeenCalledWith('/api/users/admin/shop-orders', true, { params: {} });
    await getAdminShopOrders('PAID');
    expect(client.get).toHaveBeenCalledWith('/api/users/admin/shop-orders', true, { params: { status: 'PAID' } });
  });

  it('sends an order to the printer and refunds one', async () => {
    await sendAdminShopOrder('o/1');
    expect(client.post).toHaveBeenCalledWith('/api/users/admin/shop-orders/o%2F1/send');
    await refundAdminShopOrder('o1');
    expect(client.post).toHaveBeenCalledWith('/api/users/admin/shop-orders/o1/refund');
  });
});
