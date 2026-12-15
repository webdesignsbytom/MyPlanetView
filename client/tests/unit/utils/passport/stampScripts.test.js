// @vitest-environment node
// A country's own name on a rubber stamp (src/utils/passport/stampScripts.js; 16 Dec 2026, the
// user's wish: "a little of the countries alphabet characters" on the stamps): its capitals,
// its letter spacing, its size beside the stamp's capitals and how wide it runs.
import { describe, expect, it } from 'vitest';
import { lettersJoin, notLatin, ownNameWidth, ownSpacing, scriptScale, stampCapitals, stampTextWidth } from '@/utils/passport/stampScripts';

describe('stampCapitals', () => {
  it('sets a name in capitals as its own language writes them', () => {
    // Greek capitals drop their accents; Turkish has a dotted capital İ
    expect(stampCapitals('Ελλάδα', 'el')).toBe('ΕΛΛΑΔΑ');
    expect(stampCapitals('Türkiye', 'tr')).toBe('TÜRKİYE');
    expect(stampCapitals('Sverige', 'sv')).toBe('SVERIGE');
  });

  it('leaves a script with no capitals as it is', () => {
    expect(stampCapitals('日本', 'ja')).toBe('日本');
    expect(stampCapitals('مصر', 'ar')).toBe('مصر');
  });

  it('still capitalises a name whose language tag isn’t one', () => {
    expect(stampCapitals('Sverige', 'not a tag!')).toBe('SVERIGE');
    expect(stampCapitals('Sverige')).toBe('SVERIGE');
  });
});

describe('lettersJoin and ownSpacing', () => {
  it('knows the scripts whose letters join or hang from one line', () => {
    for (const name of ['مصر', 'नेपाल', 'ދިވެހިރާއްޖެ', 'འབྲུག་ཡུལ་']) expect(lettersJoin(name), name).toBe(true);
    for (const name of ['SVERIGE', 'ΕΛΛΑΔΑ', '日本', 'ประเทศไทย']) expect(lettersJoin(name), name).toBe(false);
  });

  it('spaces an alphabet’s capitals as the stamp’s, another script a little, a joined one not at all', () => {
    expect(ownSpacing('SVERIGE', 3)).toBe(3);
    expect(ownSpacing('ΕΛΛΑΔΑ', 3)).toBe(3);
    expect(ownSpacing('СРБИЈА', 2)).toBe(2);
    expect(ownSpacing('日本', 3)).toBe(0.9);
    expect(ownSpacing('مصر', 3)).toBe(0);
  });
});

describe('notLatin', () => {
  it('tells a name a Latin face can’t draw', () => {
    expect(notLatin('ΕΛΛΑΔΑ')).toBe(true);
    expect(notLatin('日本')).toBe(true);
    expect(notLatin('ÖSTERREICH')).toBe(false);
    expect(notLatin('OʻZBEKISTON')).toBe(false);
  });
});

describe('scriptScale', () => {
  it('sets small or hanging scripts bigger than the stamp’s capitals, the rest at their size', () => {
    expect(scriptScale('مصر')).toBe(1.35);
    expect(scriptScale('ประเทศไทย')).toBe(1.25);
    expect(scriptScale('भारत')).toBe(1.25);
    expect(scriptScale('საქართველო')).toBe(1.15);
    for (const name of ['日本', '대한민국', 'ΕΛΛΑΔΑ', 'СРБИЈА', 'SVERIGE', 'မြန်မာ']) expect(scriptScale(name), name).toBe(1);
  });
});

describe('stampTextWidth', () => {
  it('measures Latin words at the face’s own widths, with the spacing between the letters', () => {
    expect(stampTextWidth('JAPAN', { size: 10, spacing: 2, latin: () => 0.64 })).toBeCloseTo(5 * 6.4 + 4 * 2, 10);
  });

  it('measures other scripts by their own widths, with no spacing where letters join', () => {
    expect(stampTextWidth('日本', { size: 10, spacing: 2 })).toBeCloseTo(2 * 10 + 2, 10);
    const arabic = stampTextWidth('مصر', { size: 10, spacing: 5 });
    expect(arabic).toBeCloseTo(3 * 0.48 * 10, 10);
  });

  it('gives vowel signs and joiners no width', () => {
    expect(stampTextWidth('नेपाल', { size: 10 })).toBeCloseTo(stampTextWidth('नपल', { size: 10 }), 10);
  });

  it('measures an own name at its script’s scale', () => {
    expect(ownNameWidth('مصر', { size: 10 })).toBeCloseTo(stampTextWidth('مصر', { size: 13.5 }), 10);
    expect(ownNameWidth('日本', { size: 10 })).toBeCloseTo(stampTextWidth('日本', { size: 10 }), 10);
  });
});
