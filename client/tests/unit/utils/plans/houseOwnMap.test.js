// The "make a map like this of your own" advert's example map and fit (31 Dec 2026):
// src/utils/plans/houseOwnMap.js
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { COUNTRIES } from '@/utils/map/countries';
import { homeHeroTickets } from '@/utils/data/homeData';
import { HOUSE_CARDS } from '@/utils/plans/houseCards';
import {
  OWN_MAP_ASPECT,
  OWN_MAP_DROPS,
  OWN_MAP_GROUPS,
  OWN_MAP_PHOTOS,
  OWN_MAP_SPAN,
  OWN_MAP_VIEW,
  OWN_MAP_VISITED,
  ownMapFill,
  ownMapPhotoWidth,
  ownMapPlace,
  ownMapRoomMin,
  ownMapSea,
  ownMapShade,
  ownMapShows,
  ownMapSpot,
  ownMapStarSize,
} from '@/utils/plans/houseOwnMap';

const CLIENT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../..');

describe('the example map', () => {
  it('draws the home page’s world: its box, and a picture for each group of countries coloured in', () => {
    expect(OWN_MAP_VIEW).toEqual({ x: 0, y: 10, width: 2000, height: 840 });
    const homeWorld = fs.readFileSync(path.join(CLIENT, 'src/assets/home/world-land.svg'), 'utf8');
    expect(homeWorld).toContain('viewBox="0 10 2000 840"');
    for (const group of OWN_MAP_GROUPS) {
      const name = group === 6 ? 'own-map-visit-6.svg' : `world-visit-${group}.svg`;
      expect(fs.existsSync(path.join(CLIENT, `src/assets/home/${name}`)), name).toBe(true);
    }
    // The lavender the advert's own (Mexico): the home page has none
    expect(OWN_MAP_GROUPS).toContain(6);
    expect(fs.existsSync(path.join(CLIENT, 'src/assets/home/world-visit-6.svg'))).toBe(false);
  });

  it('stars each country been to at its pin, the map’s own', () => {
    for (const { code, x, y } of OWN_MAP_VISITED) {
      const country = COUNTRIES.find((place) => place.code === code);
      expect(country, code).toBeTruthy();
      expect([x, y], code).toEqual([country.pinX, country.pinY]);
    }
  });

  it('keeps five photos, each beside a country been to, on the map (31 Dec 2026: "have a couple more photos")', () => {
    expect(OWN_MAP_PHOTOS.map(({ code }) => code)).toEqual(['FR', 'MA', 'EG', 'SR', 'MX']);
    expect(new Set(OWN_MAP_PHOTOS.map(({ id }) => id)).size).toBe(OWN_MAP_PHOTOS.length);
    const visited = new Set(OWN_MAP_VISITED.map(({ code }) => code));
    for (const photo of OWN_MAP_PHOTOS) {
      expect(visited.has(photo.code), photo.id).toBe(true);
      expect(fs.existsSync(path.join(CLIENT, `src/assets/houseCards/photos/${photo.id}-300.webp`)), photo.id).toBe(true);
      const spot = ownMapSpot(photo);
      expect(spot.x).toBeGreaterThan(0);
      expect(spot.x).toBeLessThan(1);
      expect(spot.y).toBeGreaterThan(0);
      expect(spot.y).toBeLessThan(1);
    }
  });

  it('gives the card the home page’s lines of what the site does, but the free one, which its info says', () => {
    expect(HOUSE_CARDS.ownMap.ownMapFill.points).toEqual(homeHeroTickets.filter(({ id }) => id !== 'free').map(({ stub, line }) => ({ stub, line })));
    expect(HOUSE_CARDS.ownMap.info).toContain('Free, with nothing to install.');
  });
});

describe('ownMapPlace', () => {
  it('draws the whole world as big as the room takes it, in its middle', () => {
    // A room wider than the world: as tall as the room
    expect(ownMapPlace({ left: 10, top: 20, width: 600, height: 100 })).toEqual({ left: 10 + Math.round((600 - 100 * OWN_MAP_ASPECT) / 2), top: 20, width: Math.round(100 * OWN_MAP_ASPECT), height: 100 });
    // A room taller than the world: as wide as the room, never wider
    expect(ownMapPlace({ left: 0, top: 0, width: 400, height: 400 })).toEqual({ left: 0, top: Math.round((400 - 400 / OWN_MAP_ASPECT) / 2), width: 400, height: Math.round(400 / OWN_MAP_ASPECT) });
  });

  it('runs from edge to edge of the box past the room’s padding where it’s allowed', () => {
    const place = ownMapPlace({ left: 30, top: 0, width: 500, height: 400 }, 560);
    expect(place.width).toBe(560);
    expect(place.left).toBe(0);
  });
});

describe('ownMapFill', () => {
  // 31 Dec 2026, the user: "have the map fill the container"
  it('keeps every country coloured in and every photo inside the part that always shows', () => {
    const left = OWN_MAP_SPAN.x;
    const right = OWN_MAP_SPAN.x + OWN_MAP_SPAN.width;
    for (const { code, x } of OWN_MAP_VISITED) {
      expect(x, code).toBeGreaterThan(left + 20);
      expect(x, code).toBeLessThan(right - 20);
    }
    // Australia whole, to its east coast (about 1,805 across)
    expect(right).toBeGreaterThan(1850);
    // A photo at its biggest beside the map (0.075 of its width), half each side of its spot
    const half = (0.075 * OWN_MAP_VIEW.width) / 2;
    for (const { id, x } of OWN_MAP_PHOTOS) {
      expect(x - half, id).toBeGreaterThan(left);
      expect(x + half, id).toBeLessThan(right);
    }
  });

  it('draws the map as big as the part that always shows lets it, from the box’s top, that part centred across', () => {
    const fill = ownMapFill({ width: 1440, height: 900 });
    expect(fill.width).toBe(Math.round((1440 * OWN_MAP_VIEW.width) / OWN_MAP_SPAN.width));
    expect(fill.height).toBe(Math.round(fill.width / OWN_MAP_ASPECT));
    expect(fill.top).toBe(0);
    // The span's ends at the box's edges
    const spanLeft = fill.left + ((OWN_MAP_SPAN.x - OWN_MAP_VIEW.x) / OWN_MAP_VIEW.width) * fill.width;
    expect(Math.abs(spanLeft)).toBeLessThan(1.5);
    expect(Math.abs(spanLeft + (OWN_MAP_SPAN.width / OWN_MAP_VIEW.width) * fill.width - 1440)).toBeLessThan(1.5);
  });

  it('never draws it taller than the box', () => {
    const fill = ownMapFill({ width: 1200, height: 600 });
    expect(fill.height).toBe(600);
    expect(fill.width).toBe(Math.round(600 * OWN_MAP_ASPECT));
  });
});

describe('ownMapShade', () => {
  it('brings the deep blue in over the map just above the words, from the map’s own colours', () => {
    expect(ownMapShade(600, 900)).toBe('linear-gradient(to bottom, transparent 546px, color-mix(in srgb, var(--map-sea-deep) 85%, transparent) 645px)');
    expect(ownMapShade(600, 900)).not.toMatch(/#|\brgba?\(|hsl/);
  });
});

describe('the land not been to', () => {
  it('is a dark green, the site’s own, not the map’s cream (31 Dec 2026: "change the countries from white to a darker green")', () => {
    const css = fs.readFileSync(path.join(CLIENT, 'src/styles/houseOwnMap.css'), 'utf8');
    const land = css.match(/\.own-map-fill \.own-map-land \{([^}]+)\}/)[1];
    expect(land).toContain('background-color: var(--poster-green);');
  });
});

describe('ownMapSea', () => {
  const place = { left: 0, top: 100, width: 560, height: 235 };
  // The map page's mid blue round the map, not its light open sea (31 Dec 2026: "have a darker blue sea")
  it('deepens above and under the map in a column, under it in a row, from the darker blue', () => {
    expect(ownMapSea(place, 'column')).toBe('linear-gradient(to bottom, var(--map-sea-deep), var(--map-sea-mid) 124px, var(--map-sea-mid) 253px, var(--map-sea-deep) 429px)');
    expect(ownMapSea(place, 'row')).toBe('linear-gradient(to bottom, var(--map-sea-mid) 253px, var(--map-sea-deep) 429px)');
    expect(ownMapSea(place, 'row')).not.toMatch(/var\(--map-sea\)/);
  });

  it('deepens beside the map in a strip and a slim one', () => {
    expect(ownMapSea({ left: 12, top: 30, width: 344, height: 145 }, 'strip')).toBe('linear-gradient(to right, var(--map-sea-mid) 253px, var(--map-sea-deep) 443px)');
    expect(ownMapSea({ left: 5, top: 5, width: 190, height: 80 }, 'slim')).toContain('to right');
  });

  it('uses only the map’s own sea colours', () => {
    expect(ownMapSea(place, 'column')).not.toMatch(/#|rgb|hsl/);
  });
});

describe('the marks’ sizes', () => {
  it('stars the countries where the map is big enough, about the map page’s size', () => {
    expect(ownMapStarSize(399)).toBe(0);
    expect(ownMapStarSize(400)).toBe(8);
    expect(ownMapStarSize(745)).toBe(10);
    expect(ownMapStarSize(2000)).toBe(18);
  });

  it('keeps the photos where they’d be big enough to see', () => {
    expect(ownMapPhotoWidth(500)).toBe(0);
    expect(ownMapPhotoWidth(560)).toBe(42);
    expect(ownMapPhotoWidth(2000)).toBe(96);
  });
});

describe('the parts it leaves out', () => {
  it('leaves the lines of what the site does out first, then the small title, then what it is', () => {
    expect(OWN_MAP_DROPS.column).toEqual(['points', 'kicker', 'info']);
    expect(OWN_MAP_DROPS.row).toEqual(['points', 'kicker', 'info']);
    expect(OWN_MAP_DROPS.strip).toEqual(['kicker', 'info']);
    expect(OWN_MAP_DROPS.slim).toEqual(['kicker', 'info']);
  });

  it('says what shows after some are left out, the hook and the button always', () => {
    expect(ownMapShows('column', 0, 'points')).toBe(true);
    expect(ownMapShows('column', 1, 'points')).toBe(false);
    expect(ownMapShows('column', 2, 'kicker')).toBe(false);
    expect(ownMapShows('column', 2, 'info')).toBe(true);
    expect(ownMapShows('slim', 2, 'info')).toBe(false);
    expect(ownMapShows('slim', 9, 'hook')).toBe(true);
  });

  it('keeps the map at least about a stamp’s height, a slim one’s as tall as its row', () => {
    expect(ownMapRoomMin(1)).toBe(90);
    expect(ownMapRoomMin(0.62)).toBe(56);
    expect(ownMapRoomMin(1, 'slim')).toBe(36);
  });
});
