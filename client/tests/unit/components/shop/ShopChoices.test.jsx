// A product's choices (components/shop/ShopChoices.jsx): sizes with their prices and, with a
// photo, how sharp each prints, one too small for the photo not offered; a framed poster's
// frame; a mug's layout; which way round.
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import ShopChoices from '@/components/shop/ShopChoices';
import { shopCatalogue } from '../../shopCatalogue.js';
import { FULL_CROP } from '@/utils/shop/shopRules';
import { shopProductFor } from '@/utils/shop/shopProducts';

const catalogue = shopCatalogue();
const pricedOf = (key) => catalogue.products.find((p) => p.key === key);
const choice = (extra) => ({ variantId: 8947, frame: null, layout: null, orientation: 'portrait', crop: FULL_CROP, ...extra });
const show = (key, extra = {}, picture = null) => {
  const onChange = vi.fn();
  render(<ShopChoices product={shopProductFor(key)} catalogueProduct={pricedOf(key)} picture={picture} choice={choice(extra)} onChange={onChange} currency='gbp' />);
  return onChange;
};
const size = (id) => document.querySelector(`[data-shop-size="${id}"]`);

describe('ShopChoices', () => {
  it('lists a poster’s sizes with their prices, the chosen one ticked', () => {
    show('poster');
    const sizes = [...document.querySelectorAll('[data-shop-size]')];
    expect(sizes).toHaveLength(6);
    expect(size(8947).textContent).toMatch(/21 × 30 cm.*£\d+\.99/);
    expect(size(8947).querySelector('input').checked).toBe(true);
    expect(size(8947).getAttribute('data-shop-quality')).toBe('unknown');
    expect(document.querySelectorAll('[data-shop-orientation]')).toHaveLength(2);
  });

  it('says how sharp each size prints, and offers none the photo is too small for', () => {
    show('poster', {}, { width: 1200, height: 1600 });
    expect(size(8947).getAttribute('data-shop-quality')).toBe('soft');
    expect(size(8947).textContent).toContain('may look a little soft');
    const a1 = size(19515);
    expect(a1.getAttribute('data-shop-quality')).toBe('poor');
    expect(a1.querySelector('input').disabled).toBe(true);
    expect(a1.textContent).toContain('too few pixels');
  });

  it('tells its parent the size chosen', () => {
    const onChange = show('poster', {}, { width: 6000, height: 9000 });
    fireEvent.click(size(19515).querySelector('input'));
    expect(onChange).toHaveBeenCalledWith({ variantId: 19515 });
  });

  it('shows a framed poster’s sizes in the chosen frame, and keeps the size when the frame changes', () => {
    const onChange = show('framed-poster', { variantId: 9357, frame: 'black' });
    expect(document.querySelectorAll('[data-shop-size]')).toHaveLength(5);
    fireEvent.click(document.querySelector('[data-shop-frame="oak"] input'));
    expect(onChange).toHaveBeenCalledWith({ frame: 'oak', variantId: 11791 });
  });

  it('never offers a size Printful no longer makes, nor its price', () => {
    const framed = pricedOf('framed-poster');
    const gone = { ...framed, variants: framed.variants.map((v) => (v.id === 19653 ? { ...v, pricePence: null, available: false } : v)) };
    render(<ShopChoices product={shopProductFor('framed-poster')} catalogueProduct={gone} picture={null} choice={choice({ variantId: 11790, frame: 'oak' })} onChange={vi.fn()} currency='gbp' />);
    const a2 = size(19653);
    expect(a2.querySelector('input').disabled).toBe(true);
    expect(a2.getAttribute('data-shop-quality')).toBe('unavailable');
    expect(a2.textContent).toContain('Not available just now.');
    expect(a2.textContent).not.toMatch(/£/);
    expect(size(11790).querySelector('input').disabled).toBe(false);
  });

  it('offers a mug’s two layouts, and never turns it', () => {
    const onChange = show('mug', { variantId: 1320, layout: 'wrap' });
    expect(screen.getByText('All the way round')).toBeTruthy();
    expect(document.querySelectorAll('[data-shop-orientation]')).toHaveLength(0);
    fireEvent.click(document.querySelector('[data-shop-layout="twice"] input'));
    expect(onChange).toHaveBeenCalledWith({ layout: 'twice' });
  });

  it('never turns a square canvas', () => {
    show('canvas', { variantId: 823 });
    expect(document.querySelectorAll('[data-shop-orientation]')).toHaveLength(0);
  });
});
