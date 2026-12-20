// Measuring words that wrap (src/utils/layout/wrappedWords.js; 20 Dec 2026, the user's report: the
// FAQ's kicker wrapped on a phone and its right gold line sat far from the words)
import { afterEach, describe, expect, it } from 'vitest';
import { widestLine, wordLines, wordRects } from '@/utils/layout/wrappedWords';

const box = (top, left, right, height = 16) => ({ top, bottom: top + height, left, right });

describe('wordLines', () => {
  it('puts words level with each other on one line, top to bottom', () => {
    const lines = wordLines([box(20, 0, 90), box(0, 0, 100), box(0, 112, 160)]);
    expect(lines).toEqual([
      { top: 0, bottom: 16, left: 0, right: 160 },
      { top: 20, bottom: 36, left: 0, right: 90 },
    ]);
  });

  it('keeps a word a pixel or two off the line on it, and leaves out empty boxes', () => {
    const lines = wordLines([box(0, 0, 50), box(1.5, 60, 120), box(40, 10, 10)]);
    expect(lines).toEqual([{ top: 0, bottom: 16, left: 0, right: 120 }]);
  });
});

describe('widestLine', () => {
  it('says how many lines and how wide the widest is', () => {
    expect(widestLine([box(0, 0, 100), box(0, 112, 160), box(20, 0, 90)])).toEqual({ lines: 2, width: 160 });
    expect(widestLine([box(0, 8, 58)])).toEqual({ lines: 1, width: 50 });
    expect(widestLine([])).toEqual({ lines: 0, width: 0 });
  });
});

describe('wordRects', () => {
  const original = Range.prototype.getClientRects;
  afterEach(() => {
    Range.prototype.getClientRects = original;
  });

  it('measures each word on its own, never the spaces between, through nested text too', () => {
    const asked = [];
    Range.prototype.getClientRects = function rects() {
      asked.push(this.toString());
      return [box(0, asked.length * 10, asked.length * 10 + 5)];
    };
    const element = document.createElement('span');
    element.innerHTML = 'Frequently  asked <b>questions</b> ';
    const rects = wordRects(element);
    expect(asked).toEqual(['Frequently', 'asked', 'questions']);
    expect(rects).toHaveLength(3);
  });

  it('is empty where the browser can’t measure', () => {
    Range.prototype.getClientRects = undefined;
    const element = document.createElement('span');
    element.textContent = 'Some words';
    expect(wordRects(element)).toEqual([]);
  });
});
