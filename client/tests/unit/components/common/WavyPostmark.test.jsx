// The gold postmark with wavy cancellation lines (src/components/common/WavyPostmark.jsx): the
// travel statistics' World coverage, the plan's stamp and the daily landmark's record share it.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import WavyPostmark from '@/components/common/WavyPostmark';

const words = (container) => [...container.querySelectorAll('textPath')].map((path) => [path.textContent, path.getAttribute('startOffset')]);

describe('WavyPostmark', () => {
  it('puts one word in the middle of each arc, a dot either side, and four waves each side', () => {
    const { container } = render(<WavyPostmark top='TRAVEL PASSPORT' bottom='WORLD COVERAGE' />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('aria-hidden')).toBe('true');
    expect(svg.getAttribute('viewBox')).toBe('-70 0 340 200');
    expect(words(container)).toEqual([
      ['TRAVEL PASSPORT', '50%'],
      ['WORLD COVERAGE', '50%'],
    ]);
    // Each word follows an arc of its own stamp
    container.querySelectorAll('textPath').forEach((path) => expect(container.querySelector(path.getAttribute('href'))).not.toBeNull());
    expect([...container.querySelectorAll('[data-stamp-dot]')].map((dot) => [dot.getAttribute('cx'), dot.getAttribute('cy')])).toEqual([
      ['23.5', '100'],
      ['176.5', '100'],
    ]);
    const waves = [...container.querySelectorAll('[data-stamp-waves]')];
    expect(waves.map((group) => group.getAttribute('transform'))).toEqual([null, 'translate(200 0) scale(-1 1)']);
    for (const group of waves) expect(group.querySelectorAll('path')).toHaveLength(4);
  });

  it('spreads two words along an arc, with a dot at each compass point between them', () => {
    const { container } = render(<WavyPostmark top={['PLAYED', 'WON']} bottom={['STREAK', 'BEST STREAK']} dots='compass' wordSize={12} wordSpacing={1.5} />);
    expect(words(container)).toEqual([
      ['PLAYED', '25%'],
      ['WON', '75%'],
      ['STREAK', '25%'],
      ['BEST STREAK', '75%'],
    ]);
    expect([...container.querySelectorAll('[data-stamp-dot]')].map((dot) => [dot.getAttribute('cx'), dot.getAttribute('cy')])).toEqual([
      ['23.5', '100'],
      ['176.5', '100'],
      ['100', '23.5'],
      ['100', '176.5'],
    ]);
    const lettering = container.querySelector('textPath').closest('g');
    expect(lettering.getAttribute('font-size')).toBe('12');
    expect(lettering.getAttribute('letter-spacing')).toBe('1.5');
  });

  it('draws what it’s given inside it, and keeps two stamps’ arcs apart', () => {
    const { container } = render(
      <>
        <WavyPostmark top='A' bottom='B'>
          <circle data-inside='' r='5' />
        </WavyPostmark>
        <WavyPostmark top='C' bottom='D' />
      </>,
    );
    expect(container.querySelector('svg [data-inside]')).not.toBeNull();
    const ids = [...container.querySelectorAll('defs path')].map((path) => path.id);
    expect(new Set(ids).size).toBe(4);
  });
});
