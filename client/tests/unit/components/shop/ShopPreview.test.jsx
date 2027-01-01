// The print shop's preview (components/shop/ShopPreview.jsx): the blank product with no photo,
// the photo drawn on it, moved by the keys and zoomed with + and −.
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import ShopPreview from '@/components/shop/ShopPreview';
import { drawProductPreview, productPicture, seenPrint } from '@/utils/shop/shopDrawing';
import { SHOP_PICTURES } from '@/utils/shop/shopPictures';
import { shopProductFor } from '@/utils/shop/shopProducts';
import { FULL_CROP, MAX_ZOOM } from '@/utils/shop/shopRules';

vi.mock('@/utils/shop/shopDrawing', async (importOriginal) => ({
  ...(await importOriginal()),
  productPicture: vi.fn(),
  seenPrint: vi.fn(() => ({ width: 700, height: 1000 })),
  drawProductPreview: vi.fn(() => ({ x: 300, y: 430 })),
}));

const POSTER = shopProductFor('poster');
const VARIANT = POSTER.variants[0];
const PRINT_FILE = { ...VARIANT.printFile, dpi: 300 };
const SOURCE = { width: 1000, height: 1500 };

beforeEach(() => {
  vi.clearAllMocks();
  productPicture.mockResolvedValue({ width: 700, height: 1000 });
  vi.stubGlobal('requestAnimationFrame', (fn) => setTimeout(fn, 0));
  vi.stubGlobal('cancelAnimationFrame', (id) => clearTimeout(id));
  Object.defineProperty(HTMLCanvasElement.prototype, 'clientWidth', { configurable: true, get: () => 300 });
});
afterEach(() => vi.unstubAllGlobals());

const show = (props = {}) =>
  render(<ShopPreview source={SOURCE} product={POSTER} variant={VARIANT} printFile={PRINT_FILE} orientation='portrait' layout={null} crop={FULL_CROP} label='Your photo on the poster' {...props} />);

describe('ShopPreview', () => {
  it('shows the blank product until there’s a photo', () => {
    show({ source: null });
    const img = screen.getByAltText('Your photo on the poster');
    expect(img.getAttribute('src')).toBe(SHOP_PICTURES.poster.url);
    expect(productPicture).not.toHaveBeenCalled();
  });

  it('draws the photo on the product, as the print will be', async () => {
    show();
    await waitFor(() => expect(document.querySelector('[data-shop-preview]').getAttribute('data-shop-preview')).toBe('drawn'));
    expect(productPicture).toHaveBeenCalledWith(SHOP_PICTURES.poster.url);
    expect(seenPrint).toHaveBeenCalledWith(SOURCE, POSTER, PRINT_FILE, expect.objectContaining({ orientation: 'portrait', crop: FULL_CROP }));
    expect(drawProductPreview).toHaveBeenCalled();
    expect(screen.getByRole('img', { name: 'Your photo on the poster' })).toBeTruthy();
    expect(document.querySelector('[role="group"]')).toBeNull();
  });

  // 19 Dec 2026, the user's wish: the shop's cards "always matching", each product in a box of
  // one shape
  it('with `fill`, fills the box it’s in, whole and centred; without it, its own height', async () => {
    const { unmount } = show({ source: null, fill: true });
    const blank = screen.getByAltText('Your photo on the poster');
    expect(blank.className).toContain('absolute inset-0 h-full w-full object-contain');
    unmount();
    show({ fill: true });
    const canvas = document.querySelector('canvas[data-shop-preview]');
    expect(canvas.className).toContain('absolute inset-0 h-full w-full object-contain');
    expect(canvas.className).not.toContain('h-auto');
  });

  // 31 Dec 2026, the user: "can you remove the white squares behind the products in the shop adverts?"
  it('with `cutout`, draws on the photo with nothing round the product, on nothing', async () => {
    const { unmount } = show({ source: null, cutout: '/cutout-poster.webp' });
    expect(screen.getByAltText('Your photo on the poster').getAttribute('src')).toBe('/cutout-poster.webp');
    unmount();
    show({ cutout: '/cutout-poster.webp' });
    await waitFor(() => expect(document.querySelector('[data-shop-preview]').getAttribute('data-shop-preview')).toBe('drawn'));
    expect(productPicture).toHaveBeenCalledWith('/cutout-poster.webp');
    expect(drawProductPreview).toHaveBeenCalledWith(expect.anything(), expect.anything(), SHOP_PICTURES.poster, expect.anything(), { clear: true });
  });

  it('without one, draws on Printful\'s photo on the shop\'s paper', async () => {
    show();
    await waitFor(() => expect(drawProductPreview).toHaveBeenCalled());
    expect(drawProductPreview).toHaveBeenCalledWith(expect.anything(), expect.anything(), SHOP_PICTURES.poster, expect.anything(), { clear: false });
  });

  it('keeps its own height without `fill`', () => {
    show();
    const canvas = document.querySelector('canvas[data-shop-preview]');
    expect(canvas.className).toContain('h-auto w-full');
    expect(canvas.className).not.toContain('object-contain');
  });

  it('moves the photo with the arrow keys, inside the picture', async () => {
    const onCropChange = vi.fn();
    show({ onCropChange, crop: { x: 0.5, y: 0.5, zoom: 2 } });
    await waitFor(() => expect(document.querySelector('[data-shop-preview="drawn"]')).toBeTruthy());
    const group = screen.getByLabelText('Move your photo');
    fireEvent.keyDown(group, { key: 'ArrowLeft' });
    const moved = onCropChange.mock.calls[0][0];
    expect(moved.x).toBeLessThan(0.5);
    expect(moved.y).toBe(0.5);
    expect(moved.zoom).toBe(2);
    fireEvent.keyDown(group, { key: 'ArrowDown' });
    expect(onCropChange.mock.calls[1][0].y).toBeGreaterThan(0.5);
  });

  it('zooms with + and −, never past its limits', async () => {
    const onCropChange = vi.fn();
    show({ onCropChange, crop: { x: 0.5, y: 0.5, zoom: MAX_ZOOM } });
    const group = screen.getByLabelText('Move your photo');
    fireEvent.keyDown(group, { key: '+' });
    expect(onCropChange).toHaveBeenLastCalledWith({ x: 0.5, y: 0.5, zoom: MAX_ZOOM });
    fireEvent.keyDown(group, { key: '-' });
    expect(onCropChange).toHaveBeenLastCalledWith({ x: 0.5, y: 0.5, zoom: MAX_ZOOM - 0.25 });
  });
});
