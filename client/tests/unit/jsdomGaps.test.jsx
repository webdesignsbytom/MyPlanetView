import React from 'react';
import { Blob as NodeBlob, resolveObjectURL } from 'node:buffer';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';

// tests/unit/jsdomGaps.js, loaded by setup.js before React DOM
describe('what the tests’ jsdom is given that a browser has', () => {
  it('has an AnimationEvent, carrying its animation’s name and time', () => {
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

  it('gives a picked file an address holding its own bytes and type, which can be let go', async () => {
    const file = new File(['hello'], 'a.jpg', { type: 'image/jpeg' });
    const url = URL.createObjectURL(file);
    expect(url).toMatch(/^blob:nodedata:/);
    const held = resolveObjectURL(url);
    expect(held.type).toBe('image/jpeg');
    expect(await held.text()).toBe('hello');
    URL.revokeObjectURL(url);
    expect(resolveObjectURL(url)).toBeUndefined();
  });

  it('lets an element scroll itself, by options or by numbers, as a browser does', () => {
    const box = document.createElement('div');
    expect(() => box.scrollTo({ top: 40, behavior: 'smooth' })).not.toThrow();
    expect(() => box.scrollTo(0, 12)).not.toThrow();
    expect(() => box.scrollTo()).not.toThrow();
    // A spy on one element still takes the call
    const spied = document.createElement('div');
    spied.scrollTo = vi.fn();
    spied.scrollTo({ top: 5 });
    expect(spied.scrollTo).toHaveBeenCalledWith({ top: 5 });
  });

  it('still takes Node’s own Blob as it did', () => {
    const url = URL.createObjectURL(new NodeBlob(['x']));
    expect(url).toMatch(/^blob:nodedata:/);
    URL.revokeObjectURL(url);
  });
});
