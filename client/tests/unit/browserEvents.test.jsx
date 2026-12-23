import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';

// tests/unit/browserEvents.js, loaded by setup.js before React DOM
describe('the tests’ browser events', () => {
  it('has an AnimationEvent, as a browser does, carrying its animation’s name and time', () => {
    const event = new window.AnimationEvent('animationend', { bubbles: true, animationName: 'fade', elapsedTime: 0.4 });
    expect(event).toBeInstanceOf(window.Event);
    expect(event.type).toBe('animationend');
    expect(event.bubbles).toBe(true);
    expect(event.animationName).toBe('fade');
    expect(event.elapsedTime).toBe(0.4);
    expect(new window.AnimationEvent('animationstart').animationName).toBe('');
  });

  it('lets React hear an animation’s end, as it does in a browser', () => {
    const ended = vi.fn();
    const { container } = render(<div onAnimationEnd={ended} />);
    fireEvent.animationEnd(container.firstChild);
    expect(ended).toHaveBeenCalledTimes(1);
  });
});
