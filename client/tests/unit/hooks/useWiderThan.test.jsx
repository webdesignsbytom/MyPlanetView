// Whether an element is at least so wide (src/hooks/useWiderThan.js; 22 Dec 2026, the photo
// album's list: its columns only where the gallery has room)
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, render } from '@testing-library/react';
import useWiderThan from '@/hooks/useWiderThan';

function Box() {
  const [ref, wide] = useWiderThan(760);
  return <div ref={ref} data-wide={String(wide)} />;
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('useWiderThan', () => {
  it('is false until measured, and where the browser has no ResizeObserver', () => {
    vi.stubGlobal('ResizeObserver', undefined);
    const { container } = render(<Box />);
    expect(container.firstChild.getAttribute('data-wide')).toBe('false');
  });

  it('follows the element’s width as it changes, and stops watching when it goes', () => {
    const watchers = [];
    vi.stubGlobal(
      'ResizeObserver',
      class {
        constructor(callback) {
          this.callback = callback;
          this.disconnect = vi.fn();
          watchers.push(this);
        }
        observe() {}
      },
    );
    const { container, unmount } = render(<Box />);
    const box = container.firstChild;
    const [watcher] = watchers;
    act(() => watcher.callback([{ contentRect: { width: 900 } }]));
    expect(box.getAttribute('data-wide')).toBe('true');
    act(() => watcher.callback([{ contentRect: { width: 759 } }]));
    expect(box.getAttribute('data-wide')).toBe('false');
    act(() => watcher.callback([{ contentRect: { width: 760 } }]));
    expect(box.getAttribute('data-wide')).toBe('true');
    unmount();
    expect(watcher.disconnect).toHaveBeenCalled();
  });
});
