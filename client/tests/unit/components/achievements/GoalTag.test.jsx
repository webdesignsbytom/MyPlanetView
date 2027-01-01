import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import GoalTag, { GOAL_TAG_CLOSED_KEY } from '@/components/achievements/GoalTag';

const goal = (id, have, need, extra = {}) => ({ id, kind: 'COUNTRY_COUNT', target: need, progress: { have, need }, createdAt: `2026-01-0${id}`, ...extra });
const BADGES = [{ key: 'a', earnedAt: '2026-01-01' }, { key: 'b' }, { key: 'c', earnedAt: '2026-02-01' }, { key: 'd' }];

const show = (props) => {
  const onOpen = vi.fn();
  const onIntent = vi.fn();
  const view = render(<GoalTag goals={[]} badges={BADGES} onOpen={onOpen} onIntent={onIntent} {...props} />);
  const tag = view.container.querySelector('.paper-aged');
  // The tag's text is a button opening the panel; its close stamp sits beside it
  const button = tag?.querySelector('button[aria-label$="Open Badges & Goals"]');
  return { ...view, onOpen, onIntent, tag, button };
};

describe('GoalTag', () => {
  afterEach(() => sessionStorage.clear());

  it('shows nothing until the goals and badges are in', () => {
    expect(render(<GoalTag goals={null} badges={BADGES} onOpen={vi.fn()} />).container.innerHTML).toBe('');
    expect(render(<GoalTag goals={[]} badges={null} onOpen={vi.fn()} />).container.innerHTML).toBe('');
  });

  it('shows the unmet goal nearest done, skipping reached and missed ones', () => {
    const { tag, button } = show({
      goals: [
        goal(1, 2, 10),
        goal(2, 8, 10),
        goal(3, 9, 10, { achievedAt: '2026-03-01' }),
        goal(4, 9, 10, { progress: { have: 9, need: 10, missed: true } }),
      ],
    });
    expect(tag.textContent).toContain('Next goal');
    expect(tag.textContent).toContain('10 countries');
    expect(tag.textContent).toContain('8 of 10 countries');
    expect(button.getAttribute('aria-label')).toBe('Next goal: 10 countries, 8 of 10 countries. Open Badges & Goals');
    expect(tag.querySelector('span[style]').style.width).toBe('80%');
  });

  it('on a tie, shows the one with the earlier deadline', () => {
    const { tag } = show({
      goals: [goal(1, 5, 10, { title: 'No date' }), goal(2, 5, 10, { title: 'Late', deadline: '2027-12-31' }), goal(3, 5, 10, { title: 'Soon', deadline: '2027-01-31' })],
    });
    expect(tag.textContent).toContain('Soon');
  });

  it('with no goal open, counts the badges earned', () => {
    const { tag, button, container } = show({ goals: [goal(1, 10, 10, { achievedAt: '2026-03-01' })] });
    expect(tag.textContent).toContain('Badges');
    expect(tag.textContent).toContain('2 of 4 earned');
    expect(button.getAttribute('aria-label')).toBe('Badges: 2 of 4 earned. Open Badges & Goals');
    // Phones show nothing then, and there's no flag
    expect(tag.className).toContain('phone:hidden');
    expect(container.querySelector('[aria-label="Next goal"]')).toBeNull();
  });

  it('opens the panel, fetching its code first', () => {
    const { button, onOpen, onIntent } = show({ goals: [goal(1, 1, 3)] });
    fireEvent.pointerEnter(button);
    fireEvent.focus(button);
    expect(onIntent).toHaveBeenCalledTimes(2);
    fireEvent.click(button);
    expect(onOpen).toHaveBeenCalledTimes(1);
  });

  it('on phones folds a goal behind a flag that shows and hides it', () => {
    const { tag, container } = show({ goals: [goal(1, 1, 3)] });
    const flag = container.querySelector('[aria-label="Next goal"]');
    expect(flag.getAttribute('aria-pressed')).toBe('false');
    expect(flag.parentElement.className).toContain('nophone:hidden');
    expect(tag.className).toContain('phone:hidden');
    fireEvent.click(flag);
    expect(flag.getAttribute('aria-pressed')).toBe('true');
    expect(tag.className).not.toContain('phone:hidden');
    fireEvent.click(flag);
    expect(container.querySelector('.paper-aged')).toBeNull();
    expect(flag.getAttribute('aria-pressed')).toBe('false');
  });

  it('closes behind its flag on every screen for the visit, and the flag brings it back', () => {
    const { container, onOpen } = show({ goals: [goal(1, 1, 3)] });
    const flag = () => container.querySelector('[aria-label="Next goal"]');
    // Open: wider screens have no flag
    expect(flag().parentElement.className).toContain('nophone:hidden');
    fireEvent.click(container.querySelector('[aria-label="Close: next goal"]'));
    expect(onOpen).not.toHaveBeenCalled();
    expect(container.querySelector('.paper-aged')).toBeNull();
    expect(flag().parentElement.className).not.toContain('nophone:hidden');
    expect(flag().getAttribute('aria-pressed')).toBe('false');
    expect(sessionStorage.getItem(GOAL_TAG_CLOSED_KEY)).toBe('1');
    // Kept closed for the visit
    const again = render(<GoalTag goals={[goal(1, 1, 3)]} badges={BADGES} onOpen={vi.fn()} />);
    expect(again.container.querySelector('.paper-aged')).toBeNull();
    again.unmount();
    // The flag shows it again, on every screen
    fireEvent.click(flag());
    const tag = container.querySelector('.paper-aged');
    expect(tag.className).not.toContain('phone:hidden');
    expect(flag().getAttribute('aria-pressed')).toBe('true');
    expect(sessionStorage.getItem(GOAL_TAG_CLOSED_KEY)).toBeNull();
  });

  // 2 Jan 2027, the browser test run's finding 38: a visitor's goal is the owner's
  it('names the owner’s goal to a visitor, wrapping a long name', () => {
    const { tag, button, container, unmount } = show({ goals: [goal(1, 1, 3)], whose: 'Riley' });
    expect(tag.textContent).toContain('Riley’s next goal');
    expect(button.getAttribute('aria-label')).toBe('Riley’s next goal: 3 countries, 1 of 3 countries. Open Badges & Goals');
    expect(container.querySelector('[aria-label="Close: Riley’s next goal"]')).not.toBeNull();
    expect(container.querySelector('[aria-label="Riley’s next goal"]')).not.toBeNull();
    unmount();
    const long = show({ goals: [goal(1, 1, 3)], whose: 'Maximilianabartholomewina' });
    // The innermost span with the words
    const kicker = [...long.tag.querySelectorAll('span')].filter((s) => s.textContent === 'Maximilianabartholomewina’s next goal').at(-1);
    expect(kicker.className).toContain('[overflow-wrap:anywhere]');
    expect(kicker.className).toContain('min-w-0');
    long.unmount();
    // No owner's name: the map's
    expect(show({ goals: [goal(1, 1, 3)], whose: '' }).tag.textContent).toContain('This map’s next goal');
  });

  it('with no goal open, closes behind a badges stamp on wider screens only', () => {
    const { container } = show({ goals: [] });
    fireEvent.click(container.querySelector('[aria-label="Close: badges"]'));
    expect(container.querySelector('.paper-aged')).toBeNull();
    const stamp = container.querySelector('[aria-label="Badges"]');
    expect(stamp.parentElement.className).toContain('phone:hidden');
    expect(stamp.parentElement.className).not.toContain('nophone:hidden');
    fireEvent.click(stamp);
    expect(container.querySelector('.paper-aged').textContent).toContain('2 of 4 earned');
    expect(container.querySelector('[aria-label="Badges"]')).toBeNull();
  });
});
