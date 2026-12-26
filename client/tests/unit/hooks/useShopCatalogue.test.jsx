// The print shop's catalogue (hooks/useShopCatalogue.js): asked once a visit, shared, and
// asked again after a failure.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import useShopCatalogue, { catalogueProduct, catalogueVariant, forgetShopCatalogue, loadShopCatalogue } from '@/hooks/useShopCatalogue';
import { getShopProducts } from '@/api/shopApi';
import { pickCurrency } from '@/utils/plans/currency';

vi.mock('@/api/shopApi', () => ({ getShopProducts: vi.fn() }));

const CATALOGUE = { products: [{ key: 'poster', variants: [{ id: 8947, pricePence: 1299 }] }], currency: 'gbp', open: true };

beforeEach(() => {
  forgetShopCatalogue();
  getShopProducts.mockReset();
});
afterEach(() => {
  forgetShopCatalogue();
  // The unit tests start with pounds picked (tests/unit/setup.js)
  pickCurrency('GBP');
});

describe('useShopCatalogue', () => {
  it('asks once, however many pages want it', async () => {
    getShopProducts.mockResolvedValue(CATALOGUE);
    const first = renderHook(() => useShopCatalogue());
    const second = renderHook(() => useShopCatalogue());
    await waitFor(() => expect(first.result.current.loaded).toBe(true));
    await waitFor(() => expect(second.result.current.loaded).toBe(true));
    expect(first.result.current).toEqual({ catalogue: CATALOGUE, error: '', loaded: true });
    expect(getShopProducts).toHaveBeenCalledTimes(1);
  });

  it('says why it failed, and asks again next time', async () => {
    getShopProducts.mockRejectedValueOnce(Object.assign(new Error('x'), { friendlyMessage: 'No response from the server.' }));
    const { result } = renderHook(() => useShopCatalogue());
    await waitFor(() => expect(result.current.loaded).toBe(true));
    expect(result.current).toEqual({ catalogue: null, error: 'No response from the server.', loaded: true });
    getShopProducts.mockResolvedValueOnce(CATALOGUE);
    await expect(loadShopCatalogue()).resolves.toEqual(CATALOGUE);
    expect(getShopProducts).toHaveBeenCalledTimes(2);
  });

  it('gives each print file its front once, so every page shares the same catalogue', async () => {
    getShopProducts.mockResolvedValue({
      products: [{ key: 'canvas', variants: [{ id: 19293, pricePence: 2999, available: true, printFile: { width: 3900, height: 3300, dpi: 300 } }] }],
      currency: 'gbp',
      open: true,
    });
    const first = await loadShopCatalogue();
    expect(first.products[0].variants[0].printFile.face).toEqual({ x: 450, y: 450, width: 3000, height: 2400 });
    expect(await loadShopCatalogue()).toBe(first);
  });

  // HISTORY.md job 5: its prices are the visitor's currency's
  it('asks again for another account or another currency picked', async () => {
    getShopProducts.mockResolvedValue(CATALOGUE);
    await loadShopCatalogue();
    await loadShopCatalogue({ userId: null });
    expect(getShopProducts).toHaveBeenCalledTimes(1);
    await loadShopCatalogue({ userId: 'u1' });
    expect(getShopProducts).toHaveBeenCalledTimes(2);
    pickCurrency('USD');
    await loadShopCatalogue({ userId: 'u1' });
    expect(getShopProducts).toHaveBeenCalledTimes(3);
    const { result, rerender } = renderHook(({ userId }) => useShopCatalogue(userId), { initialProps: { userId: 'u1' } });
    await waitFor(() => expect(result.current.loaded).toBe(true));
    expect(getShopProducts).toHaveBeenCalledTimes(3);
    rerender({ userId: 'u2' });
    await waitFor(() => expect(getShopProducts).toHaveBeenCalledTimes(4));
  });

  it('finds a product and a variant in it', () => {
    expect(catalogueProduct(CATALOGUE, 'poster')).toBe(CATALOGUE.products[0]);
    expect(catalogueVariant(CATALOGUE, 'poster', 8947)).toEqual({ id: 8947, pricePence: 1299 });
    expect(catalogueVariant(CATALOGUE, 'mug', 1320)).toBeNull();
    expect(catalogueProduct(null, 'poster')).toBeNull();
  });
});
