// The scrapbook's books (24 Dec 2026, the user's wish; src/utils/scrapbookDesigns.js)
import { describe, expect, it } from 'vitest';
import { SCRAPBOOK_DESIGNS, isScrapbookDesign } from '../src/utils/scrapbookDesigns.js';

describe('isScrapbookDesign', () => {
  it('offers the four books', () => {
    expect(SCRAPBOOK_DESIGNS).toEqual(['COLLAGE', 'JOURNAL', 'NIGHT', 'KEEPSAKE']);
  });

  it('takes one of the books, or null for not chosen yet', () => {
    for (const design of [...SCRAPBOOK_DESIGNS, null]) expect(isScrapbookDesign(design)).toBe(true);
  });

  it('refuses anything else', () => {
    for (const bad of [undefined, '', 'collage', 'Journal', 'ATLAS', 'GOLD', 1, {}, []]) expect(isScrapbookDesign(bad), String(bad)).toBe(false);
  });
});
