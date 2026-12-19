import { describe, expect, it, vi } from 'vitest';
import { MEDAL_TIERS, loadMedalPicture, medalAspect, medalSvg, medalUrl } from '@/utils/achievements/medalArt';
import { MEDAL_ART } from '@/utils/constants/brandColours';

// The medals (19 Dec 2026, the user's report: "these medals are terrible"): one drawing, shown
// as a picture on the site and drawn on the share card's canvas
describe('medalSvg', () => {
  it('draws each metal in its own colours, from its glint to its shadow', () => {
    for (const tier of MEDAL_TIERS) {
      const svg = medalSvg(tier);
      for (const colour of Object.values(MEDAL_ART[tier])) expect(svg, tier).toContain(colour);
      // No other metal's colours in it
      for (const other of MEDAL_TIERS.filter((t) => t !== tier)) expect(svg, `${tier} not ${other}`).not.toContain(MEDAL_ART[other].mid);
    }
  });

  it('draws gold for a metal it doesn’t know', () => {
    expect(medalSvg('platinum')).toBe(medalSvg('gold'));
  });

  it('hangs the medal on a striped ribbon, or draws the disc alone', () => {
    const { edge, stripe, middle } = MEDAL_ART.ribbon;
    const hung = medalSvg('silver', { ribbon: true });
    for (const colour of [edge, stripe, middle]) expect(hung).toContain(colour);
    expect(hung).toContain("viewBox='0 0 240 334'");
    const disc = medalSvg('silver', { ribbon: false });
    expect(disc).not.toContain(middle);
    expect(disc).toContain("viewBox='12 107 228 228'");
    expect(medalAspect({ ribbon: true })).toBeCloseTo(240 / 334, 5);
    expect(medalAspect({ ribbon: false })).toBe(1);
  });

  it('is plain SVG with no words and nothing fetched, so it draws the same anywhere', () => {
    const svg = medalSvg('bronze');
    const doc = new DOMParser().parseFromString(svg, 'image/svg+xml');
    expect(doc.querySelector('parsererror')).toBeNull();
    expect(doc.documentElement.getAttribute('xmlns')).toBe('http://www.w3.org/2000/svg');
    expect(doc.querySelector('text')).toBeNull();
    expect(doc.querySelector('image')).toBeNull();
    // Every reference inside it is to its own parts
    for (const [, id] of svg.matchAll(/url\(#([a-z]+)\)/g)) expect(doc.getElementById(id), id).not.toBeNull();
    expect(svg).not.toMatch(/https?:\/\/(?!www\.w3\.org\/2000\/svg)/);
  });

  it('strikes a laurel wreath and a compass star, lit from the top left', () => {
    const doc = new DOMParser().parseFromString(medalSvg('gold'), 'image/svg+xml');
    // The wreath: two branches, each a stem and leaves in pairs with one at its tip
    const wreath = doc.getElementById('wreath');
    expect(wreath.querySelectorAll('path')).toHaveLength(2 * (1 + 7 * 2 + 1));
    // Shown three times: its shadow, its lit edge and itself
    expect(doc.querySelectorAll('use')).toHaveLength(3);
    // The star's north point: its west facet (towards the light) bright, its east one dark
    const { light, dark } = MEDAL_ART.gold;
    const north = [...doc.querySelectorAll('path')].filter((p) => p.getAttribute('d')?.startsWith('M120 215L120 178'));
    expect(north.map((p) => p.getAttribute('fill'))).toEqual([light, dark]);
  });
});

describe('medalUrl', () => {
  it('is the drawing as a data address, made once for each', () => {
    const url = medalUrl('gold');
    expect(url.startsWith('data:image/svg+xml;charset=utf-8,')).toBe(true);
    expect(decodeURIComponent(url.slice(url.indexOf(',') + 1))).toBe(medalSvg('gold'));
    expect(medalUrl('gold')).toBe(url);
    expect(medalUrl('gold', { ribbon: false })).not.toBe(url);
  });
});

describe('loadMedalPicture', () => {
  it('decodes the medal on its ribbon for a canvas', async () => {
    const decode = vi.fn().mockResolvedValue(undefined);
    vi.stubGlobal(
      'Image',
      class {
        decode = decode;
      },
    );
    const picture = await loadMedalPicture('bronze');
    expect(picture.src).toBe(medalUrl('bronze'));
    expect(decode).toHaveBeenCalled();
  });

  it('gives null where it can’t be made', async () => {
    vi.stubGlobal(
      'Image',
      class {
        decode() {
          return Promise.reject(new Error('no'));
        }
      },
    );
    await expect(loadMedalPicture('gold')).resolves.toBeNull();
    vi.stubGlobal('Image', class {});
    await expect(loadMedalPicture('gold')).resolves.toBeNull();
    vi.stubGlobal('Image', undefined);
    await expect(loadMedalPicture('gold')).resolves.toBeNull();
  });
});
