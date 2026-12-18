// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { tickMapPin, tickMapView } from '@/utils/bucketList/tickMap';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';

const codes = (view) => view.places.map((p) => p.code);

describe('tickMapView', () => {
  it('has nothing to draw with no place, or one it doesn’t know', () => {
    expect(tickMapView('')).toBeNull();
    expect(tickMapView(null)).toBeNull();
    expect(tickMapView('ZZ')).toBeNull();
  });

  it('draws the country close up among its neighbours, itself last, never the far side of the world', () => {
    const view = tickMapView('FR');
    expect(view.places.at(-1)).toMatchObject({ code: 'FR', chosen: true });
    expect(view.places.filter((p) => p.chosen)).toHaveLength(1);
    expect(codes(view)).toEqual(expect.arrayContaining(['ES', 'DE', 'BE', 'IT', 'CH']));
    expect(codes(view)).not.toContain('AU');
    expect(codes(view)).not.toContain('US');
    // Each neighbour in its own pastel, its whole outline in one path
    for (const place of view.places) {
      expect(place.colour).toBeGreaterThanOrEqual(1);
      expect(place.colour).toBeLessThanOrEqual(7);
      expect(place.d.startsWith('M')).toBe(true);
    }
    expect(view.dot).toBeNull();
  });

  it('names the country in capitals under its pin, the box round its land', () => {
    const view = tickMapView('FR');
    const { pinX, pinY } = COUNTRY_BY_CODE.FR;
    expect(view.label.text).toBe('FRANCE');
    expect(view.label.x).toBe(pinX);
    expect(view.label.y).toBeGreaterThan(pinY);
    const { x, y, w, h } = view.box;
    expect(pinX).toBeGreaterThan(x);
    expect(pinX).toBeLessThan(x + w);
    expect(pinY).toBeGreaterThan(y);
    expect(pinY).toBeLessThan(y + h);
    expect(view.viewBox).toBe(`${x} ${y} ${w} ${h}`);
  });

  it('draws the UK’s nations on a map that splits it, the UK whole on one that doesn’t', () => {
    const split = tickMapView('XC', { splitUk: true });
    expect(split.places.at(-1)).toMatchObject({ code: 'XC', chosen: true });
    expect(codes(split)).toEqual(expect.arrayContaining(['XE', 'XW', 'XI']));
    expect(codes(split)).not.toContain('GB');
    const whole = tickMapView('GB');
    expect(whole.places.at(-1)).toMatchObject({ code: 'GB', chosen: true });
    expect(codes(whole)).not.toContain('XE');
  });

  it('marks a place with no shape of its own with a dot on its pin', () => {
    const view = tickMapView('MC');
    expect(view.places.some((p) => p.chosen)).toBe(false);
    expect(view.dot).toMatchObject({ x: COUNTRY_BY_CODE.MC.pinX, y: COUNTRY_BY_CODE.MC.pinY });
    expect(view.dot.r).toBeGreaterThan(0);
    // Its neighbour France is drawn round it
    expect(codes(view)).toContain('FR');
  });
});

describe('tickMapPin', () => {
  it('has no pin without a spot or a picture', () => {
    const view = tickMapView('FR');
    expect(tickMapPin(null, view)).toBeNull();
    expect(tickMapPin({ latitude: 48.8566, longitude: 2.3522 }, null)).toBeNull();
    expect(tickMapPin({ latitude: Number.NaN, longitude: 2 }, view)).toBeNull();
  });

  it('puts the pin’s point on the spot, in the country’s box, sized by the picture', () => {
    const view = tickMapView('FR');
    const pin = tickMapPin({ latitude: 48.8566, longitude: 2.3522 }, view);
    expect(pin.x).toBeGreaterThan(view.box.x);
    expect(pin.x).toBeLessThan(view.box.x + view.box.w);
    expect(pin.y).toBeGreaterThan(view.box.y);
    expect(pin.y).toBeLessThan(view.box.y + view.box.h);
    expect(pin.height).toBeCloseTo(view.box.h * 0.17);
  });
});
