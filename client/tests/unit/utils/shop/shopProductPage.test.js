// The print shop's product page words and rules (src/utils/shop/shopProductPage.js; 19 Dec 2026,
// the user's wish: "its missing all the good stuff a product page needs").
import { describe, expect, it } from 'vitest';
import { PRICE_NOTE, SHOP_PROMISES, SHOP_WIDTH, priceRows, productDetails, shopQuestions, sizesOf, sizesWords } from '@/utils/shop/shopProductPage';
import { SHOP_PRODUCTS, shopProductFor } from '@/utils/shop/shopProducts';
import { CLAIMS_WORDS } from '@/utils/shop/shopWords';
import { shopCatalogue } from '../../shopCatalogue.js';

const catalogued = (key) => shopCatalogue().products.find((p) => p.key === key);

describe('the shop product page’s words', () => {
  it('is as wide as the bucket list page’s cards', () => {
    expect(SHOP_WIDTH).toBe('max-w-[78rem]');
  });

  it('says what the price covers, and every order’s promises', () => {
    expect(PRICE_NOTE).toContain('For one');
    expect(PRICE_NOTE).toContain('before you pay');
    expect(SHOP_PROMISES.map((p) => p.key)).toEqual(['made', 'posted', 'private']);
  });

  it('counts each size once, a framed poster’s shared by its frames', () => {
    expect(sizesOf(shopProductFor('framed-poster'))).toHaveLength(5);
    expect(sizesWords(shopProductFor('poster'))).toBe('Six sizes, from 21 × 30 cm to 70 × 100 cm.');
    expect(sizesWords(shopProductFor('postcard'))).toBe('One size: 4″ × 6″.');
  });

  it('gives every product its details, starting with its sizes and ending with how a photo is checked', () => {
    for (const product of SHOP_PRODUCTS) {
      const details = productDetails(product);
      expect(details[0]).toBe(sizesWords(product));
      expect(details.length).toBeGreaterThan(2);
      expect(details.at(-1)).toContain('pixels');
      // No dashes in the site's words
      for (const line of details) expect(line).not.toMatch(/[–—]/);
    }
  });

  it('lays out the prices: a framed poster’s by frame, any other one a size', () => {
    const framed = priceRows(shopProductFor('framed-poster'), catalogued('framed-poster'));
    expect(framed.frames).toEqual(['black', 'white', 'oak']);
    expect(framed.rows).toHaveLength(5);
    for (const row of framed.rows) {
      expect(row.cells.map((cell) => cell.frame)).toEqual(['black', 'white', 'oak']);
      for (const cell of row.cells) expect(Number.isFinite(cell.pricePence)).toBe(true);
    }
    const mug = priceRows(shopProductFor('mug'), catalogued('mug'));
    expect(mug.frames).toEqual([]);
    expect(mug.rows.map((row) => row.size)).toEqual(['11 oz', '15 oz']);
    expect(mug.rows[0].cells).toHaveLength(1);
  });

  it('marks a size Printful doesn’t make with no price, and has no prices without the catalogue', () => {
    const catalogue = catalogued('poster');
    catalogue.variants = catalogue.variants.map((v) => (v.id === 8954 ? { ...v, available: false } : v));
    const rows = priceRows(shopProductFor('poster'), catalogue).rows;
    expect(rows.at(-1).cells[0].pricePence).toBeNull();
    expect(rows[0].cells[0].pricePence).toBeGreaterThan(0);
    expect(priceRows(shopProductFor('poster'), null).rows.every((row) => row.cells[0].pricePence === null)).toBe(true);
  });

  it('asks the questions people ask before ordering, each answered, the product named', () => {
    const questions = shopQuestions(shopProductFor('framed-poster'));
    expect(questions.map((q) => q.id)).toEqual(['postage', 'where', 'present', 'photos', 'albums', 'tracking', 'wrong']);
    expect(questions.find((q) => q.id === 'present').question).toBe('Can I send the framed poster straight to someone as a present?');
    expect(questions.find((q) => q.id === 'wrong').answer).toContain(CLAIMS_WORDS);
    for (const { question, answer } of questions) {
      expect(question).toMatch(/\?$/);
      expect(answer.length).toBeGreaterThan(40);
      expect(`${question} ${answer}`).not.toMatch(/[–—]/);
    }
  });
});
