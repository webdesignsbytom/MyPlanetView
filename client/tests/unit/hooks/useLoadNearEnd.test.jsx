// Loading the next page as a list's end comes near (src/hooks/useLoadNearEnd.js; 15 Dec 2026,
// the user's wish: the photo album had a "Show more photos" button).
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import useLoadNearEnd, { scrollParentOf } from '@/hooks/useLoadNearEnd';
import { install, observed, reach, uninstall } from '../components/scrapbook/observer';

function Probe({ enabled, onLoad, margin }) {
  const ref = useLoadNearEnd({ enabled, onLoad, ...(margin ? { margin } : {}) });
  return (
    <div data-scroller style={{ overflowY: 'auto' }}>
      <ul>
        <li>A photo</li>
      </ul>
      <div ref={ref} data-marker />
    </div>
  );
}
const marker = () => document.querySelector('[data-marker]');

describe('useLoadNearEnd', () => {
  beforeEach(install);
  afterEach(uninstall);

  it('loads once the marker nears the end of the box that scrolls it, then stops watching', () => {
    const onLoad = vi.fn();
    render(<Probe enabled onLoad={onLoad} />);
    expect(observed()).toEqual([marker()]);
    expect(onLoad).not.toHaveBeenCalled();
    reach(marker());
    expect(onLoad).toHaveBeenCalledTimes(1);
    expect(observed()).toEqual([]);
  });

  it('watches inside the box that scrolls, 600 px ahead unless told otherwise', () => {
    const seen = [];
    const Real = window.IntersectionObserver;
    window.IntersectionObserver = class extends Real {
      constructor(callback, options) {
        super(callback, options);
        seen.push(options);
      }
    };
    const { rerender } = render(<Probe enabled onLoad={() => {}} />);
    expect(seen[0].root).toBe(document.querySelector('[data-scroller]'));
    expect(seen[0].rootMargin).toBe('600px');
    rerender(<Probe enabled onLoad={() => {}} margin='100px' />);
    expect(seen.at(-1).rootMargin).toBe('100px');
  });

  it('watches nothing while turned off, and looks afresh each time it turns on again', () => {
    const onLoad = vi.fn();
    const { rerender } = render(<Probe enabled={false} onLoad={onLoad} />);
    expect(observed()).toEqual([]);
    rerender(<Probe enabled onLoad={onLoad} />);
    reach(marker());
    // A page loading: off; it arrived: on again, so a page too short to fill the box brings the next
    rerender(<Probe enabled={false} onLoad={onLoad} />);
    expect(observed()).toEqual([]);
    rerender(<Probe enabled onLoad={onLoad} />);
    expect(observed()).toEqual([marker()]);
    reach(marker());
    expect(onLoad).toHaveBeenCalledTimes(2);
  });

  it('calls the newest onLoad it was given', () => {
    const first = vi.fn();
    const second = vi.fn();
    const { rerender } = render(<Probe enabled onLoad={first} />);
    rerender(<Probe enabled onLoad={second} />);
    reach(marker());
    expect(first).not.toHaveBeenCalled();
    expect(second).toHaveBeenCalledTimes(1);
  });

  it('does nothing where the browser can’t tell', () => {
    uninstall();
    const onLoad = vi.fn();
    render(<Probe enabled onLoad={onLoad} />);
    expect(onLoad).not.toHaveBeenCalled();
  });
});

describe('scrollParentOf', () => {
  it('finds the nearest box that scrolls, else the page (null)', () => {
    const { container } = render(
      <div style={{ overflowY: 'scroll' }} data-outer>
        <div style={{ overflowY: 'auto' }} data-inner>
          <p>
            <span data-leaf>Hi</span>
          </p>
        </div>
      </div>,
    );
    expect(scrollParentOf(container.querySelector('[data-leaf]'))).toBe(container.querySelector('[data-inner]'));
    expect(scrollParentOf(container.querySelector('[data-inner]'))).toBe(container.querySelector('[data-outer]'));
    expect(scrollParentOf(container.querySelector('[data-outer]'))).toBeNull();
  });
});
