import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, render } from '@testing-library/react';
import StringsPicture from '@/components/map/StringsPicture';
import { PICTURE_PLACES, PICTURE_STRINGS } from '@/utils/map/stringsPicture';
import { pictureLand } from '@/utils/sharing/sharePicture';

// Its frame's size, as the browser would measure it (jsdom lays nothing out)
function sized(width, height) {
  return vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockReturnValue({ width, height, top: 0, left: 0, right: width, bottom: height, x: 0, y: 0 });
}
const shapeOf = (container) => {
  const [, , width, height] = container.querySelector('svg').getAttribute('viewBox').split(' ').map(Number);
  return width / height;
};

afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

// 19 Dec 2026, the user's design and words: "a image of a map with a few strings across it inside
// the panel on the left hand side", "it just needs to be a good looking image of a few countries
// joined by strings"
describe('StringsPicture', () => {
  it('draws the world with a few countries lit and joined by strings, decorative', () => {
    sized(440, 620);
    const { container } = render(<StringsPicture kind='VISITED' />);
    const frame = container.firstChild;
    expect(frame.getAttribute('aria-hidden')).toBe('true');
    expect(frame.getAttribute('data-strings-picture')).toBe('VISITED');
    const land = pictureLand(PICTURE_PLACES);
    expect(frame.querySelector('[data-picture-land]').getAttribute('d')).toBe(land.rest);
    const lit = frame.querySelector('[data-picture-lit]');
    expect(lit.getAttribute('d')).toBe(land.lit);
    expect(lit.getAttribute('data-picture-lit')).toBe(String(PICTURE_PLACES.length));
    // The map's own drawing of them, without the map's marks
    const strings = frame.querySelector('[data-picture-strings]');
    // A group for each string, then one for their pins
    expect(strings.querySelectorAll(':scope > g')).toHaveLength(PICTURE_STRINGS.length + 1);
    expect(frame.querySelector('[data-string]')).toBeNull();
    // Its strokes the same pixels at any size, and its pins' rims cream on the navy
    const svg = frame.querySelector('svg');
    expect(svg.getAttribute('class')).toContain('[&_path]:[vector-effect:non-scaling-stroke]');
    expect(svg.getAttribute('class')).toContain('[--map-edge:var(--atlas-cream)]');
  });

  // So a colour chosen in the panel shows here at once
  it('draws them in the chosen kind’s colours', () => {
    sized(440, 620);
    const { container, rerender } = render(<StringsPicture kind='VISITED' />);
    const thread = () => container.querySelector('[data-picture-strings] path').getAttribute('class');
    expect(thread()).toContain('stroke-map-string ');
    rerender(<StringsPicture kind='PLANNED' />);
    expect(thread()).toContain('stroke-map-plan-string');
    expect(container.firstChild.getAttribute('data-strings-picture')).toBe('PLANNED');
  });

  it('frames them in its own shape, as it changes', () => {
    const size = sized(440, 620);
    let watch;
    vi.stubGlobal(
      'ResizeObserver',
      class {
        constructor(callback) {
          watch = callback;
        }
        observe() {}
        disconnect() {}
      },
    );
    const { container } = render(<StringsPicture kind='VISITED' />);
    expect(shapeOf(container)).toBeCloseTo(440 / 620, 2);
    // A phone's strip under the title
    size.mockReturnValue({ width: 360, height: 160, top: 0, left: 0, right: 360, bottom: 160, x: 0, y: 0 });
    act(() => watch());
    expect(shapeOf(container)).toBeCloseTo(360 / 160, 2);
  });
});
