// @vitest-environment node
// The banners back to the map's photo (src/utils/layout/backToMapPhoto.js; 20 Dec 2026, the user's
// wish: "use a image of a map")
import { describe, expect, it } from 'vitest';
import { BACK_TO_MAP_PHOTO, USA_LANDMARKS_MAP_PHOTO, backToMapPicture, usaLandmarksPicture } from '@/utils/layout/backToMapPhoto';

describe('the banners’ photo of a map', () => {
  // The banners have no credit line: since 21 Dec 2026 (the user's wish) the picture is the site's
  // own world map in the starry night style, ours, so it needs none; the credits page lists it
  it('is our own picture of the map, needing no credit', () => {
    expect(BACK_TO_MAP_PHOTO).toMatchObject({
      title: 'The world on My Planet View in the starry night style, each country in its own language',
      author: 'My Planet View',
      licence: 'All rights reserved',
      ours: true,
    });
    expect(BACK_TO_MAP_PHOTO.source).toBeUndefined();
  });

  it('is built into the site at 960 and 1600 wide, its middle kept in view', () => {
    const { key, avif, webp, src, position } = backToMapPicture();
    expect(key).toBe('world-map');
    expect(avif).toMatch(/assets\/backToMap\/world-map-960\.avif 960w, .*assets\/backToMap\/world-map-1600\.avif 1600w$/);
    expect(webp).toMatch(/assets\/backToMap\/world-map-960\.webp 960w, .*assets\/backToMap\/world-map-1600\.webp 1600w$/);
    expect(src).toMatch(/assets\/backToMap\/world-map-1600\.webp$/);
    // A part narrower than the map keeps its middle, Europe and Africa
    expect(position).toBe('50% 50%');
    expect([avif, webp, src].join(' ')).not.toMatch(/local-media|postcardPhotos/);
  });

  // The daily landmark's banner (21 Dec 2026, the user's wish): the United States' map with its
  // landmark models, a screenshot of the site, ours
  it('gives the daily landmark’s banner the United States’ map, ours', () => {
    expect(USA_LANDMARKS_MAP_PHOTO).toMatchObject({
      title: 'The United States on My Planet View, its states and landmark models',
      author: 'My Planet View',
      licence: 'All rights reserved',
      ours: true,
    });
    expect(USA_LANDMARKS_MAP_PHOTO.source).toBeUndefined();
  });

  it('builds the United States’ map in at 960 and its own width, the lower 48 kept in view', () => {
    const { key, avif, webp, src, position } = usaLandmarksPicture();
    expect(key).toBe('united-states-landmarks-map');
    expect(avif).toMatch(/assets\/backToMap\/united-states-landmarks-map-960\.avif 960w, .*assets\/backToMap\/united-states-landmarks-map-1485\.avif 1485w$/);
    expect(webp).toMatch(/assets\/backToMap\/united-states-landmarks-map-960\.webp 960w, .*assets\/backToMap\/united-states-landmarks-map-1485\.webp 1485w$/);
    expect(src).toMatch(/assets\/backToMap\/united-states-landmarks-map-1485\.webp$/);
    // Alaska and Hawaii's boxes, on the map's left, go first when the banner's part is narrower
    expect(position).toBe('85% 50%');
  });
});
