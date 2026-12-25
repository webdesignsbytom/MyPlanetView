// The scrapbook page's scrapbook (src/utils/scrapbook/scrapbook.js; 15 Dec 2026, the user's wishes:
// "fine quality card pages", "random art work, stuck in images"): each page's card and what's
// drawn and stuck on it, picked from its landmark's id.
// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { FLUFF_SPOTS, TAPE_PATTERNS, TAPE_TONES, SCRAPBOOK_PAPERS, artTilt, fluffFillers, pageFluff, scrapArt } from '@/utils/scrapbook/scrapbook';
import { DOODLES, DOODLE_NAMES } from '@/components/scrapbook/art/doodleArt';

const many = Array.from({ length: 80 }, (_, i) => ({ landmarkId: `landmark-${i}` }));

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

// 25 Dec 2026, the user: "all the pages need more of this fluff. not moving anything just adding
// more little things that look pretty around the pages. you can make new things"
describe('the little things round a page', () => {
  const isSticker = (name) => Boolean(DOODLES[name].shapes);

  it('are a pen doodle or a sticker in each spot round its edges, none twice, the same every visit', () => {
    for (const paper of SCRAPBOOK_PAPERS) {
      for (const { landmarkId } of many.slice(0, 20)) {
        const bits = pageFluff(landmarkId, paper);
        expect(bits.map(({ spot, kind }) => [spot, kind])).toEqual(FLUFF_SPOTS.map(([spot, kind]) => [spot, kind]));
        for (const { kind, name, tilt } of bits) {
          expect(DOODLE_NAMES).toContain(name);
          expect(isSticker(name)).toBe(kind === 'sticker');
          expect(Math.abs(tilt)).toBeLessThanOrEqual(14);
        }
        expect(new Set(bits.map(({ name }) => name)).size).toBe(bits.length);
        expect(pageFluff(landmarkId, paper)).toEqual(bits);
      }
    }
  });

  it('differ from page to page', () => {
    const looks = new Set(many.map(({ landmarkId }) => pageFluff(landmarkId, 'kraft').map(({ name }) => name).join()));
    expect(looks.size).toBeGreaterThan(40);
  });

  it('leave out what the page has drawn on it already', () => {
    for (const { landmarkId } of many.slice(0, 20)) {
      const names = [...pageFluff(landmarkId, 'chalk', ['moon', 'star']), ...fluffFillers(landmarkId, 'chalk', ['moon', 'star'])].map(({ name }) => name);
      expect(names).not.toContain('moon');
      expect(names).not.toContain('star');
    }
  });

  it('carry on into the empty places with things not round the edges, nothing on a page twice', () => {
    for (const paper of SCRAPBOOK_PAPERS) {
      for (const { landmarkId } of many.slice(0, 20)) {
        const fillers = fluffFillers(landmarkId, paper);
        // The rose collage's eight; the other books' a fifth fewer on a page (the user: "probably
        // 20% too many")
        if (paper === 'postcard') expect(fillers).toHaveLength(8);
        else expect(fillers.length).toBeGreaterThanOrEqual(3);
        if (paper !== 'postcard') expect(fillers.length).toBeLessThanOrEqual(5);
        for (const { kind, name, tilt } of fillers) {
          expect(isSticker(name)).toBe(kind === 'sticker');
          expect(Math.abs(tilt)).toBeLessThanOrEqual(16);
        }
        const names = [...pageFluff(landmarkId, paper), ...fillers].map(({ name }) => name);
        expect(new Set(names).size).toBe(names.length);
        expect(fluffFillers(landmarkId, paper)).toEqual(fillers);
      }
    }
  });

  it('fall back to the kraft card’s for a card it doesn’t know', () => {
    expect(pageFluff('eiffel', 'velvet')).toEqual(pageFluff('eiffel', 'kraft'));
  });
});
