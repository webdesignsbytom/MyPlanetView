// The travel showdown's advert drawn as the showdown itself, filling any box (31 Dec 2026, the
// user's wish: each set of adverts in its own look, and every advert fits every box):
// src/components/plans/HouseShowdownFill.jsx
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseShowdownFill from '@/components/plans/HouseShowdownFill';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { AuthContext } from '@/auth/AuthContext';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS, HOUSE_FILL_CARDS, houseCardWords } from '@/utils/plans/houseCards';
import { SHOWDOWN_DROPS } from '@/utils/plans/houseShowdown';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));

const words = houseCardWords('compare');
const SHOWDOWN = { cardKey: 'compare', to: '/travel-showdown', label: words.label, hook: words.hook, info: words.info, cta: words.cta, ...HOUSE_CARDS.compare.showdown };

// jsdom lays nothing out: each box is given its size (the button 120 wide unless `button` says
// otherwise, each bar `bar` wide), and what overflows is said by the test
function measure({ width, height, button = 120, bar = 200, overflowing = () => false }) {
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
    const size = this.hasAttribute('data-fill-cta') ? { width: button, height: 40 } : this.hasAttribute('data-showdown-bar') ? { width: bar, height: 12 } : { width, height };
    return { ...size, top: 0, left: 0, right: size.width, bottom: size.height, x: 0, y: 0 };
  });
  vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockImplementation(function scrollHeight() {
    return overflowing(this) ? 999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockImplementation(function clientWidth() {
    return this.hasAttribute('data-showdown-col') ? width : 0;
  });
}

const show = (props = {}) =>
  render(
    <MemoryRouter>
      <HouseShowdownFill {...SHOWDOWN} {...props} />
    </MemoryRouter>,
  );
const ad = (container) => container.querySelector('a[data-house-card="compare"]');
const texts = (link, selector) => [...link.querySelectorAll(selector)].map((el) => el.textContent);

beforeEach(() => {
  vi.clearAllMocks();
});
afterEach(() => {
  vi.restoreAllMocks();
});

describe('HouseShowdownFill', () => {
  it('fills an upright box as the showdown’s card: the kicker, the hook, what it is, a head to head, the fields and the button', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('column'));
    const link = ad(container);
    expect(link.getAttribute('href')).toBe('/travel-showdown');
    expect(link.getAttribute('aria-label')).toBe(words.label);
    expect(link.getAttribute('data-house-look')).toBe('showdown');
    expect(link.style.getPropertyValue('--fill-s')).toBe('1');
    // Its own cream ground to the box's edges, the showdown's navy card on it
    expect(link.className).toContain('size-full');
    expect(link.className).toContain('bg-atlas-paper');
    const card = link.querySelector('.stub-ticket');
    expect(card.getAttribute('aria-hidden')).toBe('true');
    expect(card.querySelector('.stub-ticket-line')).not.toBeNull();
    expect(link.querySelector('[data-showdown-kicker]').textContent).toBe('My Planet View · Vs mode');
    expect(link.querySelector('[data-fill-hook]').textContent).toBe('Who’s been to more countries?');
    expect(link.querySelector('[data-fill-info]').textContent).toBe(HOUSE_CARDS.compare.info);
    // You and a friend over the "Vs" stamp, each category with both numbers, their medals and a bar each
    expect(texts(link, '[data-showdown-names] [data-showdown-rival]')).toEqual(['You', 'A friend']);
    expect(link.querySelector('[data-showdown-names] [data-showdown-versus]').textContent).toBe('Vs');
    const categories = [...link.querySelectorAll('[data-showdown-category]')];
    expect(categories.map((row) => row.getAttribute('data-showdown-category'))).toEqual(['countries', 'continents', 'landmarks']);
    expect(texts(categories[0], '[data-showdown-label] > span:last-child')).toEqual(['Countries']);
    expect(texts(categories[0], '[data-showdown-value]')).toEqual(['18', '23']);
    expect([...categories[0].querySelectorAll('[data-medal]')].map((medal) => medal.getAttribute('data-medal'))).toEqual(['silver', 'gold']);
    expect([...categories[1].querySelectorAll('[data-medal]')].map((medal) => medal.getAttribute('data-medal'))).toEqual(['gold', 'silver']);
    expect(categories[0].querySelector('[data-showdown-bar]').style.gridTemplateColumns).toBe('44fr 56fr');
    expect(texts(link, '[data-showdown-field-label]')).toEqual(['Friends', 'Medals', 'Your map']);
    expect(texts(link, '[data-showdown-field-value]')).toEqual(['Up to 7', 'Gold, silver, bronze', 'Never shown']);
    expect(link.querySelector('[data-showdown-fields]').hasAttribute('data-showdown-across')).toBe(true);
    const button = link.querySelector('[data-fill-cta]');
    expect(button.className).toContain('btn-atlas');
    expect(button.textContent).toBe('Compare now');
    expect(button.querySelector('svg')).not.toBeNull();
    expect(link.getAttribute('data-fill-level')).toBe('0');
    expect(link.hasAttribute('data-fill-tight')).toBe(false);
  });

  it('keeps its kicker to Vs mode’s name and its fields one under another in a narrow box', async () => {
    measure({ width: 236, height: 602 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('column'));
    const link = ad(container);
    expect(link.querySelector('[data-showdown-kicker]').textContent).toBe('Vs mode');
    expect(link.querySelector('[data-showdown-fields]').hasAttribute('data-showdown-across')).toBe(false);
  });

  it('fills a wide box as a row: the words, fields and button left, the head to head right behind a dashed line', async () => {
    measure({ width: 980, height: 560 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('row'));
    const link = ad(container);
    const words = link.querySelector('[data-showdown-col]');
    for (const part of ['[data-fill-hook]', '[data-fill-info]', '[data-showdown-fields]', '[data-fill-cta]']) expect(words.querySelector(part)).not.toBeNull();
    expect(words.querySelector('[data-showdown-board]')).toBeNull();
    const side = link.querySelector('[data-showdown-side]');
    expect(side.className).toContain('border-dashed');
    expect(side.querySelectorAll('[data-showdown-category]')).toHaveLength(3);
  });

  it('fills a phone on its side as a strip: no fields, the head to head beside the words', async () => {
    measure({ width: 860, height: 300 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('strip'));
    const link = ad(container);
    expect(link.querySelector('[data-showdown-fields]')).toBeNull();
    expect(link.querySelector('[data-showdown-col] [data-fill-cta]').textContent).toBe('Compare now');
    expect(link.querySelector('[data-showdown-side] [data-showdown-names]')).not.toBeNull();
  });

  it('fills one list item as a slim one: Vs mode’s stamp, the words, the first category’s score and the button', async () => {
    measure({ width: 1198, height: 90 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('slim'));
    const link = ad(container);
    expect(link.className).toContain('p-[calc(var(--fill-s)*0.3rem)]');
    expect(link.querySelector('.stub-ticket').className).toContain('stub-ticket-slim');
    expect(link.querySelector('[data-showdown-stamp] svg[data-vs-stamp]')).not.toBeNull();
    // The words centred, too long ones run off the foot, where they're measured
    expect(link.querySelector('[data-fill-hook]').closest('.showdown-pad').className).toContain('content-center-safe');
    const score = link.querySelector('[data-showdown-scoreline]');
    expect(score.querySelector('[data-showdown-label]').textContent).toBe('Countries');
    expect(texts(score, '[data-showdown-rival]')).toEqual(['You', 'A friend']);
    expect(texts(score, '[data-showdown-value]')).toEqual(['18', '23']);
    expect(link.querySelector('[data-fill-stub] [data-fill-cta]')).not.toBeNull();
    expect(link.getAttribute('data-fill-level')).toBe('0');
  });

  it('leaves parts out of a column, least needed first, while the words overflow, keeping the hook and the button', async () => {
    measure({ width: 236, height: 602, overflowing: (el) => el.hasAttribute('data-showdown-col') });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe(String(SHOWDOWN_DROPS.column.words.length)));
    const link = ad(container);
    for (const part of ['[data-showdown-fields]', '[data-showdown-kicker]', '[data-showdown-category]', '[data-fill-info]', '[data-showdown-board]']) expect(link.querySelector(part)).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('leaves the third category, then the second, out of a column before the line of what it is', async () => {
    // Overflowing while the third category or the kicker shows
    measure({ width: 360, height: 640, overflowing: (el) => el.hasAttribute('data-showdown-col') && Boolean(el.querySelector('[data-showdown-category="landmarks"], [data-showdown-kicker]')) });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe(String(SHOWDOWN_DROPS.column.words.indexOf('kicker') + 1)));
    const link = ad(container);
    expect([...link.querySelectorAll('[data-showdown-category]')].map((row) => row.getAttribute('data-showdown-category'))).toEqual(['countries', 'continents']);
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
    expect(link.querySelector('[data-showdown-fields]')).toBeNull();
  });

  it('leaves the head to head’s categories out of a row while its side overflows, keeping every word', async () => {
    measure({ width: 980, height: 560, overflowing: (el) => el.hasAttribute('data-showdown-side') });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe(String(SHOWDOWN_DROPS.row.board.length)));
    const link = ad(container);
    expect(link.querySelector('[data-showdown-board]')).toBeNull();
    for (const part of ['[data-showdown-kicker]', '[data-fill-info]', '[data-showdown-fields]', '[data-fill-cta]']) expect(link.querySelector(part)).not.toBeNull();
  });

  it('leaves a slim one’s kicker out, then the score, then the stamp, then what it is, keeping the hook and the button', async () => {
    measure({ width: 576, height: 122, overflowing: (el) => el.classList.contains('showdown-pad') && !el.hasAttribute('data-fill-stub') && !el.hasAttribute('data-showdown-board') });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe(String(SHOWDOWN_DROPS.slim.words.length)));
    const link = ad(container);
    for (const part of ['[data-showdown-kicker]', '[data-showdown-scoreline]', '[data-showdown-stamp]', '[data-fill-info]']) expect(link.querySelector(part)).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-stub] [data-fill-cta]')).not.toBeNull();
  });

  it('leaves the head to head out where its bars would be too narrow to read, keeping the words', async () => {
    measure({ width: 336, height: 310, bar: 10 });
    const { container } = show();
    await waitFor(() => expect(ad(container).querySelector('[data-showdown-board]')).toBeNull());
    const link = ad(container);
    expect(link.getAttribute('data-fill-level')).toBe('0');
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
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
    expect(trackHouseCardChosen).toHaveBeenCalledWith('compare');
  });
});

describe('HouseCardTile filling a box with the travel showdown', () => {
  const draw = (props) =>
    render(
      <AuthContext.Provider value={{ user: null }}>
        <MemoryRouter>
          <HouseCardTile cardKey='compare' href='/travel-showdown' {...props} />
        </MemoryRouter>
      </AuthContext.Provider>,
    ).container.querySelector('a[data-house-card="compare"]');

  it('draws it as the showdown where it fills a box, and the navy banner where it doesn’t', () => {
    measure({ width: 560, height: 760 });
    const filled = draw({ fill: true });
    expect(filled.className).toContain('showdown-fill');
    expect(filled.getAttribute('data-house-look')).toBe('showdown');
    expect(filled.querySelector('[data-fill-cta]').textContent).toBe('Compare now');
    const banner = draw({});
    expect(banner.className).not.toContain('showdown-fill');
    expect(banner.querySelector('[data-house-picture]')).not.toBeNull();
  });

  // 31 Dec 2026, the user: "yes the looks work for me"
  it('is dealt into the boxes', () => {
    expect(HOUSE_FILL_CARDS).toContain('compare');
  });
});
