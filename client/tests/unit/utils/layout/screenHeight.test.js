import { afterEach, describe, expect, it } from 'vitest';
import { screenHeight } from '@/utils/layout/screenHeight';

// 19 Dec 2026: the passport book is sized by the screen's height with the browser's bars
// showing, so a phone's toolbar sliding away as the page scrolls doesn't move it
describe('screenHeight', () => {
  afterEach(() => {
    delete HTMLElement.prototype.offsetHeight;
  });

  it('measures 100svh on a probe, then takes the probe away', () => {
    let probe = null;
    Object.defineProperty(HTMLElement.prototype, 'offsetHeight', {
      configurable: true,
      get() {
        probe = this;
        return this.style.height === '100svh' ? 640 : 0;
      },
    });
    const before = document.body.childElementCount;
    expect(screenHeight()).toBe(640);
    expect(probe.style.visibility).toBe('hidden');
    expect(probe.style.position).toBe('absolute');
    expect(document.body.childElementCount).toBe(before);
  });

  it('is the window’s inner height where the browser doesn’t know svh', () => {
    expect(screenHeight()).toBe(window.innerHeight);
  });
});
