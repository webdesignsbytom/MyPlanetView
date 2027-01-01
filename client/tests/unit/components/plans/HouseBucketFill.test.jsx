// The bucket list's advert drawn in the bucket list page's own look, filling any box (31 Dec 2026,
// the user's wishes: each set of adverts its own look, "i cant have every set the same", and every
// advert fitting "any size the advert will appear in"): src/components/plans/HouseBucketFill.jsx
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseBucketFill from '@/components/plans/HouseBucketFill';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { AuthContext } from '@/auth/AuthContext';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS, HOUSE_FILL_CARDS, houseCardWords } from '@/utils/plans/houseCards';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));

const WORDS = houseCardWords('bucketList', { audience: 'owner' });
const CARD = { cardKey: 'bucketList', to: '/maps/m1/bucket-list', label: WORDS.label, hook: WORDS.hook, info: WORDS.info, cta: WORDS.cta, ...HOUSE_CARDS.bucketList.bucket };

/**
 * jsdom lays nothing out: every box is `width` × `height` (the button `button` wide, the done
 * thing's words `title` tall), what overflows is said by the test (`overflowing`, `wide`), an
 * element's width its `clientOf` or the box's, and a line 20 tall.
 */
function measure({ width, height, button = 120, title = 20, overflowing = () => false, wide = () => false, clientOf = () => null }) {
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
    const size = this.hasAttribute('data-fill-cta') ? { width: button, height: 36 } : this.hasAttribute('data-hb-title') ? { width: 200, height: title } : { width, height };
    return { ...size, top: 0, left: 0, right: size.width, bottom: size.height, x: 0, y: 0 };
  });
  vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockImplementation(function scrollHeight() {
    return overflowing(this) ? 999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'scrollWidth', 'get').mockImplementation(function scrollWidth() {
    return wide(this) ? 9999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockImplementation(function clientWidth() {
    return clientOf(this) ?? width;
  });
  const real = window.getComputedStyle;
  const given = { paddingLeft: '0px', paddingRight: '0px', lineHeight: '20px' };
  vi.spyOn(window, 'getComputedStyle').mockImplementation((el, pseudo) => {
    const style = real(el, pseudo);
    return new Proxy(style, {
      get: (target, key) => {
        if (key in given) return given[key];
        const value = Reflect.get(target, key);
        return typeof value === 'function' ? value.bind(target) : value;
      },
    });
  });
}

const show = (props = {}) =>
  render(
    <MemoryRouter>
      <HouseBucketFill {...CARD} {...props} />
    </MemoryRouter>,
  );
const ad = (container) => container.querySelector('a[data-house-card="bucketList"]');
const laidOut = async (container, layout) => {
  await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe(layout));
  return ad(container);
};
const rowsOf = (link) => [...link.querySelectorAll('[data-hb-list] [data-hb-row]')];

afterEach(() => {
  vi.restoreAllMocks();
});

describe('HouseBucketFill', () => {
  it('fills a tall box as a column: the kicker, hook, swash, what it is, the sample list, the points and the button', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show();
    const link = await laidOut(container, 'column');
    expect(link.getAttribute('href')).toBe('/maps/m1/bucket-list');
    expect(link.getAttribute('aria-label')).toBe(WORDS.label);
    expect(link.getAttribute('data-house-look')).toBe('bucket');
    expect(link.className).toContain('size-full');
    expect(link.className).toContain('house-bucket');
    expect(link.getAttribute('data-fill-level')).toBe('0');
    expect(link.querySelector('[data-fill-kicker]').textContent).toBe('From My Planet View');
    expect(link.querySelector('[data-fill-hook]').textContent).toBe('Start your travel bucket list');
    expect(link.querySelector('[data-gold-swash]')).not.toBeNull();
    expect(link.querySelector('[data-fill-info]').textContent).toBe(WORDS.info);
    // The page's own sample, three of its rows, the done one first with its tick and Done stamp
    const rows = rowsOf(link);
    expect(rows.map((row) => row.querySelector('[data-hb-title]').textContent)).toEqual(['Ride a gondola in Venice', 'See the Northern Lights', 'Climb Kilimanjaro']);
    expect(rows[0].getAttribute('data-hb-done')).toBe('true');
    expect(rows[0].querySelector('[data-hb-stamp]').textContent).toBe('Done');
    expect(rows[1].getAttribute('data-hb-done')).toBe('false');
    expect(rows[1].querySelector('[data-hb-stamp]')).toBeNull();
    expect(rows[1].textContent).toContain('Iceland');
    expect(link.querySelector('[data-fill-points]').textContent).toContain('Tick each one off with its story and up to 20 photos');
    expect(link.querySelector('[data-fill-points]').textContent).toContain('Free on every plan');
    const button = link.querySelector('[data-fill-cta]');
    expect(button.className).toContain('btn-atlas');
    expect(button.textContent).toBe('Start your list');
    expect(button.querySelector('svg')).not.toBeNull();
    // The user's "Travel bucket list" postmark in its corner, a column's from 400 wide
    expect(link.querySelector('img[data-hb-postmark]')).not.toBeNull();
  });

  it('fills a wide box as a row: the words and button on the left, four rows of the list on the right under the postmark', async () => {
    measure({ width: 980, height: 560 });
    const { container } = show();
    const link = await laidOut(container, 'row');
    expect(rowsOf(link)).toHaveLength(4);
    expect(link.querySelector('[data-fill-points]')).not.toBeNull();
    expect(link.querySelector('img[data-hb-postmark]')).not.toBeNull();
  });

  it('fills a strip (a phone on its side) with the words beside the list, no points and no postmark', async () => {
    measure({ width: 860, height: 300 });
    const { container } = show();
    const link = await laidOut(container, 'strip');
    expect(rowsOf(link)).toHaveLength(3);
    expect(link.querySelector('[data-fill-points]')).toBeNull();
    expect(link.querySelector('img[data-hb-postmark]')).toBeNull();
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
  });

  it('fills a list item\'s box as one of the list\'s rows: the empty ring on its stub, the words, the Someday stamp and the button', async () => {
    measure({ width: 1198, height: 90 });
    const { container } = show();
    const link = await laidOut(container, 'slim');
    expect(link.querySelector('[data-fill-picture]')).toBeNull();
    const row = link.querySelector('[data-hb-row]');
    expect(row.getAttribute('data-hb-done')).toBe('false');
    expect(row.querySelector('.hb-tick')).not.toBeNull();
    expect(row.querySelector('[data-fill-kicker]').textContent).toBe('From My Planet View');
    expect(row.querySelector('[data-fill-hook]').textContent).toBe(WORDS.hook);
    expect(row.querySelector('[data-fill-info]').textContent).toBe(WORDS.info);
    expect(row.querySelector('[data-hb-stamp]').textContent).toBe('Someday');
    expect(row.querySelector('[data-fill-cta]')).not.toBeNull();
    expect(row.querySelector('[data-gold-swash]')).toBeNull();
  });

  it('leaves parts out, least needed first, while the words don\'t fit, then the list; the hook and button always stay', async () => {
    measure({ width: 560, height: 760, overflowing: (el) => el.classList.contains('hb-pad') });
    const { container } = show();
    const link = await laidOut(container, 'column');
    await waitFor(() => expect(link.querySelector('[data-fill-picture]')).toBeNull());
    await waitFor(() => expect(link.getAttribute('data-fill-level')).toBe('4'));
    expect(link.querySelector('img[data-hb-postmark]')).toBeNull();
    expect(link.querySelector('[data-fill-points]')).toBeNull();
    expect(link.querySelector('[data-fill-kicker]')).toBeNull();
    expect(link.querySelector('[data-fill-info]')).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('shows as many of the list\'s rows as fit, down to two before parts are left out for it', async () => {
    measure({ width: 560, height: 760, overflowing: (el) => el.getAttribute('data-hb-list') === '3' });
    const { container } = show();
    const link = await laidOut(container, 'column');
    await waitFor(() => expect(rowsOf(link)).toHaveLength(2));
    expect(link.getAttribute('data-fill-level')).toBe('0');
    expect(link.querySelector('[data-fill-points]')).not.toBeNull();
  });

  it('leaves out the postmark, the points and the kicker to keep two rows, then shows one', async () => {
    measure({ width: 560, height: 760, overflowing: (el) => Number(el.getAttribute('data-hb-list')) > 1 });
    const { container } = show();
    const link = await laidOut(container, 'column');
    await waitFor(() => expect(rowsOf(link)).toHaveLength(1));
    expect(link.getAttribute('data-fill-level')).toBe('3');
    expect(link.querySelector('[data-fill-points]')).toBeNull();
    expect(link.querySelector('[data-fill-kicker]')).toBeNull();
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
    // The one left is the done one, with its tick
    expect(rowsOf(link)[0].getAttribute('data-hb-done')).toBe('true');
  });

  it('leaves the list out when even one row doesn\'t fit, the parts left out for it back in', async () => {
    measure({ width: 560, height: 760, overflowing: (el) => el.hasAttribute('data-hb-list') });
    const { container } = show();
    const link = await laidOut(container, 'column');
    await waitFor(() => expect(link.querySelector('[data-fill-picture]')).toBeNull());
    expect(link.getAttribute('data-fill-level')).toBe('0');
    expect(link.querySelector('[data-fill-points]')).not.toBeNull();
    expect(link.querySelector('[data-fill-kicker]')).not.toBeNull();
  });

  it('leaves the list out when it would be too narrow for its rows\' words', async () => {
    measure({ width: 560, height: 760, clientOf: (el) => (el.hasAttribute('data-hb-list') ? 150 : null) });
    const { container } = show();
    const link = await laidOut(container, 'column');
    await waitFor(() => expect(link.querySelector('[data-fill-picture]')).toBeNull());
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
  });

  it('takes the tight fit when the button is wider than its room', async () => {
    measure({ width: 560, height: 760, button: 900 });
    const { container } = show();
    const link = await laidOut(container, 'column');
    await waitFor(() => expect(link.hasAttribute('data-fill-tight')).toBe(true));
  });

  it('leaves the kicker out when its words are wider than the advert', async () => {
    measure({ width: 560, height: 760, wide: (el) => el.hasAttribute('data-fill-kicker') });
    const { container } = show();
    const link = await laidOut(container, 'column');
    await waitFor(() => expect(link.querySelector('[data-fill-kicker]')).toBeNull());
    expect(link.getAttribute('data-fill-level')).toBe('0');
  });

  it('leaves the Done stamp out when the done thing\'s words run past two lines beside it, keeping it at two', async () => {
    measure({ width: 560, height: 760, title: 40 });
    const first = show();
    const kept = await laidOut(first.container, 'column');
    expect(rowsOf(kept)[0].querySelector('[data-hb-stamp]')).not.toBeNull();
    first.unmount();
    vi.restoreAllMocks();
    measure({ width: 560, height: 760, title: 60 });
    const { container } = show();
    const link = await laidOut(container, 'column');
    await waitFor(() => expect(rowsOf(link)[0].querySelector('[data-hb-stamp]')).toBeNull());
    expect(rowsOf(link)[0].querySelector('.hb-tick svg')).not.toBeNull();
  });

  it('tells analytics which card was chosen, and calls onOpen', async () => {
    measure({ width: 560, height: 760 });
    const onOpen = vi.fn();
    const { container } = show({ onOpen });
    const link = await laidOut(container, 'column');
    fireEvent.click(link);
    expect(trackHouseCardChosen).toHaveBeenCalledWith('bucketList');
    expect(onOpen).toHaveBeenCalled();
  });

  it('is the bucket list card\'s look filling a box (HouseCardTile), not yet in the places\' rotation', async () => {
    measure({ width: 560, height: 760 });
    const { container } = render(
      <AuthContext.Provider value={{ user: null }}>
        <MemoryRouter>
          <HouseCardTile cardKey='bucketList' href='/bucket-list' fill />
        </MemoryRouter>
      </AuthContext.Provider>,
    );
    const link = await laidOut(container, 'column');
    expect(link.getAttribute('data-house-look')).toBe('bucket');
    expect(link.getAttribute('href')).toBe('/bucket-list');
    // Dealt into the boxes, a finished design (31 Dec 2026, the user, of its big mock-up: "just implement these two")
    expect(HOUSE_FILL_CARDS).toContain('bucketList');
    // Not filling, it keeps the navy banner, and its link's name leaves out the advert's points
    const banner = render(
      <AuthContext.Provider value={{ user: null }}>
        <MemoryRouter>
          <HouseCardTile cardKey='bucketList' href='/bucket-list' />
        </MemoryRouter>
      </AuthContext.Provider>,
    ).container.querySelector('a[data-house-card="bucketList"]');
    expect(banner.getAttribute('data-house-look')).toBeNull();
    expect(banner.getAttribute('aria-label')).toBe('From My Planet View: Start your travel bucket list. Things to see and do one day, ticked off as you go. Start your list');
  });
});
