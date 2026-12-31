// "Make a map like this of your own", our advert drawn as the map itself, filling any box (31 Dec
// 2026, the user's wish: each set of adverts in its own look, and every advert fits every box):
// src/components/plans/HouseOwnMapFill.jsx
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseOwnMapFill from '@/components/plans/HouseOwnMapFill';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { AuthContext } from '@/auth/AuthContext';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS, HOUSE_FILL_CARDS, houseCardWords } from '@/utils/plans/houseCards';
import { OWN_MAP_ASPECT, OWN_MAP_DROPS, OWN_MAP_GROUPS, OWN_MAP_PHOTOS, OWN_MAP_VISITED, ownMapFill } from '@/utils/plans/houseOwnMap';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));

const words = houseCardWords('ownMap', { audience: 'visitor' });
const OWN_MAP = { cardKey: 'ownMap', to: '/sign-up', label: words.label, hook: words.hook, info: words.info, cta: words.cta, ...HOUSE_CARDS.ownMap.ownMapFill };

// jsdom lays nothing out: each box is given its size (the button 120 wide unless `button` says
// otherwise, the map's room `room`), and what overflows is said by the test
function measure({ width, height, room = null, button = 120, overflowing = () => false }) {
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
    const size = this.hasAttribute('data-fill-cta') ? { width: button, height: 40 } : this.hasAttribute('data-own-map-room') && room ? room : { width, height };
    return { ...size, top: 0, left: 0, right: size.width, bottom: size.height, x: 0, y: 0 };
  });
  vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockImplementation(function scrollHeight() {
    return overflowing(this) ? 999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockImplementation(function clientWidth() {
    return this.hasAttribute('data-own-map-col') ? width : 0;
  });
}

const show = (props = {}) =>
  render(
    <MemoryRouter>
      <HouseOwnMapFill {...OWN_MAP} {...props} />
    </MemoryRouter>,
  );
const ad = (container) => container.querySelector('a[data-house-card="ownMap"]');
const map = (link) => link.querySelector('[data-own-map]');

beforeEach(() => {
  vi.clearAllMocks();
});
afterEach(() => {
  vi.restoreAllMocks();
});

describe('HouseOwnMapFill', () => {
  it('fills an upright box with the sea and the whole world as someone’s own map, the hook over it and the rest of the words under it', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show();
    await waitFor(() => expect(map(ad(container))).not.toBeNull());
    const link = ad(container);
    expect(link.getAttribute('data-fill-layout')).toBe('column');
    expect(link.getAttribute('href')).toBe('/sign-up');
    expect(link.getAttribute('aria-label')).toBe(words.label);
    expect(link.getAttribute('data-house-look')).toBe('map');
    expect(link.style.getPropertyValue('--fill-s')).toBe('1');
    // Its own ground to the box's edges, the map page's darker blue, on light and dark pages alike: no card
    expect(link.className).toContain('size-full');
    expect(link.style.backgroundColor).toBe('var(--map-sea-mid)');
    expect(link.className).toContain('text-map-sea-ink');
    expect(link.querySelector('.atlas-card, .paper-aged, [data-house-stats]')).toBeNull();
    // The map: the land, the home page's countries coloured in by group, every edge, and no grid
    // (31 Dec 2026, the user: "dont have all the grid lines in here")
    const drawn = map(link);
    expect(drawn.querySelector('.own-map-land')).not.toBeNull();
    expect([...drawn.querySelectorAll('[data-own-map-visited]')].map((group) => Number(group.getAttribute('data-own-map-visited')))).toEqual(OWN_MAP_GROUPS);
    expect(drawn.querySelector('.own-map-edges')).not.toBeNull();
    expect(drawn.querySelector('[data-own-map-grid], svg polyline')).toBeNull();
    // The whole world across the box, its stars on every country been to, the photos beside theirs
    expect(drawn.style.width).toBe('560px');
    expect(drawn.style.height).toBe(`${Math.round(560 / OWN_MAP_ASPECT)}px`);
    expect([...drawn.querySelectorAll('[data-own-map-star]')].map((star) => star.getAttribute('data-own-map-star'))).toEqual(OWN_MAP_VISITED.map(({ code }) => code));
    expect(drawn.querySelector('[data-own-map-star] svg').getAttribute('class')).toContain('poster-look');
    const photos = [...drawn.querySelectorAll('[data-own-map-photo]')];
    expect(photos.map((photo) => photo.getAttribute('data-own-map-photo'))).toEqual(OWN_MAP_PHOTOS.map(({ code }) => code));
    expect(photos[0].querySelector('picture').className).toContain('border-photo-white');
    // The sea deepening above and under the map, where the words are
    const sea = link.querySelector('[data-own-map-sea]').style.backgroundImage;
    expect(sea).toContain('linear-gradient(to bottom, var(--map-sea-deep), var(--map-sea-mid)');
    // The words in order: the small title and the hook over the map, then what it is, the lines of what the site does, the button
    const face = link.querySelector('[data-own-map-face]');
    const parts = [...face.children].map((part) => (part.hasAttribute('data-own-map-room') ? 'map' : part.hasAttribute('data-fill-heading') ? 'heading' : part.hasAttribute('data-fill-info') ? 'info' : part.hasAttribute('data-own-map-points') ? 'points' : part.hasAttribute('data-fill-cta') ? 'button' : '?'));
    expect(parts).toEqual(['heading', 'map', 'info', 'points', 'button']);
    expect(face.style.gridTemplateRows).toBe(`auto minmax(0px, ${Math.round(560 / OWN_MAP_ASPECT)}px) auto auto auto`);
    expect(link.querySelector('[data-own-map-kicker]').textContent).toBe('From My Planet View');
    expect(link.querySelector('[data-fill-hook]').textContent).toBe('Make a map like this of your own');
    expect(link.querySelector('[data-fill-info]').textContent).toBe(HOUSE_CARDS.ownMap.info);
    expect(link.querySelector('[data-own-map-points]').textContent).toBe('SortEvery photo on its country and tripSharePrivately, with the people you choose');
    const button = link.querySelector('[data-fill-cta]');
    expect(button.className).toContain('btn-atlas');
    expect(button.textContent).toBe('Make your free map');
    expect(button.querySelector('svg')).not.toBeNull();
    expect(link.getAttribute('data-fill-level')).toBe('0');
    expect(link.hasAttribute('data-fill-tight')).toBe(false);
  });

  it('fills a wide box as a row: the map across the top, the hook and what it is under it on the left, the lines and the button on the right', async () => {
    measure({ width: 980, height: 560 });
    const { container } = show();
    await waitFor(() => expect(map(ad(container))).not.toBeNull());
    const link = ad(container);
    expect(link.getAttribute('data-fill-layout')).toBe('row');
    const band = link.querySelector('[data-own-map-band]');
    const [words, side] = band.children;
    expect(words.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(words.querySelector('[data-fill-info]')).not.toBeNull();
    expect(side.querySelector('[data-own-map-points]')).not.toBeNull();
    expect(side.querySelector('[data-fill-cta]')).not.toBeNull();
    expect(link.querySelector('[data-own-map-sea]').style.backgroundImage).toContain('linear-gradient(to bottom, var(--map-sea-mid)');
    // The map's room all the box over the words (31 Dec 2026: "have the map as wide as possible"),
    // and the map filling the box, behind the words, on a shade (the same day: "have the map fill
    // the container")
    expect(link.querySelector('[data-own-map-face]').style.gridTemplateRows).toBe('minmax(0px, 1fr) auto');
    const drawn = map(link);
    const fill = ownMapFill({ width: 980, height: 560 });
    expect(drawn.style.left).toBe(`${fill.left}px`);
    expect(drawn.style.top).toBe('0px');
    expect(drawn.style.width).toBe(`${fill.width}px`);
    expect(fill.width).toBeGreaterThan(980);
    expect(link.querySelector('[data-own-map-shade]').style.backgroundImage).toContain('var(--map-sea-deep)');
  });

  it('fills a phone on its side as a strip: the whole world, then the words and the button on the deeper sea', async () => {
    measure({ width: 860, height: 300 });
    const { container } = show();
    await waitFor(() => expect(map(ad(container))).not.toBeNull());
    const link = ad(container);
    expect(link.getAttribute('data-fill-layout')).toBe('strip');
    // The map's room as wide as two fifths of the box at most
    expect(link.querySelector('[data-own-map-row]').style.gridTemplateColumns).toBe(`${Math.round(Math.min((300 - 24) * OWN_MAP_ASPECT, 860 * 0.4))}px minmax(0px, 1fr)`);
    expect(link.querySelector('[data-own-map-kicker]')).not.toBeNull();
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
    expect(link.querySelector('[data-own-map-points]')).toBeNull();
    expect(link.querySelector('[data-own-map-col] [data-fill-cta]').textContent).toBe('Make your free map');
    expect(link.querySelector('[data-own-map-sea]').style.backgroundImage).toContain('linear-gradient(to right, var(--map-sea-mid)');
  });

  it('fills one list item as a slim one: the whole world as tall as the row, the words, the button behind a gold line', async () => {
    measure({ width: 1198, height: 90 });
    const { container } = show();
    await waitFor(() => expect(map(ad(container))).not.toBeNull());
    const link = ad(container);
    expect(link.getAttribute('data-fill-layout')).toBe('slim');
    expect(link.className).toContain('p-[calc(var(--fill-s)*0.3rem)]');
    expect(link.querySelector('[data-own-map-row]').style.gridTemplateColumns).toBe(`${Math.round((90 - 2 * 0.3 * 16) * OWN_MAP_ASPECT)}px minmax(0px, 1fr) auto`);
    const stub = link.querySelector('[data-fill-stub]');
    expect(stub.className).toContain('before:via-atlas-gold-muted');
    expect(stub.querySelector('[data-fill-cta]')).not.toBeNull();
    // Too small for the stars and the photos
    expect(link.querySelector('[data-own-map-star], [data-own-map-photo]')).toBeNull();
    expect(link.getAttribute('data-fill-level')).toBe('0');
  });

  it('leaves parts out, least needed first, while the words overflow, the line of what it is last, keeping the hook, the button and the map', async () => {
    measure({ width: 236, height: 602, overflowing: (el) => el.hasAttribute('data-own-map-face') });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe(String(OWN_MAP_DROPS.column.length)));
    const link = ad(container);
    for (const part of ['[data-own-map-points]', '[data-own-map-kicker]', '[data-fill-info]']) expect(link.querySelector(part)).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
    expect(link.querySelector('[data-own-map-room]')).not.toBeNull();
  });

  it('leaves a slim one’s small title out, then what it is, keeping the hook and the button', async () => {
    measure({ width: 576, height: 122, overflowing: (el) => el.classList.contains('own-map-words') });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe(String(OWN_MAP_DROPS.slim.length)));
    const link = ad(container);
    for (const part of ['[data-own-map-kicker]', '[data-fill-info]']) expect(link.querySelector(part)).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-stub] [data-fill-cta]')).not.toBeNull();
  });

  it('leaves parts out while the map would be too small to see, then draws it in the room they leave', async () => {
    measure({ width: 336, height: 310, room: { width: 300, height: 20 } });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe(String(OWN_MAP_DROPS.column.length)));
    const link = ad(container);
    expect(link.querySelector('[data-fill-info]')).toBeNull();
    // Still drawn, as big as its room takes it, in its middle
    const drawn = map(link);
    expect(drawn.style.height).toBe('20px');
    expect(drawn.style.width).toBe(`${Math.round(20 * OWN_MAP_ASPECT)}px`);
  });

  it('keeps every part where the map is big enough to see', async () => {
    measure({ width: 560, height: 760, room: { width: 520, height: 200 } });
    const { container } = show();
    await waitFor(() => expect(map(ad(container))).not.toBeNull());
    expect(ad(container).getAttribute('data-fill-level')).toBe('0');
  });

  it('takes the tight fit where the button is wider than the words’ room', async () => {
    measure({ width: 180, height: 280, button: 200 });
    const { container } = show();
    await waitFor(() => expect(ad(container).hasAttribute('data-fill-tight')).toBe(true));
  });

  it('tells analytics only which card was chosen', () => {
    measure({ width: 560, height: 760 });
    const { container } = show();
    fireEvent.click(ad(container));
    expect(trackHouseCardChosen).toHaveBeenCalledWith('ownMap');
  });
});

describe('HouseCardTile filling a box with making a map of your own', () => {
  const draw = (props) =>
    render(
      <AuthContext.Provider value={{ user: null }}>
        <MemoryRouter>
          <HouseCardTile cardKey='ownMap' href='/sign-up' {...props} />
        </MemoryRouter>
      </AuthContext.Provider>,
    ).container.querySelector('a[data-house-card="ownMap"]');

  it('draws it as the map itself where its first version fills a box, and the navy banner where it doesn’t', () => {
    measure({ width: 560, height: 760 });
    const filled = draw({ fill: true, audience: 'visitor', look: 'first' });
    expect(filled.className).toContain('own-map-fill');
    expect(filled.getAttribute('data-house-look')).toBe('map');
    expect(filled.querySelector('[data-fill-cta]').textContent).toBe('Make your free map');
    expect(filled.querySelectorAll('[data-own-map-points] [data-own-map-stub]')).toHaveLength(2);
    const banner = draw({ audience: 'visitor' });
    expect(banner.className).not.toContain('own-map-fill');
    expect(banner.querySelector('[data-house-picture]')).not.toBeNull();
  });

  // 31 Dec 2026, the user, of its photo spread version (HouseSpreadFill): "ok these look great. use these"
  it('is dealt into the boxes in its photo spread version', () => {
    measure({ width: 560, height: 760 });
    expect(HOUSE_FILL_CARDS).toContain('ownMap');
    expect(draw({ fill: true, audience: 'visitor' }).getAttribute('data-house-look')).toBe('spread');
  });
});
