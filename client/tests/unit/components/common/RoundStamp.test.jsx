import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import RoundStamp from '@/components/common/RoundStamp';
import VsModeStamp from '@/components/vs/VsModeStamp';
import PassportOfficeStamp from '@/components/passport/PassportOfficeStamp';
import { star } from '@/utils/layout/roundStamp';
import { CompanyName } from '@/utils/constants/constants';

const words = (svg) => [...svg.querySelectorAll('textPath')].map((t) => t.textContent);

describe('RoundStamp', () => {
  it('puts its words round its rings, the band’s word knocked out, as decoration', () => {
    const { container } = render(<RoundStamp top='TOP WORDS' foot='FOOT WORDS' band='BAND' emblem={<circle data-emblem='' />} data-test-stamp='' />);
    const svg = container.querySelector('svg[data-test-stamp]');
    expect(svg.getAttribute('aria-hidden')).toBe('true');
    expect(words(svg)).toEqual(['TOP WORDS', 'FOOT WORDS']);
    expect(svg.querySelector('mask text').textContent).toBe('BAND');
    expect(svg.querySelector('[data-emblem]')).toBeTruthy();
    // Each ring's words follow their own path
    for (const textPath of svg.querySelectorAll('textPath')) expect(svg.querySelector(textPath.getAttribute('href'))).toBeTruthy();
    expect(svg.style.transform).toBe('rotate(-8deg)');
  });

  it('draws a five-pointed star as ten points', () => {
    expect(star(0, 0, 10).match(/L/g)).toHaveLength(9);
    expect(star(0, 0, 10).startsWith('M0 -10')).toBe(true);
  });
});

// 19 Dec 2026, the user's wish: "a vs mode stamp like our company stamp on the contact page"
describe('VsModeStamp', () => {
  it('is the passport office’s stamp with Vs mode’s words, in gold, tilted the other way', () => {
    const { container } = render(<VsModeStamp />);
    const svg = container.querySelector('[data-vs-stamp]');
    expect(words(svg)).toEqual([CompanyName.toUpperCase(), 'HEAD TO HEAD']);
    expect(svg.querySelector('mask text').textContent).toBe('VS MODE');
    expect(svg.getAttribute('class')).toContain('text-atlas-gold');
    expect(svg.style.transform).toBe('rotate(10deg)');
  });

  it('shares its drawing with the passport office’s, whose ids never clash with it', () => {
    const { container } = render(
      <>
        <PassportOfficeStamp />
        <VsModeStamp />
      </>,
    );
    const ids = [...container.querySelectorAll('[id]')].map((el) => el.id);
    expect(new Set(ids).size).toBe(ids.length);
    expect(container.querySelector('[data-passport-office-stamp] mask text').textContent).toBe('OFFICIAL');
  });
});
