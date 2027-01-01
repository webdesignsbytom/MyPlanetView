import { existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { renderHook, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';

// The spy returns what the drawing gives, or an Error for a picture that fails to load (the
// wrapper makes the promise, so the spy never holds a rejected one)
const productPicture = vi.fn();
vi.mock('@/utils/shop/shopDrawing', () => ({
  productPicture: (...args) => {
    const out = productPicture(...args);
    return out instanceof Error ? Promise.reject(out) : Promise.resolve(out);
  },
}));

import useShopSample from '@/hooks/useShopSample';

// From the client folder, as the files sit in the repo (a plain path: jsdom's URL isn't Node's)
const CLIENT = join(dirname(fileURLToPath(import.meta.url)), '../../..');
const has = (rel) => existsSync(join(CLIENT, rel));

// 26 Dec 2026, the user's wish: the products wear a picture of the map page, and the old home
// pictures, the photo before the map and the tools that made them are gone
describe('useShopSample', () => {
  beforeEach(() => productPicture.mockReset());

  it('loads the map page’s picture once and hands it back', async () => {
    const image = { width: 1600, height: 817 };
    productPicture.mockReturnValue(image);
    const { result } = renderHook(() => useShopSample());
    expect(result.current).toBeNull();
    await waitFor(() => expect(result.current).toBe(image));
    expect(productPicture).toHaveBeenCalledTimes(1);
    expect(productPicture.mock.calls[0][0]).toMatch(/map-sample/);
  });

  it('stays empty if the picture can’t load', async () => {
    productPicture.mockReturnValue(new Error('no picture'));
    const { result } = renderHook(() => useShopSample());
    await waitFor(() => expect(productPicture).toHaveBeenCalledTimes(1));
    expect(result.current).toBeNull();
  });

  it('keeps its picture in the repo, and none of the old home pictures or their tools', () => {
    expect(has('src/assets/shop/map-sample.webp')).toBe(true);
    for (const file of [
      'src/assets/shop/louvre-sample.webp',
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
