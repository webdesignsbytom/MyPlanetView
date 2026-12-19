import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import CountryStamp from '@/components/common/CountryStamp';
import { LOADING_STAMPS } from '@/components/common/passportStampArt';

// 19 Dec 2026, the user's wish: "country stamps from the loading map page" on the passport's top
describe('CountryStamp', () => {
  it('draws the loading screen’s stamp for a country, in the poster look, hidden from screen readers', () => {
    const { container } = render(<CountryStamp id='stamp-fr' code='FR' rotate={6} className='w-40' data-test-stamp='' />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('aria-hidden')).toBe('true');
    expect(svg.getAttribute('class')).toContain('poster-look');
    expect(svg.getAttribute('class')).toContain('w-40');
    expect(svg.hasAttribute('data-test-stamp')).toBe(true);
    expect(svg.textContent).toContain('PARIS');
    // Its words' arc named from its id, and the stamp turned as asked
    expect(svg.querySelector('defs path').id).toBe('stamp-fr-arc');
    expect(svg.querySelector('g[transform]').getAttribute('transform')).toContain('rotate(6)');
  });

  it('takes the ink asked for, else the loading screen’s', () => {
    const asked = render(<CountryStamp id='stamp-eg' code='EG' ink='green' />).container;
    expect(asked.querySelector('.stroke-poster-green')).not.toBeNull();
    const own = LOADING_STAMPS.find((stamp) => stamp.code === 'EG').loadingInk;
    const loading = render(<CountryStamp id='stamp-eg-2' code='EG' />).container;
    expect(loading.querySelector(`.stroke-poster-${own === 'deep' ? 'red-deep' : own}`)).not.toBeNull();
  });

  it('draws nothing for a country with no stamp', () => {
    const { container } = render(<CountryStamp id='stamp-xx' code='XX' />);
    expect(container.innerHTML).toBe('');
  });
});
