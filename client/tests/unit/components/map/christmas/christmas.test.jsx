import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import ChristmasDefs, { CHRISTMAS_GREEN_PAPER_ID, CHRISTMAS_RED_PAPER_ID } from '@/components/map/ChristmasDefs';
import FallingFlakes from '@/components/map/christmas/FallingFlakes';
import SnowBanks from '@/components/map/christmas/SnowBanks';
import { snowBankOpacity } from '@/utils/map/snowBanks';
import ChristmasInviteDialog from '@/components/map/christmas/ChristmasInviteDialog';
import ChristmasSection from '@/components/map/christmas/ChristmasSection';
import { MAP_BOTTOM, MAP_TOP, MAP_WIDTH, REFERENCE_PX_PER_UNIT } from '@/utils/map/projection';

// The Christmas map (3 Dec 2026, the user's wish): its papers and snow, the falling flakes, the
// December pop-up and Settings' section

describe('ChristmasDefs', () => {
  const draw = (zoom) => render(<svg>{<ChristmasDefs zoom={zoom} />}</svg>).container;

  it('defines the red and green papers by the ids index.css names', () => {
    const svg = draw(1);
    expect([CHRISTMAS_RED_PAPER_ID, CHRISTMAS_GREEN_PAPER_ID]).toEqual(['mpv-xmas-red', 'mpv-xmas-green']);
    const red = svg.querySelector('pattern#mpv-xmas-red');
    expect(red.getAttribute('patternUnits')).toBe('userSpaceOnUse');
    // Red, with a wide and a thin kraft-gold stripe
    const rects = [...red.querySelectorAll('rect')].map((rect) => rect.style.fill);
    expect(rects).toEqual(['var(--xmas-red)', 'var(--xmas-stripe)', 'var(--xmas-stripe)']);
    expect(svg.querySelector('pattern#mpv-xmas-green rect').style.fill).toBe('var(--xmas-green)');
    // No filter (3 Dec 2026, the user's report of lag: a blur drew the land again on every
    // settle and hover); the snow's banks are a picture (SnowBanks)
    expect(svg.querySelector('filter')).toBeNull();
  });

  it('keeps the stripes the same size on screen at every zoom', () => {
    const near = draw(8);
    const far = draw(1);
    const scaleOf = (svg) => Number(svg.querySelector('pattern#mpv-xmas-red').getAttribute('patternTransform').match(/scale\(([^)]+)\)/)[1]);
    expect(scaleOf(near)).toBeCloseTo(1 / (8 * REFERENCE_PX_PER_UNIT));
    expect(scaleOf(far)).toBeCloseTo(1 / REFERENCE_PX_PER_UNIT);
    expect(near.querySelector('pattern#mpv-xmas-red').getAttribute('patternTransform')).toContain('rotate(45)');
  });
});

describe('SnowBanks', () => {
  const draw = (zoom) => render(<svg>{<SnowBanks zoom={zoom} />}</svg>).container;

  it('is one picture over the whole map, pole line to pole line, that takes no presses', () => {
    const banks = draw(1).querySelector('image[data-snow-banks]');
    expect(banks.getAttribute('href')).toContain('snow-banks');
    expect([banks.getAttribute('x'), banks.getAttribute('y'), banks.getAttribute('width'), banks.getAttribute('height')].map(Number)).toEqual([
      0,
      MAP_TOP,
      MAP_WIDTH,
      MAP_BOTTOM - MAP_TOP,
    ]);
    expect(banks.getAttribute('preserveAspectRatio')).toBe('none');
    expect(banks.getAttribute('aria-hidden')).toBe('true');
    expect(banks.getAttribute('class')).toContain('pointer-events-none');
  });

  it('shows whole with the world in view, then fades as the map zooms in, where it would widen', () => {
    expect(snowBankOpacity(0.5)).toBe(1);
    expect(snowBankOpacity(2)).toBe(1);
    expect(snowBankOpacity(4)).toBe(0.5);
    expect(snowBankOpacity(8)).toBe(0);
    expect(snowBankOpacity(64)).toBe(0);
    expect(Number(draw(4).querySelector('[data-snow-banks]').getAttribute('opacity'))).toBe(0.5);
    expect(draw(8).querySelector('[data-snow-banks]')).toBeNull();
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
