// @vitest-environment node
// How wide a place's name is on the map, by script (src/utils/map/labelWidth.js), so its label
// fits inside its country: the English names as before, the own names (13 Dec 2026) by their
// script.
import { describe, expect, it } from 'vitest';
import { CHAR_WIDTH, nameWidthEms, otherScriptEms } from '@/utils/map/labelWidth';
import { COUNTRIES } from '@/utils/map/countries';
import { ownName } from '@/utils/map/countryLocalNames';

describe('nameWidthEms', () => {
  it('gives every English name the width it had: its length times the Gelasio letter', () => {
    for (const place of COUNTRIES) expect(nameWidthEms(place.name), place.code).toBeCloseTo(place.name.length * CHAR_WIDTH, 10);
  });

  it('counts a Chinese character, a kana or a Hangul syllable as a square', () => {
    expect(nameWidthEms('日本')).toBe(2);
    expect(nameWidthEms('中国')).toBe(2);
    expect(nameWidthEms('대한민국')).toBe(4);
  });

  it('gives joined scripts less room than Latin, and other scripts a little more', () => {
    const arabic = nameWidthEms('مصر');
    expect(arabic).toBeLessThan(3 * CHAR_WIDTH);
    expect(nameWidthEms('Россия')).toBeGreaterThan(6 * CHAR_WIDTH);
  });

  it('gives vowel signs, viramas and joiners no width of their own', () => {
    // नेपाल: न, े (a sign), प, ा (a sign), ल: three letters
    expect(nameWidthEms('नेपाल')).toBeCloseTo(nameWidthEms('नपल'), 10);
    // Sri Lanka's has a zero-width joiner
    expect(nameWidthEms('ශ්‍රී')).toBeCloseTo(nameWidthEms('ශර'), 10);
  });

  // 16 Dec 2026: the passport's stamps measure their own names with it
  it('gives one character its script’s width, none for a sign, and leaves a Latin one to the face', () => {
    expect(otherScriptEms('日')).toBe(1);
    expect(otherScriptEms('م')).toBe(0.48);
    expect(otherScriptEms('Ж')).toBe(0.6);
    expect(otherScriptEms('\u200d')).toBe(0);
    expect(otherScriptEms('A')).toBeNull();
    expect(otherScriptEms(' ')).toBeNull();
  });

  it('gives every own name some width', () => {
    for (const place of COUNTRIES) {
      const own = ownName(place.code);
      if (own) expect(nameWidthEms(own.name), place.code).toBeGreaterThan(0);
    }
  });
});
