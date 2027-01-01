import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import CelebrationOutline from '@/components/map/celebration/CelebrationOutline';
import { ANTARCTICA_POLAR } from '@/utils/map/antarcticaPolar';

describe('CelebrationOutline', () => {
  it('draws Antarctica as seen from above the South Pole, not the map’s flat strip', () => {
    const { container } = render(<CelebrationOutline code='AQ' name='Antarctica' />);
    const svg = container.querySelector('[data-celebration-outline="AQ"]');
    expect(svg).not.toBeNull();
    expect(svg.getAttribute('data-outline-detail')).toBe('polar');
    expect(svg.getAttribute('viewBox')).toBe(ANTARCTICA_POLAR.viewBox);
    expect(svg.querySelectorAll('path').length).toBe(ANTARCTICA_POLAR.paths.length);
  });

  it('is roughly round, as a view from the pole is, not a wide strip', () => {
    const [, , w, h] = ANTARCTICA_POLAR.viewBox.split(' ').map(Number);
    expect(w / h).toBeGreaterThan(0.8);
    expect(w / h).toBeLessThan(1.4);
  });

  it('pops up as it shows, but not when still (a landing times it)', () => {
    const popping = render(<CelebrationOutline code='FR' name='France' />).container.querySelector('[data-celebration-outline="FR"]');
    expect(popping.getAttribute('class')).toContain('motion-safe:animate-model-pop');
    const still = render(<CelebrationOutline code='FR' name='France' still />).container.querySelector('[data-celebration-outline="FR"]');
    expect(still.getAttribute('class')).not.toContain('animate-model-pop');
  });

  // 24 Dec 2026: a country waits for the plane to land in the map's plain land colour
  it('draws a pale outline in the map’s plain land colour, marked apart, with no code for a map design to colour', () => {
    const { container } = render(<CelebrationOutline code='FR' name='France' pale still />);
    expect(container.querySelector('[data-celebration-outline]')).toBeNull();
    const pale = container.querySelector('[data-celebration-outline-pale="FR"]');
    expect(pale.querySelector('g').getAttribute('class')).toBe('fill-map-land stroke-map-land-edge');
    expect(pale.querySelector('g').hasAttribute('data-code')).toBe(false);
    expect(pale.querySelectorAll('path').length).toBeGreaterThan(0);
  });

  // 24 Dec 2026: a place completed fills with gold to the top
  it('draws a gold outline, marked apart, with no code for a map design to colour', () => {
    const { container } = render(<CelebrationOutline code='FR' name='France' gold still />);
    expect(container.querySelector('[data-celebration-outline]')).toBeNull();
    const gold = container.querySelector('[data-celebration-outline-gold="FR"]');
    expect(gold.querySelector('g').getAttribute('class')).toBe('fill-poster-gold-light stroke-atlas-gold');
    expect(gold.querySelector('g').hasAttribute('data-code')).toBe(false);
    expect(render(<CelebrationOutline code='XN' name='North Pole' gold still />).container.firstChild).toBeNull();
  });

  // 1 Jan 2027, the browser test run's finding 7: "You visited the Canary Islands!" showed only
  // Lanzarote and Fuerteventura, though the map draws all seven
  it('draws all seven Canary Islands, pale, in their colour and gold', () => {
    for (const tone of ['pale', '', 'gold']) {
      const props = tone ? { [tone]: true } : {};
      const { container } = render(<CelebrationOutline code='IC' name='Canary Islands' still {...props} />);
      const outline = container.querySelector(`[data-celebration-outline${tone ? `-${tone}` : ''}="IC"]`);
      expect(outline.querySelectorAll('path'), tone || 'its colour').toHaveLength(7);
      // From El Hierro's west tip (887.4) to Lanzarote's east (913.8)
      const [x, , width] = outline.getAttribute('viewBox').split(' ').map(Number);
      expect(x).toBeLessThan(887.4);
      expect(x + width).toBeGreaterThan(913.8);
    }
  });

  it('draws no pale one for a place with no shape (its card shows once the plane lands)', () => {
    const { container } = render(<CelebrationOutline code='XN' name='North Pole' pale still />);
    expect(container.firstChild).toBeNull();
  });
});
