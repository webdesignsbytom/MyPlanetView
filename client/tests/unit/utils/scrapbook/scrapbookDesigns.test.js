// The scrapbook's four books, each with its cover and its page in one style, the pages turning
// between its arrangements (src/utils/scrapbook/scrapbookDesigns.js; 24 Dec 2026, the user's wish:
// "4 cover designs and 4 page designs and then have the page designs have different arrangements").
// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { DEFAULT_SCRAPBOOK_DESIGN, SCRAPBOOK_DESIGNS, pageArrangements, scrapbookDesign } from '@/utils/scrapbook/scrapbookDesigns';
import { SCRAPBOOK_PAPERS } from '@/utils/scrapbook/scrapbook';
import { SCRAPBOOK_DESIGNS as SERVER_DESIGNS } from '../../../../../server/src/utils/scrapbookDesigns.js';

describe('SCRAPBOOK_DESIGNS', () => {
  it('are four books, each with its own id and value, and fixed', () => {
    expect(SCRAPBOOK_DESIGNS).toHaveLength(4);
    expect(new Set(SCRAPBOOK_DESIGNS.map((design) => design.id)).size).toBe(4);
    expect(new Set(SCRAPBOOK_DESIGNS.map((design) => design.value)).size).toBe(4);
    expect(SCRAPBOOK_DESIGNS.map((design) => design.id)).toEqual(['collage', 'journal', 'night', 'keepsake']);
    expect(Object.isFrozen(SCRAPBOOK_DESIGNS)).toBe(true);
  });

  it('are the server’s list of a map’s scrapbook designs, in the same order', () => {
    expect(SCRAPBOOK_DESIGNS.map((design) => design.value)).toEqual([...SERVER_DESIGNS]);
  });

  it('each have a card the pages know, a look for the photos, words and two washi tapes', () => {
    for (const design of SCRAPBOOK_DESIGNS) {
      expect(SCRAPBOOK_PAPERS, design.id).toContain(design.paper);
      expect(SCRAPBOOK_PAPERS, design.id).toContain(design.look);
      expect(design.name, design.id).toBeTruthy();
      expect(design.about, design.id).toBeTruthy();
      expect(design.notesHeading, design.id).toBeTruthy();
      expect(design.tapes, design.id).toHaveLength(2);
      for (const tape of design.tapes) expect(tape).toEqual({ tone: expect.any(String), pattern: expect.any(String) });
    }
    // Every card is some book's
    expect(new Set(SCRAPBOOK_DESIGNS.map((design) => design.paper))).toEqual(new Set(SCRAPBOOK_PAPERS));
  });

  it('puts "Postcards from" on the rose collage’s ribbon only', () => {
    expect(SCRAPBOOK_DESIGNS.filter((design) => design.ribbon).map((design) => [design.id, design.ribbon])).toEqual([['collage', 'Postcards from']]);
  });
});

describe('scrapbookDesign', () => {
  it('finds a book by its id or by the map’s value', () => {
    for (const design of SCRAPBOOK_DESIGNS) {
      expect(scrapbookDesign(design.id)).toBe(design);
      expect(scrapbookDesign(design.value)).toBe(design);
    }
  });

  it('is the rose collage till one is chosen, or for one it doesn’t know', () => {
    expect(DEFAULT_SCRAPBOOK_DESIGN).toBe('collage');
    for (const unknown of [null, undefined, '', 'nope', 'Collage']) expect(scrapbookDesign(unknown).id, String(unknown)).toBe('collage');
  });
});

describe('pageArrangements', () => {
  it('alternates, the design’s own way round first, so no page is laid out as the one before it', () => {
    expect(pageArrangements(5)).toEqual([false, true, false, true, false]);
    expect(pageArrangements(1)).toEqual([false]);
    expect(pageArrangements(0)).toEqual([]);
    const many = pageArrangements(40);
    expect(many).toHaveLength(40);
    for (let i = 1; i < many.length; i += 1) expect(many[i]).not.toBe(many[i - 1]);
  });
});
