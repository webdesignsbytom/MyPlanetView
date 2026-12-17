// The share dialog's picture of the map (17 Dec 2026, the user's design): utils/sharing/sharePicture.js
import { describe, expect, it } from 'vitest';
import { PICTURE_BOX, beenToCodes, litPlaces, pictureLand, picturePins } from '@/utils/sharing/sharePicture';
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import { projectToMap } from '@/utils/map/projection';

describe('litPlaces', () => {
  it('lights each place’s own shape, a UK nation as the UK, never Antarctica or an unknown code', () => {
    expect([...litPlaces(['FR', 'XE', 'XC', 'AQ', 'ZZZ'])].sort()).toEqual(['FR', 'GB']);
    expect(litPlaces(null).size).toBe(0);
  });

  it('lights a region by its own shape when it has one, else its country', () => {
    const lit = litPlaces(['XH']);
    expect(lit.size).toBe(1);
    expect(COUNTRY_SHAPES[[...lit][0]]).toBeTruthy();
  });
});

describe('pictureLand', () => {
  it('joins the lit places into one path and every other place but Antarctica into the other', () => {
    const land = pictureLand(['FR', 'IT']);
    expect(land.count).toBe(2);
    expect(land.lit).toBe([...COUNTRY_SHAPES.FR, ...COUNTRY_SHAPES.IT].join(' '));
    expect(land.rest).not.toContain(COUNTRY_SHAPES.FR[0]);
    expect(land.rest).toContain(COUNTRY_SHAPES.DE[0]);
    expect(land.rest).not.toContain(COUNTRY_SHAPES.AQ[0]);
  });

  it('with nothing been to, all the land is the rest', () => {
    const land = pictureLand([]);
    expect(land).toMatchObject({ lit: '', count: 0 });
    expect(land.rest.length).toBeGreaterThan(1000);
  });
});

describe('picturePins', () => {
  it('places each pin by the map’s projection, a bucket list tick marked, leaving out the far south', () => {
    const pins = picturePins([
      { id: 'a', latitude: 48.8584, longitude: 2.2945 },
      { id: 'b', latitude: 41.89, longitude: 12.49, bucketItemId: 'item-1' },
      { id: 'c', latitude: -89.99, longitude: 0 },
    ]);
    expect(pins.map((p) => p.id)).toEqual(['a', 'b']);
    expect(pins[0]).toMatchObject({ ...projectToMap(48.8584, 2.2945), bucket: false });
    expect(pins[1].bucket).toBe(true);
    for (const pin of pins) expect(pin.y).toBeGreaterThanOrEqual(PICTURE_BOX.y);
    expect(picturePins(null)).toEqual([]);
  });
});

describe('beenToCodes', () => {
  it('takes the places visited or lived in, never a wish', () => {
    expect(
      beenToCodes([
        { countryCode: 'FR', status: 'VISITED' },
        { countryCode: 'GB', status: 'LIVED' },
        { countryCode: 'JP', status: 'WANT_TO_GO' },
      ]),
    ).toEqual(['FR', 'GB']);
    expect(beenToCodes(undefined)).toEqual([]);
  });
});
