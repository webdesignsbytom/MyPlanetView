import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import AwardNews from '@/components/achievements/AwardNews';

const BADGE = [{ type: 'badge', key: 'countries-10' }];

const show = (news = BADGE, { share = false } = {}) => {
  const onOpen = vi.fn();
  const onDismiss = vi.fn();
  const onShare = share ? vi.fn() : null;
  const view = render(<AwardNews news={news} onOpen={onOpen} onDismiss={onDismiss} onShare={onShare} />);
  return { ...view, onOpen, onDismiss, onShare, region: view.container.querySelector('[role="status"]') };
};

describe('AwardNews', () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  // 27 Nov 2026, the user's wish: on phones at the very top, over the Menu stamp (z-20)
  it('sits at the top of a phone’s screen, over the Menu stamp', () => {
    const { region } = show();
    const classes = region.className.split(/\s+/);
    expect(classes).toEqual(expect.arrayContaining(['top-3', 'right-3', 'z-40']));
    expect(classes).not.toContain('top-16');
  });

  // 4 Dec 2026, the user's wish: the links centred under the words, across the whole tag
  it('centres its links on a row of their own', () => {
    const { container } = show(BADGE, { share: true });
    const links = container.querySelector('[data-award-links]');
    expect(links.className.split(/\s+/)).toEqual(expect.arrayContaining(['col-span-full', 'justify-items-center']));
    expect([...links.querySelectorAll('button')].map((b) => b.textContent)).toEqual([
      'Share a picture',
      'See badges and goals',
    ]);
  });

  it('keeps an empty polite status region when there is no news', () => {
    const { region, onDismiss } = show([]);
    expect(region.getAttribute('aria-live')).toBe('polite');
    expect(region.textContent).toBe('');
    act(() => vi.advanceTimersByTime(40000));
    expect(onDismiss).not.toHaveBeenCalled();
  });

  it('says what was earned, badges and goals together', () => {
    const { region } = show([
      { type: 'badge', key: 'countries-10' },
      { type: 'badge', key: 'continent-asia' },
      { type: 'goal', goal: { kind: 'COUNTRY_COUNT', target: 5, title: 'Our bucket list' } },
    ]);
    expect(region.textContent).toContain('New badges: Ten countries and Asia.');
    expect(region.textContent).toContain('Goal reached: Our bucket list.');
  });

  it('goes by itself after twenty seconds, not before', () => {
    const { onDismiss } = show();
    act(() => vi.advanceTimersByTime(19999));
    expect(onDismiss).not.toHaveBeenCalled();
    act(() => vi.advanceTimersByTime(1));
    expect(onDismiss).toHaveBeenCalledTimes(1);
  });

  it('stays while the pointer is on it, and goes soon after it leaves', () => {
    const { container, onDismiss } = show();
    const tag = container.querySelector('.ticket-edge');
    fireEvent.pointerEnter(tag);
    act(() => vi.advanceTimersByTime(60000));
    expect(onDismiss).not.toHaveBeenCalled();
    fireEvent.pointerLeave(tag);
    act(() => vi.advanceTimersByTime(1500));
    expect(onDismiss).toHaveBeenCalledTimes(1);
  });

  it('stays while one of its buttons has focus', () => {
    const { onDismiss } = show();
    const open = screen.getByText('See badges and goals');
    fireEvent.focus(open);
    act(() => vi.advanceTimersByTime(30000));
    expect(onDismiss).not.toHaveBeenCalled();
    fireEvent.blur(open);
    act(() => vi.advanceTimersByTime(1500));
    expect(onDismiss).toHaveBeenCalled();
  });

  it('opens the panel and closes with its stamp', () => {
    const { onOpen, onDismiss } = show();
    fireEvent.click(screen.getByText('See badges and goals'));
    expect(onOpen).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByLabelText('Dismiss'));
    expect(onDismiss).toHaveBeenCalledTimes(1);
  });

  // 25 Nov 2026, the user's wish: share a badge when it's earned
  it('offers a picture to share only when it can, and hands over what it said', () => {
    expect(show().container.textContent).not.toContain('Share a picture');
    const news = [
      { type: 'badge', key: 'countries-10' },
      { type: 'goal', goal: { kind: 'COUNTRY_COUNT', target: 5, title: 'Five' } },
    ];
    const { onShare, onOpen } = show(news, { share: true });
    const button = screen.getByText('Share a picture');
    expect(button.tagName).toBe('BUTTON');
    expect(button.className).toContain('pointer-events-auto');
    fireEvent.click(button);
    expect(onShare).toHaveBeenCalledWith(news);
    expect(onOpen).not.toHaveBeenCalled();
  });

  it('takes the pointer only with its buttons', () => {
    const { region } = show();
    expect(region.className).toContain('pointer-events-none');
    expect(screen.getByText('See badges and goals').className).toContain('pointer-events-auto');
    expect(screen.getByLabelText('Dismiss').parentElement.className).toContain('pointer-events-auto');
  });

  it('starts the timer again for a new note', () => {
    const onDismiss = vi.fn();
    const { rerender } = render(<AwardNews news={BADGE} onOpen={vi.fn()} onDismiss={onDismiss} />);
    act(() => vi.advanceTimersByTime(16000));
    rerender(<AwardNews news={[{ type: 'badge', key: 'landmarks-1' }]} onOpen={vi.fn()} onDismiss={onDismiss} />);
    act(() => vi.advanceTimersByTime(16000));
    expect(onDismiss).not.toHaveBeenCalled();
    act(() => vi.advanceTimersByTime(4000));
    expect(onDismiss).toHaveBeenCalledTimes(1);
  });
});
