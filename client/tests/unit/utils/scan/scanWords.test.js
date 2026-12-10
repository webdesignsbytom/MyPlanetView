// @vitest-environment node
// The photo scan's words (job 17; src/utils/scan/scanWords.js).
import { describe, expect, it } from 'vitest';
import { colourInLabel, count, countryLine, planLine, savedWords } from '@/utils/scan/scanWords';

describe('the photo scan’s words', () => {
  it('counts', () => {
    expect(count(1, 'photo')).toBe('1 photo');
    expect(count(2140, 'photo')).toBe('2,140 photos');
    expect(colourInLabel(1)).toBe('Colour in 1 country');
    expect(colourInLabel(12)).toBe('Colour in 12 countries');
  });

  it('says each country’s photos and days', () => {
    expect(countryLine({ count: 48, firstDay: '2015-03-12', lastDay: '2019-04-02' })).toMatch(/^48 photos, .*2015.* – .*2019/);
    expect(countryLine({ count: 1, firstDay: null, lastDay: null })).toBe('1 photo, no dates');
  });

  it('says what colouring in did', () => {
    expect(savedWords({ added: 12, dated: 3 })).toBe('12 countries coloured in, 3 countries given their first visit from your photos.');
    expect(savedWords({ added: 1, dated: 1 })).toBe('1 country coloured in, 1 country given its first visit from your photos.');
    expect(savedWords({ added: 0, dated: 0 })).toBe('They were all on your map already.');
  });

  it('says what uploading a country’s photos would do', () => {
    expect(planLine({ send: [1, 2], already: 0, notUploadable: 0, overCap: 0, cap: null })).toBe('2 photos to upload');
    expect(planLine({ send: [], already: 12, notUploadable: 1, overCap: 18, cap: 30 })).toBe(
      'nothing to upload, 12 on the map already, 1 HEIC (save it as a JPEG first), 18 over the plan’s 30 a country',
    );
  });
});
