// A part drawn on the page's ground (the guides', Vs mode's, the month pages' and the daily
// landmark's): its aside beside the heading below lg, or under it with `asideUnder` (the daily
// landmark's photo, first before the words on a phone: 21 Dec 2026, the user's wish).
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import GuideSection from '@/components/countries/GuideSection';

const draw = (props) =>
  render(
    <GuideSection id='part' kicker='Kicker' title='Title' columns aside={<span data-test-aside=''>aside</span>} {...props}>
      <p>Words</p>
    </GuideSection>,
  );

describe('GuideSection’s aside', () => {
  it('sits beside the heading below lg by default', () => {
    draw();
    const box = document.querySelector('[data-test-aside]').closest('[data-guide-aside]').parentElement;
    expect(box.className).toContain('grid-cols-[minmax(0,1fr)_auto]');
    expect(box.hasAttribute('data-aside-under')).toBe(false);
  });

  it('goes under the heading at every width with asideUnder, before the words', () => {
    draw({ asideUnder: true });
    const box = document.querySelector('[data-test-aside]').closest('[data-guide-aside]').parentElement;
    expect(box.hasAttribute('data-aside-under')).toBe(true);
    expect(box.className).not.toContain('grid-cols-[minmax(0,1fr)_auto]');
    expect(box.className).toContain('lg:grid-rows-[auto_minmax(0,1fr)]');
    // The heading, then the aside, then the words
    expect(box.firstElementChild.tagName).toBe('HEADER');
    const words = [...document.querySelectorAll('section p')].find((p) => p.textContent === 'Words');
    expect(box.compareDocumentPosition(words) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });
});
