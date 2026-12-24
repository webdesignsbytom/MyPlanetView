import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { WornFilter, WornPart } from '@/components/common/WornInk';

const drawn = (node) => render(<svg>{node}</svg>).container;

describe('WornInk', () => {
  // 24 Dec 2026, the user's wishes: a few small crisp bits missing (about 2.5% of the ink: "far too
  // much done you cant read half of them" at about 16%), never blurred
  it('cuts small crisp bits from the ink, at the stamps page’s size for the drawing’s units', () => {
    const filter = drawn(<WornFilter id='w' seed={11} scale={0.5} />).querySelector('filter#w');
    const [gaps, nicks] = filter.querySelectorAll('feTurbulence');
    expect(gaps.getAttribute('baseFrequency')).toBe('0.035');
    expect(gaps.getAttribute('seed')).toBe('11');
    expect(nicks.getAttribute('baseFrequency')).toBe('0.1');
    expect(nicks.getAttribute('seed')).toBe('111');
    // Never moved or softened: no blur or displacement
    expect(filter.querySelector('feGaussianBlur, feDisplacementMap')).toBeNull();
    expect([...filter.querySelectorAll('feColorMatrix')].map((m) => m.getAttribute('values').split(/\s+/).slice(-5).join(' '))).toEqual(['40 0 0 0 -9.6', '40 0 0 0 -8']);
  });

  it('puts the worn part through its filter, or draws it plain when not worn', () => {
    const worn = drawn(
      <WornPart id='part' seed={3} scale={1}>
        <circle r='4' />
      </WornPart>,
    );
    const wear = worn.querySelector('[data-stamp-wear="3"]');
    expect(wear.getAttribute('filter')).toBe('url(#part)');
    expect(wear.querySelector('circle')).not.toBeNull();
    expect(worn.querySelector('defs filter#part')).not.toBeNull();
    const plain = drawn(
      <WornPart id='plain' seed={3} scale={1} worn={false}>
        <circle r='4' />
      </WornPart>,
    );
    expect(plain.querySelector('[data-stamp-wear], filter')).toBeNull();
    expect(plain.querySelector('svg > circle')).not.toBeNull();
  });
});
