import { describe, expect, it } from 'vitest';
import { PICTURE_COLOURS, pastelFor, previewSvg, worldMapSvg } from '../src/utils/previewPicture.js';
import { previewWords } from '../src/utils/linkPreviews.js';
import { previewPng } from '../src/services/previews/previewImage.js';

const MAP_FACTS = { kind: 'map', name: 'Sam & Alex’s <travels>', countries: 3, continents: 2, photos: 0 };

describe('previewSvg', () => {
  it('is 1200 × 630 with the preview’s words, escaped', () => {
    const svg = previewSvg({ words: previewWords(MAP_FACTS), highlight: ['FR'] });
    expect(svg.startsWith('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630"')).toBe(true);
    expect(svg).toContain('>TRAVEL MAP<');
    expect(svg).toContain('>Sam &amp; Alex’s &lt;travels&gt;<');
    expect(svg).toContain('>3 countries · 2 continents<');
    expect(svg).toContain('>My Planet View<');
  });

  it('colours the places in their pastels, the UK’s nations and enclaves too, and skips places with no shape', () => {
    const svg = worldMapSvg(['FR', 'XE', 'LS', 'XN', 'FR']);
    expect(svg.match(/data-code="FR"/g)).toHaveLength(1);
    expect(svg).toContain(`fill="${pastelFor('FR')}" data-code="FR"`);
    expect(svg).toContain('data-code="XE"');
    expect(svg).toContain('data-code="LS"');
    // The North Pole is a point, not a shape
    expect(svg).not.toContain('data-code="XN"');
    // Enclaves stay holes in the country round them
    expect(svg).toContain('fill-rule="evenodd"');
    expect(worldMapSvg([])).not.toContain('data-code=');
  });

  it('a place keeps its pastel on every picture', () => {
    expect(pastelFor('FR')).toBe(pastelFor('FR'));
    expect(PICTURE_COLOURS.visits).toContain(pastelFor('IT'));
  });
});

describe('previewPng', () => {
  it('draws a PNG of 1200 × 630 with the site’s own fonts', async () => {
    const png = await previewPng({ kind: 'map', id: 'm1', facts: MAP_FACTS, highlight: ['FR', 'IT'] }, 'v1');
    expect([...png.subarray(0, 8)]).toEqual([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
    // IHDR: width and height, big-endian, at bytes 16 and 20
    expect(png.readUInt32BE(16)).toBe(1200);
    expect(png.readUInt32BE(20)).toBe(630);
    // Kept: the same picture again is the same buffer
    expect(await previewPng({ kind: 'map', id: 'm1', facts: MAP_FACTS, highlight: ['FR', 'IT'] }, 'v1')).toBe(png);
  });
});
