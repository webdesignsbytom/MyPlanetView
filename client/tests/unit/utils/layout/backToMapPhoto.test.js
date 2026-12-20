// @vitest-environment node
// The banners back to the map's photo (src/utils/layout/backToMapPhoto.js; 20 Dec 2026, the user's
// wish: "use a image of a map")
import { describe, expect, it } from 'vitest';
import { BACK_TO_MAP_PHOTO, backToMapPicture } from '@/utils/layout/backToMapPhoto';

describe('the banners’ photo of a map', () => {
  // The banners have no credit line, so only a licence that asks for none; the credits page lists it
  it('needs no credit, and says where it is from', () => {
    expect(BACK_TO_MAP_PHOTO).toMatchObject({
      title: 'Top view of a compass on a map',
      author: 'Himesh Kumar Behera',
      licence: 'CC0',
      source: 'https://commons.wikimedia.org/wiki/File:Top_view_of_a_compass_on_a_map_(Unsplash).jpg',
    });
  });

  it('is built into the site at 960 and 1600 wide, the compass kept in view', () => {
    const { key, avif, webp, src, position } = backToMapPicture();
    expect(key).toBe('compass-map');
    expect(avif).toMatch(/assets\/backToMap\/compass-map-960\.avif 960w, .*assets\/backToMap\/compass-map-1600\.avif 1600w$/);
    expect(webp).toMatch(/assets\/backToMap\/compass-map-960\.webp 960w, .*assets\/backToMap\/compass-map-1600\.webp 1600w$/);
    expect(src).toMatch(/assets\/backToMap\/compass-map-1600\.webp$/);
    // The compass is on the photo's left
    expect(position).toBe('15% 50%');
    expect([avif, webp, src].join(' ')).not.toMatch(/local-media|postcardPhotos/);
  });
});
