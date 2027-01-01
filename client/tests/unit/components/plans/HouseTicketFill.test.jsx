import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseCardTicket from '@/components/plans/HouseCardTicket';
import { HOUSE_CARDS, houseTicket } from '@/utils/plans/houseCards';

const GIFT = {
  cardKey: 'gift',
  to: '/gifts',
  label: 'From My Planet View: Give a year of travel memories.',
  hook: 'Give a year of travel memories',
  info: 'Business or First Class as a gift, for the traveller in your family.',
  cta: 'Buy a gift',
  ...houseTicket('gift', 'GBP'),
};

const BUSINESS = {
  cardKey: 'business',
  to: '/pricing',
  label: 'From My Planet View: More room for every trip.',
  hook: 'More room for every trip',
  info: 'Business keeps up to 200 photos of every country on your map, with your full-size originals.',
  cta: 'Upgrade now',
  ...houseTicket('business', 'GBP'),
};

// A shop advert: its price comes from the catalogue, so it's given here (HouseCardTile's)
const POSTER = {
  cardKey: 'shopPoster',
  to: '/shop/poster',
  label: 'From My Planet View: Turn your memories into memorabilia.',
  hook: HOUSE_CARDS.shopPoster.hook,
  info: HOUSE_CARDS.shopPoster.info,
  points: HOUSE_CARDS.shopPoster.points,
  cta: HOUSE_CARDS.shopPoster.cta,
  ...houseTicket('shopPoster', 'GBP'),
};

// jsdom lays nothing out: each box is given its size, and what overflows is said by the test
// (a number 40 wide, its name 60; `sizeOf` gives a part another size; `columns` the stub's columns' width side by side, 300 stacked;
// jsdom leaves both at 0)
function measure({ width, height, picture = null, overflowing = () => false, sizeOf = () => null, columns = 0 }) {
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
    const part = this.hasAttribute('data-fill-label') ? { width: 60, height: 12 } : this.hasAttribute('data-fill-figure') ? { width: 40, height: 24 } : null;
    const size = sizeOf(this) ?? part ?? (this.hasAttribute('data-fill-picture') && picture ? picture : { width, height });
    return { ...size, top: 0, left: 0, right: size.width, bottom: size.height, x: 0, y: 0 };
  });
  vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockImplementation(function scrollHeight() {
    return overflowing(this) ? 999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockImplementation(function clientWidth() {
    if (this.classList.contains('fill-pad')) return width;
    const stats = this.parentElement;
    if (!stats?.hasAttribute('data-house-stats')) return 0;
    return stats.hasAttribute('data-fill-stack') ? 300 : columns;
  });
}

const show = (card = GIFT) =>
  render(
    <MemoryRouter>
      <HouseCardTicket fill {...card} />
    </MemoryRouter>,
  );
const ad = (container, key = 'gift') => container.querySelector(`a[data-house-card="${key}"]`);

afterEach(() => {
  vi.restoreAllMocks();
});

// 29 Dec 2026, the user's wish: the gift advert "remade to fit every container size"
describe('HouseCardTicket fill (HouseTicketFill)', () => {
  it('fills a wide box as a row: everything, the picture beside the words, the prices along the foot', async () => {
    measure({ width: 659, height: 439 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('row'));
    const link = ad(container);
    expect(link.className).toContain('size-full');
    expect(link.getAttribute('href')).toBe('/gifts');
    expect(link.style.getPropertyValue('--fill-s')).toBe('0.67');
    expect(link.querySelector('[data-fill-hook]').textContent).toBe('Give a year of travel memories');
    expect(link.querySelector('[data-fill-cta]').textContent).toBe('Buy a gift');
    expect(link.querySelectorAll('[data-fill-points] > span')).toHaveLength(4);
    expect(link.querySelector('[data-fill-picture] [data-house-art="postmark"]')).not.toBeNull();
    expect([...link.querySelectorAll('[data-fill-figure]')].map((el) => el.textContent)).toEqual(['12', '£47.99', '£63.99']);
    expect(link.querySelector('[data-house-stats]').hasAttribute('data-fill-stack')).toBe(false);
  });
  // 29 Dec 2026: in a computer's photo viewer the turned postmark poked past the face and its height
  // came from its width, so the points were left out though there was room for them
  it('gives a row’s picture only the height left, its turned stamp clipped to its box', async () => {
    measure({ width: 1374, height: 766 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('row'));
    const link = ad(container);
    expect(link.querySelector('[data-fill-row]').className).toContain('grid-rows-[minmax(0,1fr)]');
    const picture = link.querySelector('[data-fill-picture]');
    expect(picture.className).toContain('grid-rows-[minmax(0,1fr)]');
    expect(picture.className).toContain('grid-cols-[minmax(0,1fr)]');
    const postmark = picture.querySelector('[data-house-art="postmark"]');
    expect(postmark.getAttribute('class')).toContain('-rotate-6');
    expect(postmark.parentElement.className).toContain('overflow-hidden');
    expect(link.getAttribute('data-fill-level')).toBe('0');
  });

  it('fills a phone on its side as a strip: picture, words, and a stub with the prices stacked and the button', async () => {
    measure({ width: 821, height: 231 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('strip'));
    const stub = ad(container).querySelector('[data-fill-stub]');
    expect(stub.querySelector('[data-house-stats]').hasAttribute('data-fill-stack')).toBe(true);
    expect(stub.querySelector('[data-fill-cta]')).not.toBeNull();
    expect(ad(container).querySelector('[data-fill-points]')).toBeNull();
  });

  it('puts a strip\'s price under its button, so the stub stays narrow and the words keep their room', async () => {
    measure({ width: 733, height: 344 });
    const { container } = show(BUSINESS);
    await waitFor(() => expect(ad(container, 'business').getAttribute('data-fill-layout')).toBe('strip'));
    const price = ad(container, 'business').querySelector('[data-fill-stub] [data-house-price]');
    expect(price.textContent).toContain('£');
    expect(price.className).toContain('text-center');
    expect(price.parentElement.className).toContain('justify-items-center');
    expect(price.parentElement.className).not.toContain('grid-flow-col');
  });

  it('keeps the price beside the button in a row', async () => {
    measure({ width: 659, height: 439 });
    const { container } = show(BUSINESS);
    await waitFor(() => expect(ad(container, 'business').getAttribute('data-fill-layout')).toBe('row'));
    const price = ad(container, 'business').querySelector('[data-house-price]');
    expect(price.className).toContain('text-left');
    expect(price.parentElement.className).toContain('grid-flow-col');
  });

  it('stacks the numbers when one of their names is wider than its own column, though the stub itself fits', async () => {
    measure({ width: 330, height: 440, columns: 96, sizeOf: (el) => (el.hasAttribute('data-fill-label') ? { width: 120, height: 12 } : null) });
    const { container } = show(BUSINESS);
    await waitFor(() => expect(ad(container, 'business').querySelector('[data-house-stats]')?.hasAttribute('data-fill-stack')).toBe(true));
  });

  it('keeps the numbers side by side when each name fits its column', async () => {
    measure({ width: 330, height: 440, columns: 96, sizeOf: (el) => (el.hasAttribute('data-fill-label') ? { width: 80, height: 12 } : null) });
    const { container } = show(BUSINESS);
    await waitFor(() => expect(ad(container, 'business').getAttribute('data-fill-layout')).toBe('column'));
    expect(ad(container, 'business').querySelector('[data-house-stats]').hasAttribute('data-fill-stack')).toBe(false);
  });

  it('leaves parts out, least needed first, while the words overflow, keeping the hook and the button', async () => {
    measure({ width: 236, height: 602, overflowing: (el) => el.classList.contains('fill-pad') });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe('5'));
    const link = ad(container);
    expect(link.getAttribute('data-fill-layout')).toBe('column');
    for (const part of ['[data-fill-points]', '[data-fill-kicker]', '[data-fill-corner-row]', '[data-fill-info]', '[data-house-stats]']) expect(link.querySelector(part)).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
    // Every part it can spare gone and the words still too long: the picture's room goes to them
    await waitFor(() => expect(link.querySelector('[data-fill-picture]')).toBeNull());
  });

  // 30 Dec 2026, the user's wish: the album as a list has one "as wide and tall as a list item"
  it('fills one list item as a slim one, drawn like the list\'s rows', async () => {
    measure({ width: 1198, height: 90 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('slim'));
    const link = ad(container);
    expect(link.style.getPropertyValue('--fill-s')).toBe('1');
    // A thin edge of its colour round the list's slim ticket
    expect(link.className).toContain('p-[calc(var(--fill-s)*0.3rem)]');
    expect(link.querySelector('.stub-ticket').className).toContain('stub-ticket-slim');
    const slim = link.querySelector('[data-fill-slim]');
    // The picture in a stub as wide as the ticket is tall, behind a dashed line, as a list photo's
    const picture = slim.querySelector(':scope > [data-fill-picture]');
    expect(picture.style.width).toBe('80px');
    expect(picture.className).toContain('border-dashed');
    expect(picture.querySelector('[data-house-art="postmark"]')).not.toBeNull();
    // The words centred, too long ones run off the foot, where they're measured
    expect(slim.querySelector('[data-fill-hook]').closest('.fill-pad').className).toContain('content-center-safe');
    expect(slim.querySelector('[data-fill-kicker]')).not.toBeNull();
    expect(slim.querySelector('[data-fill-info]')).not.toBeNull();
    // The numbers side by side in the row, the button in its own stub; no points, no corner
    expect(slim.querySelector(':scope > [data-house-stats]').hasAttribute('data-fill-stack')).toBe(false);
    expect(slim.querySelector('[data-fill-stub] [data-fill-cta]').textContent).toBe('Buy a gift');
    expect(link.querySelector('[data-fill-points]')).toBeNull();
    expect(link.querySelector('[data-fill-corner-row]')).toBeNull();
    expect(link.getAttribute('data-fill-level')).toBe('0');
  });

  it('gives a slim one three of its photos, about twice as wide as it is tall', async () => {
    measure({ width: 1198, height: 90 });
    const { container } = show(BUSINESS);
    await waitFor(() => expect(ad(container, 'business').getAttribute('data-fill-layout')).toBe('slim'));
    const picture = ad(container, 'business').querySelector('[data-fill-picture]');
    expect(picture.querySelectorAll('[data-house-art="photos"] picture')).toHaveLength(3);
    expect(picture.style.width).toBe('177px');
  });

  it('leaves a slim one\'s parts out as a strip\'s, then its picture, keeping the hook and the button', async () => {
    measure({ width: 576, height: 122, overflowing: (el) => el.classList.contains('fill-pad') });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe('3'));
    const link = ad(container);
    expect(link.getAttribute('data-fill-layout')).toBe('slim');
    await waitFor(() => expect(link.querySelector('[data-fill-picture]')).toBeNull());
    for (const part of ['[data-fill-kicker]', '[data-house-stats]', '[data-fill-info]']) expect(link.querySelector(part)).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('drops the picture when it would be smaller than a stamp', async () => {
    measure({ width: 370, height: 370, picture: { width: 40, height: 40 } });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('column'));
    await waitFor(() => expect(ad(container).querySelector('[data-fill-picture]')).toBeNull());
    expect(ad(container).querySelector('[data-fill-hook]')).not.toBeNull();
  });

  // 31 Dec 2026, the user's wish: the shop's adverts fit every box, as the gift's
  it('draws a shop advert\'s product as big as its room, at the product\'s own shape', async () => {
    measure({ width: 560, height: 760, sizeOf: (el) => (el.getAttribute('data-house-art') === 'poster' ? { width: 300, height: 100 } : null) });
    const { container } = show({ ...POSTER, amount: '£11.99' });
    const link = ad(container, 'shopPoster');
    await waitFor(() => expect(link.querySelector('[data-house-fitted]')).not.toBeNull());
    // A poster on its side (30 × 21) in a room 300 × 100: as tall as the room
    const fitted = link.querySelector('[data-fill-picture] [data-house-art="poster"] [data-house-fitted]');
    expect(fitted.style.width).toBe('142px');
    expect(fitted.style.height).toBe('100px');
    expect(fitted.querySelector('img')).not.toBeNull();
    // Its price beside the button, "From" over it, no empty line under it
    const price = link.querySelector('[data-house-price]');
    expect(price.textContent).toBe('From£11.99');
    expect(price.children).toHaveLength(2);
  });

  it('gives a slim shop advert\'s product half as wide again as the ticket is tall', async () => {
    measure({ width: 1198, height: 90 });
    const { container } = show(POSTER);
    await waitFor(() => expect(ad(container, 'shopPoster').getAttribute('data-fill-layout')).toBe('slim'));
    expect(ad(container, 'shopPoster').querySelector('[data-fill-picture]').style.width).toBe('121px');
  });

  it('fits itself again once its price comes in (a shop advert\'s, from the catalogue, takes room from the words)', async () => {
    let priced = false;
    measure({ width: 1198, height: 90, overflowing: (el) => priced && el.classList.contains('fill-pad') });
    const { container, rerender } = show(POSTER);
    const link = ad(container, 'shopPoster');
    await waitFor(() => expect(link.getAttribute('data-fill-layout')).toBe('slim'));
    expect(link.getAttribute('data-fill-level')).toBe('0');
    priced = true;
    rerender(
      <MemoryRouter>
        <HouseCardTicket fill {...POSTER} amount='£11.99' />
      </MemoryRouter>,
    );
    await waitFor(() => expect(link.getAttribute('data-fill-level')).toBe('3'));
  });

  it('puts the price under the button when beside it the ticket would be wider than its box (a shop card\'s, a narrow box)', async () => {
    measure({ width: 200, height: 300 });
    // The words' part wider than its box while the price is beside the button
    vi.spyOn(HTMLElement.prototype, 'scrollWidth', 'get').mockImplementation(function scrollWidth() {
      return this.classList.contains('fill-pad') && this.querySelector('[data-fill-price="beside"]') ? 999 : 0;
    });
    const { container } = show({ ...POSTER, amount: '£11.99' });
    const link = ad(container, 'shopPoster');
    await waitFor(() => expect(link.querySelector('[data-fill-price]')?.getAttribute('data-fill-price')).toBe('under'));
    expect(link.getAttribute('data-fill-level')).toBe('0');
    expect(link.querySelector('[data-fill-price="under"] [data-house-price]').textContent).toBe('From£11.99');
  });

  it('gives every shop advert a button short enough for the narrowest box', () => {
    // A phone's album card, 180 wide: 'Shop postcards' (14) fits it, 'Shop framed prints' (18) ran off it
    for (const key of ['shopPoster', 'shopFramed', 'shopCanvas', 'shopMug', 'shopPostcard']) expect(HOUSE_CARDS[key].cta.length).toBeLessThanOrEqual(14);
  });

  it('keeps the price beside the button where it fits', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show({ ...POSTER, amount: '£11.99' });
    const link = ad(container, 'shopPoster');
    await waitFor(() => expect(link.getAttribute('data-fill-layout')).toBe('column'));
    expect(link.querySelector('[data-fill-price]').getAttribute('data-fill-price')).toBe('beside');
  });

  // 31 Dec 2026: at 180 wide the button was squeezed and lost its plane arrow
  it('takes the tight fit when its button is wider than the words\' room, and not where it fits', async () => {
    measure({ width: 180, height: 280, sizeOf: (el) => (el.hasAttribute('data-fill-cta') ? { width: 200, height: 30 } : null) });
    const { container } = show(BUSINESS);
    const link = ad(container, 'business');
    await waitFor(() => expect(link.hasAttribute('data-fill-tight')).toBe(true));
    // Its button its own width, never squeezed
    expect(link.querySelector('[data-fill-cta]').className).toContain('w-max');
    vi.restoreAllMocks();
    measure({ width: 180, height: 280, sizeOf: (el) => (el.hasAttribute('data-fill-cta') ? { width: 150, height: 30 } : null) });
    const fits = show(BUSINESS).container;
    await waitFor(() => expect(ad(fits, 'business').getAttribute('data-fill-layout')).toBe('column'));
    expect(ad(fits, 'business').hasAttribute('data-fill-tight')).toBe(false);
  });

  it('fits the passport office\'s stamp into its row both ways (it sizes itself to its width; a short row cut it)', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show({ ...GIFT, art: {} });
    await waitFor(() => expect(ad(container).querySelector('[data-house-art="office"]')).not.toBeNull());
    const office = ad(container).querySelector('[data-house-art="office"]');
    for (const box of [office, office.parentElement, office.closest('[data-fill-picture]')]) expect(box.className).toContain('grid-rows-[minmax(0,1fr)]');
    expect(office.className).toContain('[&>svg]:size-full!');
  });

  it('is hidden until its box is measured', () => {
    measure({ width: 0, height: 0 });
    const { container } = show();
    expect(ad(container).className).toContain('invisible');
    expect(ad(container).hasAttribute('data-fill-layout')).toBe(false);
  });
});
