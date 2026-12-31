// @vitest-environment node
// The print shop's words (src/utils/shop/shopWords.js)
import { describe, expect, it } from 'vitest';
import { CLAIMS_WORDS, LAYOUT_WORDS, PRODUCT_WORDS, TOO_ZOOMED, addressLines, itemName, qualityWords, statusWords } from '@/utils/shop/shopWords';
import { MUG_LAYOUTS, SHOP_PRODUCT_KEYS } from '@/utils/shop/shopProducts';

describe('the shop’s words', () => {
  it('has words for every product and mug layout', () => {
    expect(Object.keys(PRODUCT_WORDS).sort()).toEqual([...SHOP_PRODUCT_KEYS].sort());
    expect(Object.keys(LAYOUT_WORDS).sort()).toEqual([...MUG_LAYOUTS].sort());
  });

  it('warns of a soft or poor picture, and says nothing of a good one', () => {
    expect(qualityWords('soft')).toMatch(/soft up close/);
    expect(qualityWords('poor')).toMatch(/too few pixels/);
    expect(qualityWords('good')).toBe('');
    expect(TOO_ZOOMED).toMatch(/under 100 dots an inch/);
  });

  it('names an order’s product, size, frame and layout', () => {
    expect(itemName({ productKey: 'framed-poster', variantId: 11791 })).toBe('Framed poster, 30 × 40 cm, oak frame');
    expect(itemName({ productKey: 'mug', variantId: 4830, layout: 'twice' })).toBe('Mug, 15 oz, picture on both sides');
    expect(itemName({ productKey: 'poster', variantId: 1 })).toBe('A print');
  });

  it('says where an order has got to', () => {
    expect(statusWords('SHIPPED').label).toBe('Posted');
    expect(statusWords('DRAFT').label).toBe('Waiting for payment');
    // A bank debit's money on its way (docs/API.md "Late payments", 31 Dec 2026)
    expect(statusWords('PENDING')).toEqual({
      label: 'Payment on its way',
      text: 'Bank payments take a few days to clear. Once yours has, it goes to the printer and we’ll email you.',
    });
    expect(statusWords('SOMETHING NEW')).toBe(statusWords('PAID'));
    expect(CLAIMS_WORDS).toMatch(/within 60 days/);
  });

  it('writes an address on lines, leaving out what’s empty', () => {
    const countryName = (code) => ({ GB: 'United Kingdom' })[code] ?? code;
    expect(addressLines({ name: 'Gran', address1: '12 Harbour Row', address2: null, city: 'Whitby', stateCode: null, zip: 'YO21 1AA', countryCode: 'GB' }, countryName)).toEqual([
      'Gran',
      '12 Harbour Row',
      'Whitby YO21 1AA',
      'United Kingdom',
    ]);
    expect(addressLines({ name: 'Sam', address1: '1 Main St', city: 'Austin', stateCode: 'TX', zip: '78701', countryCode: 'US' })).toEqual(['Sam', '1 Main St', 'Austin TX 78701', 'US']);
    expect(addressLines(null)).toEqual([]);
  });
});
