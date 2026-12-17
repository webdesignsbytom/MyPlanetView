import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import Postmark from '@/components/common/Postmark';

describe('Postmark', () => {
  it('sets its words on its own arcs, with a plane and wavy lines', () => {
    const { container } = render(<Postmark id='mark' top='TRAVEL' bottom='GUIDE' waves className='postmark-red' data-mark='' />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('viewBox')).toBe('0 0 300 200');
    expect(svg.getAttribute('class')).toBe('postmark-red');
    expect(svg.hasAttribute('data-mark')).toBe(true);
    expect([...svg.querySelectorAll('textPath')].map((path) => [path.getAttribute('href'), path.textContent])).toEqual([
      ['#mark-top', 'TRAVEL'],
      ['#mark-bottom', 'GUIDE'],
    ]);
    expect(svg.querySelector('#mark-top')).toBeTruthy();
    expect(svg.querySelector('#mark-bottom')).toBeTruthy();
    // Two rings and four wavy lines; the plane drawn in the middle
    expect(svg.querySelectorAll('circle')).toHaveLength(2);
    expect(svg.querySelectorAll('g[stroke] path')).toHaveLength(4);
    expect(svg.querySelector('g[transform] svg path')).toBeTruthy();
  });

  it('can be round with no lines, mountains in the middle and a long word set smaller', () => {
    const { container } = render(<Postmark id='name' top='MY PLANET' bottom='VIEW' middle='mountains' />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('viewBox')).toBe('0 0 200 200');
    expect(svg.querySelectorAll('g[stroke] path')).toHaveLength(0);
    expect(svg.querySelector('g[transform]')).toBeNull();
    // The sun over the peaks, beside the two rings
    expect(svg.querySelectorAll('circle')).toHaveLength(3);
    expect(svg.querySelector('g[font-size]').getAttribute('font-size')).toBe('19');
  });
});
