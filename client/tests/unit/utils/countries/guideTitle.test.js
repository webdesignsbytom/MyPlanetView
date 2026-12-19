// @vitest-environment node
// A country guide's title is sized by its widest word, at every width, so no word is ever split
// (src/utils/countries/guideTitle.js; 13 Dec 2026: DEUTSCHLAND on a phone, FRANCE on a tablet)
import { describe, expect, it } from 'vitest';
import { guideTitleSizes, widestWordEms } from '@/utils/countries/guideTitle';

describe('widestWordEms', () => {
  it('is the longest word’s capitals, in ems', () => {
    expect(widestWordEms('Germany', 'Deutschland')).toBeCloseTo(11 * 0.75);
    expect(widestWordEms('United Arab Emirates')).toBeCloseTo(8 * 0.75);
    expect(widestWordEms('Kyrgyzstan', 'Кыргызстан')).toBeCloseTo(10 * 0.75);
  });

  it('cuts a word after its hyphen, where a line may break', () => {
    expect(widestWordEms('Saint-Barthélemy')).toBeCloseTo(10 * 0.75);
    expect(widestWordEms('Guinea-Bissau')).toBeCloseTo(7 * 0.75);
  });

  it('counts each Chinese, Japanese or Korean character on its own, as a line breaks between them', () => {
    expect(widestWordEms('', '日本')).toBe(1);
    expect(widestWordEms('', '대한민국')).toBe(1);
    expect(widestWordEms('Japan', '日本')).toBeCloseTo(5 * 0.75);
  });

  it('counts Arabic letters narrower, and marks and joiners as nothing', () => {
    expect(widestWordEms('', 'مصر')).toBeCloseTo(1.5);
    // Sri Lanka's own name: its marks and zero-width joiner take no room
    expect(widestWordEms('', 'ශ්‍රී')).toBeCloseTo(2 * 0.75);
  });

  it('is nothing for no words', () => {
    expect(widestWordEms('', undefined)).toBe(0);
  });
});

// 13 Dec 2026, the user's wish: "dont split any word mid word", at any width
describe('guideTitleSizes', () => {
  it('gives each width its usual size at most, else its line over the widest word, the number written in', () => {
    expect(guideTitleSizes('Germany', 'Deutschland')).toEqual({
      '--title-xs': 'min(3rem, calc((100vw - 6.5rem - 2px) / 8.25))',
      '--title-sm': 'min(4rem, calc((100vw - 10.5rem - 2px) / 8.25))',
      '--title-md': 'min(4.5rem, calc((100vw - 10.5rem - 2px) / 8.25))',
      '--title-lg': 'min(4.5rem, calc(((min(100vw - 1.5rem, 104rem) - 10rem) / 2) / 8.25))',
    });
    expect(guideTitleSizes('Japan', '日本')['--title-xs']).toBe('min(3rem, calc((100vw - 6.5rem - 2px) / 3.75))');
  });

  it('never divides by nothing', () => {
    expect(guideTitleSizes('')['--title-lg']).toBe('min(4.5rem, calc(((min(100vw - 1.5rem, 104rem) - 10rem) / 2) / 1))');
  });
});
