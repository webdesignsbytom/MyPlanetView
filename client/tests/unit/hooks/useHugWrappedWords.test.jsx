// Words that wrap given the width of their longest line (src/hooks/useHugWrappedWords.js), as a
// lined kicker uses it (20 Dec 2026, the user's report: on a phone the FAQ's kicker wrapped and
// its right gold line sat far from the words)
import React from 'react';
import { afterEach, describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import LinedKicker from '@/components/common/LinedKicker';

const original = Range.prototype.getClientRects;
afterEach(() => {
  Range.prototype.getClientRects = original;
});

// Where the browser would draw each word: `layout` maps a word to its box
function drawWords(layout) {
  Range.prototype.getClientRects = function rects() {
    const place = layout[this.toString()];
    return place ? [{ top: place[0], bottom: place[0] + 16, left: place[1], right: place[2] }] : [];
  };
}

const showKicker = (words) =>
  render(
    <div>
      <LinedKicker>{words}</LinedKicker>
    </div>,
  );
const wordsOf = (container) => container.querySelector('[data-kicker-words]');

describe('useHugWrappedWords', () => {
  it('gives words on two lines the width of the longer line, so the right line sits by them', () => {
    drawWords({ Frequently: [0, 0, 100], asked: [0, 112, 160.4], questions: [20, 0, 90] });
    const { container } = showKicker('Frequently asked questions');
    expect(wordsOf(container).style.width).toBe('161px');
  });

  it('leaves words on one line as they are', () => {
    drawWords({ Frequently: [0, 0, 100], asked: [0, 112, 160], questions: [0, 172, 260] });
    const { container } = showKicker('Frequently asked questions');
    expect(wordsOf(container).style.width).toBe('');
  });

  it('measures again when the words change, and lets go when it goes', () => {
    drawWords({ Frequently: [0, 0, 100], asked: [0, 112, 160], questions: [20, 0, 90], Short: [0, 0, 60] });
    const { container, rerender, unmount } = showKicker('Frequently asked questions');
    const words = wordsOf(container);
    expect(words.style.width).toBe('160px');
    rerender(
      <div>
        <LinedKicker>Short</LinedKicker>
      </div>,
    );
    expect(words.style.width).toBe('');
    rerender(
      <div>
        <LinedKicker>Frequently asked questions</LinedKicker>
      </div>,
    );
    expect(words.style.width).toBe('160px');
    unmount();
    expect(words.style.width).toBe('');
  });

  it('does nothing where the browser can’t measure (the pre-render’s first render is untouched)', () => {
    Range.prototype.getClientRects = undefined;
    const { container } = showKicker('Frequently asked questions');
    expect(wordsOf(container).style.width).toBe('');
  });
});
