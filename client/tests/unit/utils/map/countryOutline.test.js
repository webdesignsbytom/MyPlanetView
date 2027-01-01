// @vitest-environment node
// A place's outline on its own (src/utils/map/countryOutline.js; 24 Nov 2026, the user's wish:
// the celebration shows the country's outline above its models).
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { countryOutline, DETAIL_BELOW } from '@/utils/map/countryOutline';
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import BALI_DETAIL from '@/utils/map/detailShapes/XB.js';
import CANARIES_DETAIL from '@/utils/map/detailShapes/IC.js';

// A path's points ("M x y x y … Z")
const points = (paths) => paths.join(' ').match(/-?\d+(?:\.\d+)?/g).length / 2;

const box = (viewBox) => {
  const [x, y, width, height] = viewBox.split(' ').map(Number);
  return { x, y, width, height };
};

describe('countryOutline', () => {
  it('is the map’s own shapes, boxed for a viewBox with a little room round them', () => {
    const spain = countryOutline('ES');
    expect(spain.paths.every((d) => COUNTRY_SHAPES.ES.includes(d))).toBe(true);
    const b = box(spain.viewBox);
    // Iberia and the Balearics: a small part of the 2000-wide map
    expect(b.x).toBeGreaterThan(900);
    expect(b.x + b.width).toBeLessThan(1050);
  });

  // 24 Nov 2026, the user's wish: "just the main country outline, not the little outlying areas"
  it('is the main country alone, never its little or far-flung islands', () => {
    // France: the mainland, not Corsica, Saint Pierre and Miquelon or the Kerguelen Islands
    const france = countryOutline('FR');
    expect(france.paths).toHaveLength(1);
    expect(box(france.viewBox).x).toBeGreaterThan(950);
    expect(box(france.viewBox).width).toBeLessThan(80);
    // Chile without Easter Island, far out in the Pacific
    expect(box(countryOutline('CL').viewBox).x).toBeGreaterThan(540);
    // Great Britain and Northern Ireland, not the Hebrides or Shetland
    expect(countryOutline('GB').paths).toHaveLength(2);
  });

  it('keeps the big islands that are the country itself', () => {
    // Italy with Sicily and Sardinia; New Zealand's two islands; Japan's four
    expect(countryOutline('IT').paths).toHaveLength(3);
    expect(countryOutline('NZ').paths).toHaveLength(2);
    expect(countryOutline('JP').paths).toHaveLength(4);
    // Indonesia's big islands joining one by one
    const indonesia = countryOutline('ID');
    expect(indonesia.paths.length).toBeGreaterThanOrEqual(5);
    expect(indonesia.paths.length).toBeLessThan(COUNTRY_SHAPES.ID.length / 2);
    expect(box(indonesia.viewBox).width).toBeGreaterThan(250);
  });

  // 1 Jan 2027, the browser test run's finding 7: the Canary Islands' celebration showed only
  // Lanzarote and Fuerteventura, the sea to Gran Canaria wider than half their box
  describe('an archipelago of islands much the same size comes whole', () => {
    it('is all seven Canary Islands, from El Hierro and La Palma in the west to Lanzarote', () => {
      const canaries = countryOutline('IC');
      expect(canaries.paths).toEqual(COUNTRY_SHAPES.IC);
      expect(canaries.paths).toHaveLength(7);
      const b = box(canaries.viewBox);
      // El Hierro's west tip is at 887.4, La Palma's at 888.6; Lanzarote's east at 913.8
      expect(b.x).toBeLessThan(887.4);
      expect(b.x + b.width).toBeGreaterThan(913.8);
    });

    it('is all seven in the Canaries’ detailed outline too, the one the celebration draws', () => {
      const canaries = countryOutline('IC', { shapes: CANARIES_DETAIL });
      expect(canaries.wantsDetail).toBe(true);
      expect(canaries.paths).toHaveLength(7);
      expect(box(canaries.viewBox).x).toBeLessThan(887.4);
      expect(box(canaries.viewBox).width).toBeGreaterThan(26);
    });

    it.each([
      // Cape Verde's ten, not the islet too small to see
      ['CV', 10],
      ['KM', 3],
      ['XZ', 9],
      ['ST', 2],
      ['AG', 2],
      ['VI', 3],
      ['GD', 2],
      ['VC', 3],
    ])('is %s’s islands, %i of them', (code, islands) => {
      expect(countryOutline(code).paths).toHaveLength(islands);
    });

    it('is the Azores’ nine, Flores and Corvo in the west too', () => {
      const azores = box(countryOutline('XZ').viewBox);
      expect(azores.x).toBeLessThan(823);
      expect(azores.width).toBeGreaterThan(30);
    });

    it('is both halves of Malaysia: the peninsula with Kuala Lumpur, and Borneo’s', () => {
      const malaysia = countryOutline('MY');
      expect(malaysia.paths).toHaveLength(2);
      expect(box(malaysia.viewBox).x).toBeLessThan(1555);
    });

    it('still leaves out an archipelago’s far-flung islands: the Seychelles’ Aldabra, Kiribati past the 180° line', () => {
      // The inner islands round Mahé, not Aldabra about 1,000 km south-west
      expect(box(countryOutline('SC').viewBox).x).toBeGreaterThan(1290);
      expect(countryOutline('KI').paths).toHaveLength(1);
      // The Maldives' and Micronesia's atolls are too far apart beside their size to join
      expect(countryOutline('MV').paths).toHaveLength(1);
      expect(countryOutline('FM').paths).toHaveLength(1);
    });
  });

  it('leaves out what lands elsewhere past the 180° line: Russia’s Chukotka tip, the far Aleutians', () => {
    const russia = box(countryOutline('RU').viewBox);
    expect(russia.x).toBeGreaterThan(1000);
    const usa = box(countryOutline('US').viewBox);
    // The mainland and Alaska, not the Aleutians beyond 180° at the map's far east
    expect(usa.x + usa.width).toBeLessThan(800);
  });

  it('draws a UK nation from its own shapes', () => {
    const scotland = countryOutline('XC');
    expect(scotland.paths.length).toBeGreaterThan(0);
    expect(box(scotland.viewBox).width).toBeLessThan(60);
  });

  it('is nothing for a place with no shape: a micro-state’s dot, a pole', () => {
    expect(countryOutline('MC')).toBeNull();
    expect(countryOutline('XN')).toBeNull();
    expect(countryOutline('ZZ')).toBeNull();
  });
});

// 17 Dec 2026, the user's report: Bali in the celebration was a jagged polygon of 9 points (41
// on the map zoomed in). A small place is drawn from its detailed outline; a big one keeps the
// usual (the user's decision: "big countries dont need a complex outline").
describe('a small place’s detailed outline', () => {
  it('is wanted by a place under DETAIL_BELOW map units across, never a big country', () => {
    expect(DETAIL_BELOW).toBe(60);
    for (const code of ['XB', 'CY', 'JM', 'MT', 'LK', 'XH', 'IS', 'GB']) expect(countryOutline(code).wantsDetail, code).toBe(true);
    for (const code of ['FR', 'ES', 'IT', 'US', 'RU', 'CA', 'AU', 'ID']) expect(countryOutline(code).wantsDetail, code).toBe(false);
  });

  it('is drawn from the paths given, its main land picked as the usual outline’s is', () => {
    const usual = countryOutline('XB');
    const detailed = countryOutline('XB', { shapes: BALI_DETAIL });
    expect(points(usual.paths)).toBe(9);
    expect(points(detailed.paths)).toBeGreaterThan(30);
    // Bali alone, not the little islands off it (Nusa Penida and the rest): the same box, near enough
    const [a, b] = [box(usual.viewBox), box(detailed.viewBox)];
    expect(Math.abs(a.x - b.x)).toBeLessThan(0.5);
    expect(Math.abs(a.width - b.width)).toBeLessThan(1);
  });
});

// The outlines fetched are kept for the visit (module variables): a fresh module each test
describe('bestCountryOutline and preloadOutlineDetail', () => {
  let outlines;
  let detail;
  beforeEach(async () => {
    vi.resetModules();
    outlines = await import('@/utils/map/countryOutline');
    detail = await import('@/utils/map/detailedOutlines');
  });

  it('is the usual outline until the detailed one is fetched, then the detailed one', async () => {
    const before = outlines.bestCountryOutline('XB');
    expect(before.detailed).toBeUndefined();
    expect(points(before.paths)).toBe(9);
    await outlines.preloadOutlineDetail('XB');
    const after = outlines.bestCountryOutline('XB');
    expect(after.detailed).toBe(true);
    expect(after.paths).toEqual(outlines.countryOutline('XB', { shapes: BALI_DETAIL }).paths);
  });

  it('never fetches a big country’s, nor a place with no shape', async () => {
    await outlines.preloadOutlineDetail('FR');
    await outlines.preloadOutlineDetail('MC');
    expect(detail.keptDetailedOutline('FR')).toBeNull();
    expect(detail.keptDetailedOutline('MC')).toBeNull();
    expect(outlines.bestCountryOutline('FR').detailed).toBeUndefined();
  });
});
