// The map's loading bar (src/components/map/LoadingBar.jsx; 8 Dec 2026, the user's wish: under
// the loading screen's word, a bar filling as it loads, with a plane flying along it, then a
// train, then a bus).
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, render } from '@testing-library/react';
import LoadingBar from '@/components/map/LoadingBar';
import LoadingVehicle from '@/components/map/LoadingVehicle';
import { createLoadingProgress } from '@/utils/map/loadingProgress';

afterEach(() => vi.useRealTimers());

const bar = (container) => container.querySelector('[role="progressbar"]');
const filled = (container) => Number(bar(container).getAttribute('aria-valuenow'));
const wait = (ms) =>
  act(() => {
    vi.advanceTimersByTime(ms);
  });

describe('LoadingBar', () => {
  it('is a progress bar for the map, empty to start, creeping on by the clock', () => {
    vi.useFakeTimers();
    // A fresh run, long after any screen before
    vi.setSystemTime(new Date('2025-12-08T09:00:00Z'));
    const { container } = render(<LoadingBar />);
    expect(bar(container).getAttribute('aria-label')).toBe('Loading the map');
    expect(bar(container).getAttribute('aria-valuemin')).toBe('0');
    expect(bar(container).getAttribute('aria-valuemax')).toBe('100');
    expect(filled(container)).toBe(0);
    expect(container.querySelector('[data-loading-fill]').style.width).toBe('0%');
    wait(6000);
    // Two thirds of the way to 90% after 6 s
    expect(filled(container)).toBe(57);
    expect(container.querySelector('[data-loading-fill]').style.width).toMatch(/^56\.\d+%$/);
    wait(60000);
    expect(filled(container)).toBeLessThanOrEqual(90);
  });

  it('fills with the loading screen’s jobs as they come in, and never goes back', () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2025-12-08T10:00:00Z'));
    const progress = createLoadingProgress();
    progress.start('map-1', ['photos', 'badges']);
    const { container } = render(<LoadingBar progress={progress} />);
    // The map's reply and code are in: the jobs' part starts a fifth of the way along
    expect(filled(container)).toBe(20);
    act(() => progress.done('photos'));
    expect(filled(container)).toBe(60);
    // Another map's jobs starting: the bar stays where it got to
    act(() => progress.start('map-2', ['photos', 'badges']));
    expect(filled(container)).toBe(60);
    act(() => progress.done('photos'));
    act(() => progress.done('badges'));
    expect(filled(container)).toBe(100);
  });

  it('sends a plane along it, then a train, then a bus, out of the way of reduced motion', () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2025-12-08T11:00:00Z'));
    const { container } = render(<LoadingBar />);
    const travellers = [...container.querySelectorAll('[data-vehicle]')];
    expect(travellers.map((el) => el.getAttribute('data-vehicle'))).toEqual(['plane', 'train', 'bus']);
    expect(travellers.map((el) => el.className.match(/animate-(\w+)-run/)?.[1])).toEqual(['plane', 'train', 'bus']);
    travellers.forEach((el) => expect(el.querySelector('svg')).not.toBeNull());
    // Decorative, and only with motion
    const lane = travellers[0].parentElement;
    expect(lane.getAttribute('aria-hidden')).toBe('true');
    expect(lane.className).toContain('motion-reduce:hidden');
    travellers.forEach((el) => expect(el.className).toMatch(/(^| )motion-safe:animate-/));
    // Each starts its round with the screen
    travellers.forEach((el) => expect(el.style.animationDelay).toBe('0ms'));
  });

  it('carries on where the screen before left off, within a moment, travellers too', () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2025-12-08T12:00:00Z'));
    const first = render(<LoadingBar />);
    wait(3000);
    const before = filled(first.container);
    expect(before).toBeGreaterThan(0);
    first.unmount();
    vi.setSystemTime(new Date('2025-12-08T12:00:03.500Z'));
    const { container } = render(<LoadingBar />);
    expect(filled(container)).toBeGreaterThanOrEqual(before);
    // 3.5 s into their 7.5 s round: the train's turn
    expect(container.querySelector('[data-vehicle="train"]').style.animationDelay).toBe('-3500ms');
  });

  // The page's own screen swapped for the next in one go: the new bar draws before the old one's
  // clean-up runs, and it went back to empty (the e2e test saw 3% then 0%)
  it('carries on when the next screen takes this one’s place at once', () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2025-12-08T12:30:00Z'));
    const view = render(<LoadingBar key='page' />);
    wait(3000);
    const before = filled(view.container);
    expect(before).toBeGreaterThan(0);
    view.rerender(<LoadingBar key='overlay' />);
    expect(filled(view.container)).toBeGreaterThanOrEqual(before);
  });

  it('starts afresh a while after the screen before, or with the clock gone back', () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2025-12-08T13:00:00Z'));
    const first = render(<LoadingBar />);
    wait(4000);
    first.unmount();
    vi.setSystemTime(new Date('2025-12-08T13:00:10Z'));
    const later = render(<LoadingBar />);
    expect(filled(later.container)).toBe(0);
    later.unmount();
    vi.setSystemTime(new Date('2025-12-08T12:59:00Z'));
    const { container } = render(<LoadingBar />);
    expect(filled(container)).toBe(0);
  });
});

describe('LoadingVehicle', () => {
  it('draws each traveller facing the way it goes, decorative, and nothing for one it doesn’t know', () => {
    ['plane', 'train', 'bus'].forEach((kind) => {
      const { container } = render(<LoadingVehicle kind={kind} className='h-6' />);
      const svg = container.querySelector('svg');
      expect(svg.getAttribute('aria-hidden')).toBe('true');
      expect(svg.getAttribute('class')).toContain('h-6');
      // Windows cut out in the page's navy
      expect(container.querySelector('.fill-atlas-night')).not.toBeNull();
    });
    expect(render(<LoadingVehicle kind='boat' />).container.innerHTML).toBe('');
  });
});
