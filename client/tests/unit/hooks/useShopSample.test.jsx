import { existsSync } from 'node:fs';
import { renderHook, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';

const productPicture = vi.fn();
vi.mock('@/utils/shop/shopDrawing', () => ({ productPicture: (...args) => productPicture(...args) }));

import useShopSample from '@/hooks/useShopSample';

// From the client folder, as the files sit in the repo
const has = (rel) => existsSync(new URL(`../../../${rel}`, import.meta.url));

// 26 Dec 2026, the user's wish: the products wear the Louvre's fountain (CC0), and the old home
// pictures and the tools that made them are gone
describe('useShopSample', () => {
  beforeEach(() => productPicture.mockReset());

  it('loads the Louvre picture once and hands it back', async () => {
    const image = { width: 1600, height: 1038 };
    productPicture.mockResolvedValue(image);
    const { result } = renderHook(() => useShopSample());
    expect(result.current).toBeNull();
    await waitFor(() => expect(result.current).toBe(image));
    expect(productPicture).toHaveBeenCalledTimes(1);
    expect(productPicture.mock.calls[0][0]).toMatch(/louvre-sample/);
  });

  it('stays empty if the picture can’t load', async () => {
    let fail;
    productPicture.mockReturnValue(new Promise((_resolve, reject) => (fail = reject)));
    const { result } = renderHook(() => useShopSample());
    fail(new Error('no picture'));
    await waitFor(() => expect(productPicture).toHaveBeenCalledTimes(1));
    expect(result.current).toBeNull();
  });

  it('keeps its picture in the repo, and none of the old home pictures or their tools', () => {
    expect(has('src/assets/shop/louvre-sample.webp')).toBe(true);
    for (const file of [
      'src/assets/home/hero-1683.webp',
      'src/assets/home/hero-1683.avif',
      'src/assets/images/pages/home',
      '../images/src/tools/home-hero.mjs',
      '../images/src/tools/home-backgrounds.mjs',
    ]) {
      expect(has(file), file).toBe(false);
    }
  });
});
