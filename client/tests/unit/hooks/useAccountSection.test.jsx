// The account section being read (src/hooks/useAccountSection.js; 19 Dec 2026, the account
// page's index)
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, render } from '@testing-library/react';
import useAccountSection, { goToAccountSection, HOLD_MS } from '@/hooks/useAccountSection';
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

// 21 Dec 2026: a jump made as the page opens landed on its card, then the sections above it
// filled in ("Your plan" alone about 1,200px) and pushed the card far off the screen
describe('goToAccountSection', () => {
  // The page's cards, "Your data" `cardTop` down the page; the page changing size is the
  // ResizeObserver's callback, run when the test says
  let cardTop = 4000;
  let changed = null;
  let observed = null;
  let disconnected = 0;

  function page({ reduced = true } = {}) {
    vi.useFakeTimers();
    cardTop = 4000;
    changed = null;
    observed = null;
    disconnected = 0;
    vi.stubGlobal(
      'ResizeObserver',
      class {
        // As a browser's: no callbacks once disconnected
        constructor(callback) {
          changed = () => {
            if (this.watching) callback([]);
          };
        }
        observe(element) {
          observed = element;
          this.watching = true;
        }
        disconnect() {
          disconnected += 1;
          this.watching = false;
        }
      },
    );
    vi.stubGlobal('matchMedia', (query) => ({ matches: reduced && query.includes('reduce') }));
    const { container } = render(
      <div data-account-layout=''>
        <section id='account-data'>
          <h2 id='account-data-heading' tabIndex={-1}>
            Your data
          </h2>
        </section>
      </div>,
    );
    const card = container.querySelector('#account-data');
    card.getBoundingClientRect = () => ({ top: cardTop - window.scrollY, bottom: 0, left: 0, right: 0, width: 0, height: 0 });
    card.scrollIntoView = vi.fn();
    return { card, layout: container.querySelector('[data-account-layout]') };
  }

  afterEach(() => {
    // Ends any hold a test left running
    window.dispatchEvent(new Event('wheel'));
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it('scrolls to the card, focuses its heading and keeps the card there as the page above it fills in', () => {
    const { card, layout } = page();
    goToAccountSection('data');
    expect(card.scrollIntoView).toHaveBeenCalledWith({ behavior: 'instant', block: 'start' });
    expect(document.activeElement.id).toBe('account-data-heading');
    expect(observed).toBe(layout);
    // The page changing size with the card where it was: left alone
    changed();
    expect(card.scrollIntoView).toHaveBeenCalledTimes(1);
    // "Your plan" fills in above it: back to the card, at once
    cardTop = 5200;
    changed();
    expect(card.scrollIntoView).toHaveBeenCalledTimes(2);
    expect(card.scrollIntoView).toHaveBeenLastCalledWith({ behavior: 'instant', block: 'start' });
  });

  it('follows a smooth jump smoothly while it is still going, then at once', () => {
    const { card } = page({ reduced: false });
    goToAccountSection('data');
    expect(card.scrollIntoView).toHaveBeenLastCalledWith({ behavior: 'smooth', block: 'start' });
    cardTop = 4500;
    changed();
    expect(card.scrollIntoView).toHaveBeenLastCalledWith({ behavior: 'smooth', block: 'start' });
    act(() => window.dispatchEvent(new Event('scrollend')));
    cardTop = 5000;
    changed();
    expect(card.scrollIntoView).toHaveBeenLastCalledWith({ behavior: 'instant', block: 'start' });
  });

  it('jumps at once when asked to, even with motion allowed, and holds the card at once', () => {
    const { card } = page({ reduced: false });
    goToAccountSection('data', { instant: true });
    expect(card.scrollIntoView).toHaveBeenLastCalledWith({ behavior: 'instant', block: 'start' });
    expect(document.activeElement.id).toBe('account-data-heading');
    cardTop = 4500;
    changed();
    expect(card.scrollIntoView).toHaveBeenLastCalledWith({ behavior: 'instant', block: 'start' });
  });

  it.each(['wheel', 'touchstart', 'keydown', 'pointerdown'])('lets go once the person moves on themselves (%s)', (type) => {
    const { card } = page();
    goToAccountSection('data');
    window.dispatchEvent(new Event(type));
    expect(disconnected).toBe(1);
    cardTop = 5200;
    changed();
    expect(card.scrollIntoView).toHaveBeenCalledTimes(1);
  });

  it(`lets go after ${HOLD_MS / 1000} seconds, and when another jump starts`, () => {
    const { card } = page();
    goToAccountSection('data');
    vi.advanceTimersByTime(HOLD_MS);
    expect(disconnected).toBe(1);
    cardTop = 5200;
    changed();
    expect(card.scrollIntoView).toHaveBeenCalledTimes(1);
    // A second jump ends the first's hold before starting its own
    goToAccountSection('data');
    goToAccountSection('data');
    expect(disconnected).toBe(2);
  });

  it('lets go once the card has left the page', () => {
    const { card } = page();
    goToAccountSection('data');
    card.remove();
    changed();
    expect(disconnected).toBe(1);
    expect(card.scrollIntoView).toHaveBeenCalledTimes(1);
  });
});
