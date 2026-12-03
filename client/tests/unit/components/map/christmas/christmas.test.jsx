import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import ChristmasDefs, { CHRISTMAS_GREEN_PAPER_ID, CHRISTMAS_RED_PAPER_ID, SNOW_FILTER_ID } from '@/components/map/ChristmasDefs';
import FallingFlakes from '@/components/map/christmas/FallingFlakes';
import ChristmasInviteDialog from '@/components/map/christmas/ChristmasInviteDialog';
import ChristmasSection from '@/components/map/christmas/ChristmasSection';
import { REFERENCE_PX_PER_UNIT } from '@/utils/map/projection';

// The Christmas map (3 Dec 2026, the user's wish): its papers and snow, the falling flakes, the
// December pop-up and Settings' section

describe('ChristmasDefs', () => {
  const draw = (zoom) => render(<svg>{<ChristmasDefs zoom={zoom} />}</svg>).container;

  it('defines the red and green papers and the snow by the ids index.css names', () => {
    const svg = draw(1);
    expect([CHRISTMAS_RED_PAPER_ID, CHRISTMAS_GREEN_PAPER_ID, SNOW_FILTER_ID]).toEqual(['mpv-xmas-red', 'mpv-xmas-green', 'mpv-snow']);
    const red = svg.querySelector('pattern#mpv-xmas-red');
    expect(red.getAttribute('patternUnits')).toBe('userSpaceOnUse');
    // Red, with a wide and a thin kraft-gold stripe
    const rects = [...red.querySelectorAll('rect')].map((rect) => rect.style.fill);
    expect(rects).toEqual(['var(--xmas-red)', 'var(--xmas-stripe)', 'var(--xmas-stripe)']);
    expect(svg.querySelector('pattern#mpv-xmas-green rect').style.fill).toBe('var(--xmas-green)');
    // The snow banked along the coasts, in the token's blue (never a colour in code)
    const filter = svg.querySelector('filter#mpv-snow');
    expect(filter.querySelector('feGaussianBlur').getAttribute('in')).toBe('SourceAlpha');
    expect(filter.querySelector('feFlood').style.floodColor).toBe('var(--xmas-shade)');
  });

  it('keeps the stripes and the snow’s bank the same size on screen at every zoom', () => {
    const near = draw(8);
    const far = draw(1);
    const scaleOf = (svg) => Number(svg.querySelector('pattern#mpv-xmas-red').getAttribute('patternTransform').match(/scale\(([^)]+)\)/)[1]);
    expect(scaleOf(near)).toBeCloseTo(1 / (8 * REFERENCE_PX_PER_UNIT));
    expect(scaleOf(far)).toBeCloseTo(1 / REFERENCE_PX_PER_UNIT);
    expect(near.querySelector('pattern#mpv-xmas-red').getAttribute('patternTransform')).toContain('rotate(45)');
    const blur = (svg) => Number(svg.querySelector('feGaussianBlur').getAttribute('stdDeviation'));
    expect(blur(far) / blur(near)).toBeCloseTo(8);
  });
});

describe('FallingFlakes', () => {
  it('is two layers of flakes no one can press, gone with reduced motion', () => {
    const { container } = render(<FallingFlakes />);
    const flakes = container.querySelector('[data-snowfall]');
    expect(flakes.getAttribute('aria-hidden')).toBe('true');
    expect(flakes.getAttribute('class')).toContain('pointer-events-none');
    expect(flakes.getAttribute('class')).toContain('motion-reduce:hidden');
    expect(flakes.children.length).toBe(2);
  });
});

describe('ChristmasInviteDialog', () => {
  it('shows the snowy map and says what changes and for how long', () => {
    render(<ChristmasInviteDialog onTry={() => {}} onClose={() => {}} />);
    expect(screen.getByRole('dialog', { name: 'Try the Christmas theme' })).toBeTruthy();
    const picture = screen.getByRole('img');
    expect(picture.getAttribute('alt')).toContain('wrapped in red Christmas paper');
    expect(document.querySelector('[data-christmas-invite] picture source[type="image/avif"]').getAttribute('srcset')).toContain('christmas-949');
    expect(screen.getByText(/Until the end of January/)).toBeTruthy();
    expect(screen.getByText(/In February it goes back/)).toBeTruthy();
  });

  it('tries it at once and closes, or closes with no thanks', () => {
    const onTry = vi.fn();
    const onClose = vi.fn();
    render(<ChristmasInviteDialog onTry={onTry} onClose={onClose} />);
    fireEvent.click(screen.getByRole('button', { name: 'Try it' }));
    expect(onTry).toHaveBeenCalledTimes(1);
    expect(onClose).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByRole('button', { name: 'No thanks' }));
    expect(onTry).toHaveBeenCalledTimes(1);
    expect(onClose).toHaveBeenCalledTimes(2);
  });
});

describe('ChristmasSection', () => {
  const MAP = { id: 'm1', name: 'Our trips', seasonStyle: 'christmas', seasonStyleUntil: '2027-01-31', christmasSwapped: false };

  it('says until when, and that the map’s own look comes back after', () => {
    const { container } = render(<ChristmasSection map={MAP} onSwap={() => {}} />);
    const section = container.querySelector('[data-christmas-settings]');
    expect(section.textContent).toContain('Until 31 January, then “Our trips” goes back to its own style');
    expect(section.textContent).toContain('your colours and finish');
  });

  it('switches it round, the box ticked while the places not been to are wrapped', () => {
    const onSwap = vi.fn();
    const { rerender } = render(<ChristmasSection map={MAP} onSwap={onSwap} />);
    const box = screen.getByLabelText(/Switch it round/);
    expect(box.checked).toBe(false);
    fireEvent.click(box);
    expect(onSwap).toHaveBeenCalledWith(true);
    rerender(<ChristmasSection map={{ ...MAP, christmasSwapped: true }} onSwap={onSwap} />);
    expect(screen.getByLabelText(/Switch it round/).checked).toBe(true);
  });

  it('has no switch for someone who can’t change it', () => {
    render(<ChristmasSection map={MAP} />);
    expect(screen.queryByLabelText(/Switch it round/)).toBeNull();
  });
});
