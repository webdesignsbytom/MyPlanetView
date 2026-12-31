// The daily landmark game's advert drawn as the game itself, filling any box (31 Dec 2026, the
// user's wish: each set of adverts in its own look, and every advert fits every box):
// src/components/plans/HouseGameFill.jsx
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseGameFill from '@/components/plans/HouseGameFill';
import { GAME_DROPS, GAME_SAMPLE } from '@/utils/plans/houseGame';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { AuthContext } from '@/auth/AuthContext';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS, HOUSE_FILL_CARDS, houseCardWords } from '@/utils/plans/houseCards';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));

const words = houseCardWords('dailyGame');
const GAME = { cardKey: 'dailyGame', to: '/daily-landmark-game', label: words.label, hook: words.hook, info: words.info, cta: words.cta, ...HOUSE_CARDS.dailyGame.game };

// jsdom lays nothing out: each box is given its size (the button 120 wide unless `button` says
// otherwise, the landmark's room `picture`), and what overflows is said by the test
function measure({ width, height, picture = null, button = 120, overflowing = () => false }) {
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
    const size = this.hasAttribute('data-fill-cta')
      ? { width: button, height: 40 }
      : this.hasAttribute('data-fill-picture') && picture
        ? picture
        : { width, height };
    return { ...size, top: 0, left: 0, right: size.width, bottom: size.height, x: 0, y: 0 };
  });
  vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockImplementation(function scrollHeight() {
    return overflowing(this) ? 999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockImplementation(function clientWidth() {
    return this.hasAttribute('data-game-col') ? width : 0;
  });
}

const show = (props = {}) =>
  render(
    <MemoryRouter>
      <HouseGameFill {...GAME} {...props} />
    </MemoryRouter>,
  );
const ad = (container) => container.querySelector('a[data-house-card="dailyGame"]');

beforeEach(() => {
  vi.clearAllMocks();
});
afterEach(() => {
  vi.restoreAllMocks();
});

describe('HouseGameFill', () => {
  it('fills an upright box as the game’s card: its title strip, the hook, the landmark, two guesses, the rules and the button', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('column'));
    const link = ad(container);
    expect(link.getAttribute('href')).toBe('/daily-landmark-game');
    expect(link.getAttribute('aria-label')).toBe(words.label);
    expect(link.getAttribute('data-house-look')).toBe('game');
    expect(link.style.getPropertyValue('--fill-s')).toBe('1');
    // Its own cream ground to the box's edges, the game's navy card on it in both modes
    expect(link.className).toContain('size-full');
    expect(link.className).toContain('bg-(--atlas-paper)');
    const card = link.querySelector('.atlas-card');
    expect(card.className).toContain('atlas-tokens-navy');
    expect(card.getAttribute('aria-hidden')).toBe('true');
    // The strip as the game's, one over the other in a box under 640 wide
    const header = link.querySelector('[data-game-header]');
    expect(header.querySelector('.paper-aged').textContent).toBe('From My Planet ViewThe daily landmark game');
    expect(header.querySelector('.atlas-rule')).not.toBeNull();
    expect(header.querySelector('.game-strip-line')).toBeNull();
    expect(link.querySelector('[data-fill-hook]').textContent).toBe('Can you guess today’s landmark?');
    expect(link.querySelector('[data-fill-info]').textContent).toBe(HOUSE_CARDS.dailyGame.info);
    expect(link.querySelector('[data-fill-picture] img').getAttribute('data-game-model')).toBe('hungarian-parliament');
    expect(link.querySelector('[data-game-caption]').textContent).toBe('Its name shows as a hint after 3 misses.');
    expect([...link.querySelectorAll('[data-daily-guess]')].map((row) => row.getAttribute('data-daily-guess'))).toEqual(['ES', 'DE']);
    expect([...link.querySelectorAll('[data-game-points] li')].map((li) => li.textContent)).toEqual(HOUSE_CARDS.dailyGame.game.points);
    const button = link.querySelector('[data-fill-cta]');
    expect(button.className).toContain('btn-atlas');
    expect(button.textContent).toBe('Play now');
    expect(button.querySelector('svg')).not.toBeNull();
    expect(link.getAttribute('data-fill-level')).toBe('0');
    expect(link.hasAttribute('data-fill-tight')).toBe(false);
  });

  it('keeps the landmark’s room no taller than the model drawn across its width, so its hint line stays under it', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('column'));
    // 560 less the ground (12 a side) and the card's edge, less the words' room (28 a side), over the model's shape, and its hint line's 40
    const rows = ad(container).querySelector('[data-game-col]').style.gridTemplateRows;
    expect(rows).toBe(`auto auto minmax(0px, ${Math.round((560 - 24 - 2 - 56) / GAME_SAMPLE.model.aspect) + 40}px) auto auto auto`);
  });

  it('fills a wide box as a row: the words and button left, the landmark and the guesses right, the game’s gold line between', async () => {
    measure({ width: 980, height: 560 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('row'));
    const link = ad(container);
    // The strip's two side by side, a gold line between, in a box 640 wide or more
    expect(link.querySelector('[data-game-header] .game-strip-line')).not.toBeNull();
    const words = link.querySelector('[data-game-col]');
    expect(words.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(words.querySelector('[data-game-points]')).not.toBeNull();
    expect(words.querySelector('[data-fill-cta]')).not.toBeNull();
    const side = link.querySelector('[data-game-side="landmark"]');
    expect(side.querySelector('[data-fill-picture]')).not.toBeNull();
    expect(side.querySelectorAll('[data-daily-guess]')).toHaveLength(2);
    expect(side.className).toContain('before:via-atlas-gold-muted');
    expect(side.className).toContain('content-center-safe');
  });

  it('fills a phone on its side as a strip: the landmark, the game’s name over the hook, and the button behind the gold line', async () => {
    measure({ width: 860, height: 300 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('strip'));
    const link = ad(container);
    expect(link.querySelector('[data-game-header]')).toBeNull();
    expect(link.querySelector('[data-game-kicker]').textContent).toBe('The daily landmark game');
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
    expect(link.querySelector('[data-game-points]')).toBeNull();
    expect(link.querySelector('[data-daily-guess]')).toBeNull();
    // The landmark half as wide again as the card is tall, at most 0.3 of the box's width
    expect(link.querySelector('[data-fill-picture]').parentElement.style.width).toBe(`${Math.round(Math.min((300 - 24) * 1.5, 860 * 0.3))}px`);
    expect(link.querySelector('[data-fill-stub] [data-fill-cta]').textContent).toBe('Play now');
  });

  it('fills one list item as a slim one, its card’s corners a slim ticket’s', async () => {
    measure({ width: 1198, height: 90 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('slim'));
    const link = ad(container);
    expect(link.className).toContain('p-[calc(var(--fill-s)*0.3rem)]');
    expect(link.querySelector('.atlas-card').className).toContain('game-card-slim');
    // The words centred, too long ones run off the foot, where they're measured
    expect(link.querySelector('[data-fill-hook]').closest('.game-pad').className).toContain('content-center-safe');
    expect(link.querySelector('[data-fill-picture]')).not.toBeNull();
    expect(link.querySelector('[data-fill-stub] [data-fill-cta]')).not.toBeNull();
    expect(link.getAttribute('data-fill-level')).toBe('0');
  });

  it('leaves parts out, least needed first, while the words overflow, the line of what it is last, keeping the hook and the button', async () => {
    measure({ width: 236, height: 602, overflowing: (el) => el.hasAttribute('data-game-col') });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe(String(GAME_DROPS.column.length)));
    const link = ad(container);
    for (const part of ['[data-game-points]', '[data-game-caption]', '[data-daily-guess]', '[data-game-header]', '[data-fill-picture]', '[data-fill-info]']) expect(link.querySelector(part)).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('leaves a slim one’s small title out, then the landmark, then what it is, keeping the hook and the button', async () => {
    measure({ width: 576, height: 122, overflowing: (el) => el.classList.contains('game-pad') && !el.hasAttribute('data-fill-stub') });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe(String(GAME_DROPS.slim.length)));
    const link = ad(container);
    expect(link.getAttribute('data-fill-layout')).toBe('slim');
    for (const part of ['[data-game-kicker]', '[data-fill-picture]', '[data-fill-info]']) expect(link.querySelector(part)).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-stub] [data-fill-cta]')).not.toBeNull();
  });

  it('leaves parts out while the landmark is smaller than a stamp, then the landmark, keeping what it is', async () => {
    measure({ width: 336, height: 310, picture: { width: 60, height: 30 } });
    const { container } = show();
    await waitFor(() => expect(ad(container).querySelector('[data-fill-picture]')).toBeNull());
    const link = ad(container);
    expect(link.getAttribute('data-fill-level')).toBe(String(GAME_DROPS.column.indexOf('picture') + 1));
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
    expect(link.querySelector('[data-game-header]')).toBeNull();
  });

  it('keeps a landmark big enough to see, and every part with it', async () => {
    measure({ width: 560, height: 760, picture: { width: 480, height: 246 } });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('column'));
    expect(ad(container).getAttribute('data-fill-level')).toBe('0');
    expect(ad(container).querySelector('[data-fill-picture]')).not.toBeNull();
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
    expect(trackHouseCardChosen).toHaveBeenCalledWith('dailyGame');
  });
});

describe('HouseCardTile filling a box with the daily landmark game', () => {
  const draw = (props) =>
    render(
      <AuthContext.Provider value={{ user: null }}>
        <MemoryRouter>
          <HouseCardTile cardKey='dailyGame' href='/daily-landmark-game' {...props} />
        </MemoryRouter>
      </AuthContext.Provider>,
    ).container.querySelector('a[data-house-card="dailyGame"]');

  it('draws it as the game where it fills a box, and the navy banner where it doesn’t', () => {
    measure({ width: 560, height: 760 });
    const filled = draw({ fill: true, audience: 'visitor' });
    expect(filled.className).toContain('game-fill');
    expect(filled.getAttribute('data-house-look')).toBe('game');
    // Nothing to sign up for, so a visitor's button is the same
    expect(filled.querySelector('[data-fill-cta]').textContent).toBe('Play now');
    const banner = draw({});
    expect(banner.className).not.toContain('game-fill');
    expect(banner.querySelector('[data-house-picture]')).not.toBeNull();
  });

  // 31 Dec 2026, the user: "we only had finished designs for the adverts that were in the main folder"
  it('isn’t dealt into the boxes until the user says', () => {
    expect(HOUSE_FILL_CARDS).not.toContain('dailyGame');
  });
});
