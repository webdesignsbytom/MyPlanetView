// The scrapbook page's scrapbook (src/utils/scrapbook/scrapbook.js; 15 Dec 2026, the user's wishes:
// "fine quality card pages", "random art work, stuck in images"): each page's card and what's
// drawn and stuck on it, picked from its landmark's id.
// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { TAPE_PATTERNS, TAPE_TONES, SCRAPBOOK_PAPERS, artTilt, scrapArt, scrapbookPapers } from '@/utils/scrapbook/scrapbook';
import { DOODLE_NAMES } from '@/components/scrapbook/art/doodleArt';

const many = Array.from({ length: 80 }, (_, i) => ({ landmarkId: `landmark-${i}` }));

describe('a sight’s card', () => {
  it('is one of the four, never the same as the page above, and the same every visit', () => {
    const papers = scrapbookPapers(many);
    expect(papers).toHaveLength(80);
    for (const { paper, flip } of papers) {
      expect(SCRAPBOOK_PAPERS).toContain(paper);
      expect(typeof flip).toBe('boolean');
    }
    for (let i = 1; i < papers.length; i += 1) expect(papers[i].paper).not.toBe(papers[i - 1].paper);
    expect(scrapbookPapers(many)).toEqual(papers);
  });

  it('comes in every card, each both ways round', () => {
    const papers = scrapbookPapers(many);
    expect(new Set(papers.map((p) => p.paper))).toEqual(new Set(SCRAPBOOK_PAPERS));
    expect(new Set(papers.map((p) => `${p.paper}-${p.flip}`)).size).toBe(8);
  });

  it('stays the same for a landmark wherever the page above lets it', () => {
    // The first page has nothing above it, so its card is its own
    const alone = scrapbookPapers([{ landmarkId: 'eiffel' }])[0];
    expect(scrapbookPapers([{ landmarkId: 'eiffel' }, { landmarkId: 'colosseum' }])[0]).toEqual(alone);
    expect(scrapbookPapers([])).toEqual([]);
  });
});

describe('what’s drawn and stuck on a card', () => {
  it('is doodles the pen can draw, washi tape and stickers, the same every visit', () => {
    for (const paper of SCRAPBOOK_PAPERS) {
      for (const { landmarkId } of many.slice(0, 20)) {
        const art = scrapArt(landmarkId, paper);
        expect(DOODLE_NAMES).toContain(art.corner);
        expect(DOODLE_NAMES).toContain(art.model);
        expect(TAPE_TONES).toContain(art.tape.tone);
        expect(TAPE_PATTERNS).toContain(art.tape.pattern);
        expect(TAPE_TONES).toContain(art.tape2.tone);
        expect(art.tape2.tone).not.toBe(art.tape.tone);
        expect(['dots', 'star', 'flower', 'hearts']).toContain(art.sticker);
        expect(art.dots).toHaveLength(3);
        for (const tone of art.dots) expect(TAPE_TONES).toContain(tone);
        expect(scrapArt(landmarkId, paper)).toEqual(art);
      }
    }
  });

  it('falls back to the kraft card’s art for a card it doesn’t know', () => {
    const art = scrapArt('eiffel', 'velvet');
    expect(DOODLE_NAMES).toContain(art.corner);
    expect(scrapArt('eiffel', 'velvet')).toEqual(art);
  });

  it('is tilted a little, within the most given, the same every visit', () => {
    for (let i = 0; i < 40; i += 1) {
      const tilt = artTilt(`landmark-${i}`, 'ticket');
      expect(Math.abs(tilt)).toBeLessThanOrEqual(3);
      expect(artTilt(`landmark-${i}`, 'ticket')).toBe(tilt);
      expect(Math.abs(artTilt(`landmark-${i}`, 'map', 6))).toBeLessThanOrEqual(6);
    }
  });
});
