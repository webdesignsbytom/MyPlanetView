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
  OWN_MAP_VIEW,
  OWN_MAP_VISITED,
  ownMapPhotoWidth,
  ownMapPlace,
  ownMapRoomMin,
  ownMapSea,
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
    for (const group of OWN_MAP_GROUPS) expect(fs.existsSync(path.join(CLIENT, `src/assets/home/world-visit-${group}.svg`)), `world-visit-${group}`).toBe(true);
    expect(fs.existsSync(path.join(CLIENT, 'src/assets/home/world-visit-6.svg'))).toBe(false);
  });

  it('stars each country been to at its pin, the map’s own', () => {
    for (const { code, x, y } of OWN_MAP_VISITED) {
      const country = COUNTRIES.find((place) => place.code === code);
      expect(country, code).toBeTruthy();
      expect([x, y], code).toEqual([country.pinX, country.pinY]);
    }
  });

  it('keeps each photo beside a country been to, on the map', () => {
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

describe('ownMapSea', () => {
  const place = { left: 0, top: 100, width: 560, height: 235 };
  it('deepens above and under the map in a column, under it in a row', () => {
    expect(ownMapSea(place, 'column')).toBe('linear-gradient(to bottom, var(--map-sea-deep), var(--map-sea-mid) 53px, var(--map-sea) 182px, var(--map-sea) 253px, var(--map-sea-mid) 382px, var(--map-sea-deep))');
    expect(ownMapSea(place, 'row')).toBe('linear-gradient(to bottom, var(--map-sea) 253px, var(--map-sea-mid) 382px, var(--map-sea-deep))');
  });

  it('deepens beside the map in a strip and a slim one', () => {
    expect(ownMapSea({ left: 12, top: 30, width: 344, height: 145 }, 'strip')).toBe('linear-gradient(to right, var(--map-sea) 253px, var(--map-sea-mid) 378px, var(--map-sea-deep))');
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
