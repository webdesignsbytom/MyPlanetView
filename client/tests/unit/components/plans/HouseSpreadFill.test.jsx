// The photo spread versions of the map and trip adverts, drawn as the home page's top (31 Dec 2026,
// the user, of those adverts: "i hate these so much. try some new versions", and of the home page's
// top: "this screenshot i took looks amazing and would be a better ad"):
// src/components/plans/HouseSpreadFill.jsx and its spread, HouseSpreadScene.jsx
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseSpreadFill from '@/components/plans/HouseSpreadFill';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { AuthContext } from '@/auth/AuthContext';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS, HOUSE_FILL_CARDS, houseCardWords } from '@/utils/plans/houseCards';
import { spreadSize } from '@/utils/plans/houseSpread';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));
// The trip's map, with every country's outline, stands in as a mark of what it was given (tested in HouseTripFill.test.jsx)
vi.mock('@/components/plans/HouseTripMap', () => ({
  default: ({ width, height, stops }) => <svg data-house-trip-map='' data-size={`${width}x${height}`} data-stops={stops.length} />,
}));
// HouseCardTile's shop cards: no catalogue and no sample picture asked for
vi.mock('@/hooks/useShopCatalogue', () => ({ default: () => ({ catalogue: null }), catalogueProduct: () => null }));
vi.mock('@/hooks/useShopSample', () => ({ default: () => null }));

const cardOf = (key) => {
  const words = houseCardWords(key, { audience: 'visitor' });
  return { cardKey: key, to: `/to/${key}`, label: words.label, hook: words.hook, info: words.info, cta: words.cta, ...HOUSE_CARDS[key].spread };
};

/**
 * jsdom lays nothing out: every box is `width` × `height` (the spread's room `room`, the button
 * `button` wide), what overflows is said by the test (`overflowing`), and an element's width the box's.
 */
function measure({ width, height, room = null, button = 120, overflowing = () => false }) {
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
    const size = this.hasAttribute('data-fill-cta') ? { width: button, height: 36 } : room && this.hasAttribute('data-spread-room') ? room : { width, height };
    return { ...size, top: 0, left: 0, right: size.width, bottom: size.height, x: 0, y: 0 };
  });
  vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockImplementation(function scrollHeight() {
    return overflowing(this) ? 999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'scrollWidth', 'get').mockImplementation(() => 0);
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockImplementation(() => width);
}

const show = (key, props = {}) =>
  render(
    <MemoryRouter>
      <HouseSpreadFill {...cardOf(key)} {...props} />
    </MemoryRouter>,
  );
const ad = (container, key) => container.querySelector(`a[data-house-card="${key}"]`);
const laidOut = async (container, key, layout) => {
  await waitFor(() => expect(ad(container, key).getAttribute('data-fill-layout')).toBe(layout));
  return ad(container, key);
};
// The words' part holding the tickets, while they show
const holdsTickets = (el) => Boolean(el.querySelector?.(':scope > [data-fill-points]'));

afterEach(() => {
  vi.restoreAllMocks();
});

describe('HouseSpreadFill', () => {
  it('fills a tall box as a column: the kicker, hook, swash, what it is, the tickets, the spread and the button', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show('ownMap');
    const link = await laidOut(container, 'ownMap', 'column');
    const words = houseCardWords('ownMap', { audience: 'visitor' });
    expect(link.getAttribute('href')).toBe('/to/ownMap');
    expect(link.getAttribute('aria-label')).toBe(words.label);
    expect(link.getAttribute('data-house-look')).toBe('spread');
    expect(link.className).toContain('house-spread');
    expect(link.className).toContain('atlas-band');
    // The site's pages' look, so its tickets have round corners wherever it's shown (the user: "they are square not rounded")
    expect(link.className).toContain('atlas-paperwork');
    expect(link.className).toContain('size-full');
    expect(link.getAttribute('data-fill-level')).toBe('0');
    expect(link.querySelector('[data-fill-kicker]').textContent).toBe('From My Planet View');
    expect(link.querySelector('[data-fill-hook]').textContent).toBe(words.hook);
    expect(link.querySelector('.hs-swash')).not.toBeNull();
    expect(link.querySelector('[data-fill-info]').textContent).toBe(words.info);
    // The home page's tickets, all but its free one
    const tickets = [...link.querySelectorAll('[data-spread-ticket]')];
    expect(tickets.map((ticket) => ticket.getAttribute('data-spread-ticket'))).toEqual(HOUSE_CARDS.ownMap.spread.tickets.map(({ stub }) => stub));
    expect(tickets[0].textContent).toContain(HOUSE_CARDS.ownMap.spread.tickets[0].line);
    expect(link.querySelector('[data-fill-cta]').textContent).toBe(words.cta);
    expect(link.querySelector('[data-fill-cta] svg')).not.toBeNull();
    // The faint world behind, as the home page's
    expect(link.querySelectorAll('.hs-ground').length).toBe(8);
  });

  it('draws the map spread: the map on a print, three landmark photos over it and its stamps, sized to its room', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show('ownMap');
    const link = await laidOut(container, 'ownMap', 'column');
    const spread = link.querySelector('[data-spread="ownMap"]');
    expect(spread.getAttribute('aria-hidden')).toBe('true');
    const size = spreadSize(560, 760);
    expect(spread.style.width).toBe(`${size.width}px`);
    expect(spread.style.height).toBe(`${size.height}px`);
    expect(spread.style.getPropertyValue('--hs-edge')).toMatch(/^\d+px$/);
    const photos = [...spread.querySelectorAll('[data-spread-photo]')].map((photo) => photo.getAttribute('data-spread-photo'));
    expect(photos).toEqual(['map', 'colosseum', 'taj-mahal', 'sydney']);
    // The site's own landmark photos, never a page's
    const colosseum = spread.querySelector('[data-spread-photo="colosseum"]');
    expect(colosseum.querySelector('img').getAttribute('src')).toContain('landmarkPhotos/colosseum-480.webp');
    expect(colosseum.querySelector('source').getAttribute('srcset')).toContain('landmarkPhotos/colosseum-480.avif');
    expect(colosseum.querySelector('img').getAttribute('alt')).toBe('');
    // The map: the home page's own picture of it (31 Dec 2026, the user: "the nice one from my example")
    const world = spread.querySelector('[data-spread-world]');
    expect(world.getAttribute('src')).toMatch(/world-1200/);
    expect(world.getAttribute('srcset')).toMatch(/world-640.*640w/);
    expect(world.getAttribute('sizes')).toBe(`${Math.round(size.width * 0.84)}px`);
    expect(world.closest('[data-spread-photo]').getAttribute('data-spread-photo')).toBe('map');
    // Four postmarks and four city stamps, one for each photo's city and Cairo
    const stamps = [...spread.querySelectorAll('[data-spread-stamp]')].map((stamp) => stamp.getAttribute('data-spread-stamp'));
    expect(stamps).toEqual(['wish', 'name', 'stories', 'picture', 'rome', 'delhi', 'cairo', 'sydney']);
  });

  it("draws the trip spread: its map with the trip's stops, its stops' photos and stamps, and the stops as tickets", async () => {
    measure({ width: 980, height: 560 });
    const { container } = show('trips');
    const link = await laidOut(container, 'trips', 'row');
    const spread = link.querySelector('[data-spread="trip"]');
    await waitFor(() => expect(spread.querySelector('[data-house-trip-map]')).not.toBeNull());
    expect(spread.querySelector('[data-house-trip-map]').getAttribute('data-stops')).toBe('3');
    expect([...spread.querySelectorAll('[data-spread-photo]')].map((photo) => photo.getAttribute('data-spread-photo'))).toEqual(['map', 'fuji', 'kyoto', 'itsukushima']);
    expect([...spread.querySelectorAll('[data-spread-stamp]')].map((stamp) => stamp.getAttribute('data-spread-stamp'))).toEqual(['countdown', 'voyage', 'name', 'tokyo', 'kyoto', 'hiroshima']);
    const tickets = [...link.querySelectorAll('[data-spread-ticket]')];
    expect(tickets.map((ticket) => ticket.textContent)).toEqual(['1Tokyo1–5 Apr', '2Kyoto5–10 Apr', '3Hiroshima10–14 Apr']);
  });

  it("leaves out the tickets first while the words don't fit", async () => {
    measure({ width: 980, height: 560, overflowing: holdsTickets });
    const { container } = show('ownMap');
    const link = await laidOut(container, 'ownMap', 'row');
    await waitFor(() => expect(link.getAttribute('data-fill-level')).toBe('1'));
    expect(link.querySelector('[data-spread-ticket]')).toBeNull();
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
    expect(link.querySelector('[data-fill-kicker]')).not.toBeNull();
  });

  it('leaves parts out while the spread would be too small, keeping the hook and the button', async () => {
    measure({ width: 560, height: 760, room: { width: 100, height: 100 } });
    const { container } = show('ownMap');
    const link = await laidOut(container, 'ownMap', 'column');
    await waitFor(() => expect(link.getAttribute('data-fill-level')).toBe('4'));
    for (const part of ['[data-spread-ticket]', '[data-fill-info]', '[data-fill-kicker]', '.hs-swash']) expect(link.querySelector(part)).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('never has the tickets in a strip', async () => {
    measure({ width: 860, height: 300 });
    const { container } = show('trips');
    const link = await laidOut(container, 'trips', 'strip');
    expect(link.querySelector('[data-spread-ticket]')).toBeNull();
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
  });

  it('fills one list item with the spread small, the hook and the button', async () => {
    measure({ width: 1000, height: 90 });
    const { container } = show('ownMap');
    const link = await laidOut(container, 'ownMap', 'slim');
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
    for (const part of ['[data-spread-ticket]', '[data-fill-info]', '[data-fill-kicker]', '.hs-swash']) expect(link.querySelector(part)).toBeNull();
    // The spread's column as wide as the box is tall less its room, in the spread's shape
    expect(link.querySelector('[data-spread-room]').parentElement.style.gridTemplateColumns).toBe('103px minmax(0px, 1fr) auto');
  });

  it("takes the tight fit when the button is wider than its room", async () => {
    measure({ width: 560, height: 760, button: 600 });
    const { container } = show('ownMap');
    const link = await laidOut(container, 'ownMap', 'column');
    await waitFor(() => expect(link.hasAttribute('data-fill-tight')).toBe(true));
  });

  it('tells analytics only which card was chosen, and calls onOpen', async () => {
    measure({ width: 560, height: 760 });
    const onOpen = vi.fn();
    const { container } = show('ownMap', { onOpen });
    const link = await laidOut(container, 'ownMap', 'column');
    fireEvent.click(link);
    expect(trackHouseCardChosen).toHaveBeenCalledWith('ownMap');
    expect(onOpen).toHaveBeenCalled();
  });

  it("is how HouseCardTile fills a box with the map and trip adverts, which are live (the user: \"ok these look great. use these\")", async () => {
    measure({ width: 560, height: 760 });
    const tile = (cardKey, look) =>
      render(
        <AuthContext.Provider value={{ user: null }}>
          <MemoryRouter>
            <HouseCardTile cardKey={cardKey} href='/x' fill look={look} />
          </MemoryRouter>
        </AuthContext.Provider>,
      ).container.querySelector(`a[data-house-card="${cardKey}"]`);
    expect(tile('ownMap', 'auto').getAttribute('data-house-look')).toBe('spread');
    expect(tile('trips', 'auto').getAttribute('data-house-look')).toBe('spread');
    expect(tile('trips', 'ticket').getAttribute('data-house-look')).toBe('spread');
    // Their first versions with `look` 'first'; a card with no spread keeps its own
    expect(tile('ownMap', 'first').className).toContain('own-map-fill');
    expect(tile('trips', 'first').className).toContain('trip-fill');
    expect(tile('passport', 'auto').getAttribute('data-house-look')).not.toBe('spread');
    expect(HOUSE_FILL_CARDS).toContain('ownMap');
    expect(HOUSE_FILL_CARDS).toContain('trips');
  });
});
