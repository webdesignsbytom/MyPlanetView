// The box our own advert takes in a photo gallery, measured from the grid and the screen
// (29 Dec 2026, the user's sizes): src/hooks/useHouseSlotBox.js
import React, { useState } from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, render, waitFor } from '@testing-library/react';
import useHouseSlotBox from '@/hooks/useHouseSlotBox';

// jsdom lays nothing out: the grid's columns and gap, and a photo's height, are given here
let columns = '1fr 1fr 1fr 1fr 1fr 1fr';
const PHOTO = 168;
const GAP = 3;

function Gallery({ kind, ready = true }) {
  const [list, setList] = useState(null);
  const box = useHouseSlotBox(list, kind, ready);
  return (
    <>
      <ul ref={setList} data-grid=''>
        <li data-photo=''>photo</li>
        <li data-photo=''>photo</li>
      </ul>
      <output data-box={box === undefined ? 'unmeasured' : JSON.stringify(box)} />
    </>
  );
}
const boxOf = (container) => container.querySelector('output').getAttribute('data-box');

const screen = (width, height) => {
  Object.defineProperty(window, 'innerWidth', { configurable: true, value: width });
  Object.defineProperty(window, 'innerHeight', { configurable: true, value: height });
};

beforeEach(() => {
  columns = '1fr 1fr 1fr 1fr 1fr 1fr';
  screen(1440, 900);
  const real = window.getComputedStyle;
  vi.spyOn(window, 'getComputedStyle').mockImplementation((el) =>
    el.hasAttribute?.('data-grid') ? { gridTemplateColumns: columns, rowGap: `${GAP}px`, overflowY: 'visible', position: 'static' } : real(el),
  );
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
    const height = this.hasAttribute('data-photo') ? PHOTO : 0;
    return { width: 0, height, top: 0, left: 0, right: 0, bottom: height, x: 0, y: 0 };
  });
});

afterEach(() => {
  vi.restoreAllMocks();
});

describe('useHouseSlotBox', () => {
  it('measures the grid: a trip’s box is half its six columns, four rows of photos tall', async () => {
    const { container } = render(<Gallery kind='trip' />);
    await waitFor(() => expect(boxOf(container)).not.toBe('unmeasured'));
    expect(JSON.parse(boxOf(container))).toEqual({ span: 3, full: false, rows: 4, height: 4 * (PHOTO + GAP) - GAP, cols: 6 });
  });

  it('measures again as the screen changes size (a tablet turned upright: four columns)', async () => {
    const { container } = render(<Gallery kind='trip' />);
    await waitFor(() => expect(boxOf(container)).not.toBe('unmeasured'));
    columns = '1fr 1fr 1fr 1fr';
    screen(810, 1080);
    act(() => {
      window.dispatchEvent(new Event('resize'));
    });
    await waitFor(() => expect(JSON.parse(boxOf(container)).cols).toBe(4));
    expect(JSON.parse(boxOf(container))).toMatchObject({ span: 3, full: false });
  });

  it('has none for the album on a phone on its side', async () => {
    screen(863, 360);
    const { container } = render(<Gallery kind='album' />);
    await waitFor(() => expect(boxOf(container)).toBe('null'));
  });

  it('waits for the first photo, and measures nothing for a gallery with no kind', async () => {
    const waiting = render(<Gallery kind='country' ready={false} />);
    expect(boxOf(waiting.container)).toBe('unmeasured');
    waiting.unmount();
    const none = render(<Gallery kind={null} />);
    expect(boxOf(none.container)).toBe('unmeasured');
  });
});
