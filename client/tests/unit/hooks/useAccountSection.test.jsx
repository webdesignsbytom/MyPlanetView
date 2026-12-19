// The account section being read (src/hooks/useAccountSection.js; 19 Dec 2026, the account
// page's index)
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, render } from '@testing-library/react';
import useAccountSection from '@/hooks/useAccountSection';
import { ACCOUNT_SECTIONS } from '@/utils/account/accountSections';

// Each section's card, its top `offset` + 600px apart down a 900px window
let offset = 100;
function Cards() {
  const current = useAccountSection();
  return (
    <>
      <p data-current={current ?? ''} />
      {ACCOUNT_SECTIONS.map((section) => (
        <section key={section.id} id={`account-${section.id}`} />
      ))}
    </>
  );
}

afterEach(() => {
  vi.restoreAllMocks();
  offset = 100;
});

describe('useAccountSection', () => {
  it('follows the page as it scrolls, once a frame', () => {
    vi.spyOn(Element.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
      const index = ACCOUNT_SECTIONS.findIndex((section) => `account-${section.id}` === this.id);
      return { top: offset + index * 600, bottom: 0, left: 0, right: 0, width: 0, height: 0 };
    });
    // Frames run when the test says, as a browser runs them after the event
    const frames = [];
    vi.spyOn(window, 'requestAnimationFrame').mockImplementation((callback) => frames.push(callback));
    const nextFrame = () => act(() => frames.splice(0).forEach((callback) => callback()));
    Object.defineProperty(window, 'innerHeight', { configurable: true, value: 900 });
    const { container } = render(<Cards />);
    const current = () => container.querySelector('[data-current]').dataset.current;
    expect(current()).toBe('profile');
    offset = -1400;
    act(() => {
      window.dispatchEvent(new Event('scroll'));
      window.dispatchEvent(new Event('scroll'));
    });
    // Two scrolls, one frame
    expect(frames).toHaveLength(1);
    nextFrame();
    expect(current()).toBe('password');
    offset = -2500;
    act(() => window.dispatchEvent(new Event('resize')));
    nextFrame();
    expect(current()).toBe('plan');
  });
});
