// A stand-in for the browser's IntersectionObserver (jsdom has none), for the scrapbook page's
// tests: `install()` puts it on the window, `reach(element)` says the element has come near the
// screen, `observed()` the elements watched now.
import { act } from '@testing-library/react';

const observers = new Set();

class FakeObserver {
  constructor(callback, options) {
    this.callback = callback;
    this.options = options;
    this.elements = new Set();
    observers.add(this);
  }

  observe(element) {
    this.elements.add(element);
  }

  unobserve(element) {
    this.elements.delete(element);
  }

  disconnect() {
    this.elements.clear();
    observers.delete(this);
  }
}

export function install() {
  observers.clear();
  window.IntersectionObserver = FakeObserver;
  globalThis.IntersectionObserver = FakeObserver;
}

export function uninstall() {
  observers.clear();
  delete window.IntersectionObserver;
  delete globalThis.IntersectionObserver;
}

/** Each observer watching `element` hears that it's near the screen. */
export function reach(element) {
  act(() => {
    for (const observer of [...observers]) {
      if (observer.elements.has(element)) observer.callback([{ target: element, isIntersecting: true }], observer);
    }
  });
}

export const observed = () => [...observers].flatMap((observer) => [...observer.elements]);
