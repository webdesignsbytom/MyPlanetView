// The challenges advert drawn as a challenge's own ticket, filling any box (31 Dec 2026, the user's
// wish: each set of adverts in its own look, and every advert fits every box):
// src/components/plans/HouseChallengeFill.jsx
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseChallengeFill from '@/components/plans/HouseChallengeFill';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { AuthContext } from '@/auth/AuthContext';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';
import { CHALLENGE_DROPS } from '@/utils/plans/houseChallenge';
import { HOUSE_CARDS, HOUSE_FILL_CARDS, houseCardWords } from '@/utils/plans/houseCards';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));

const words = houseCardWords('challenges');
const CHALLENGE = { cardKey: 'challenges', to: '/challenges', label: words.label, hook: words.hook, info: words.info, cta: words.cta, ...HOUSE_CARDS.challenges.challenge };

// jsdom lays nothing out: each box is given its size (the button 120 wide unless `button` says
// otherwise), what overflows is said by the test (`overflowing`, its height; `squeezed`, a
// leaderboard part's width), and each face's room is the box's width
function measure({ width, height, button = 120, overflowing = () => false, squeezed = () => false }) {
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
    const size = this.hasAttribute('data-fill-cta') ? { width: typeof button === 'function' ? button(this) : button, height: 40 } : { width, height };
    return { ...size, top: 0, left: 0, right: size.width, bottom: size.height, x: 0, y: 0 };
  });
  vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockImplementation(function scrollHeight() {
    return overflowing(this) ? 999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'scrollWidth', 'get').mockImplementation(function scrollWidth() {
    return squeezed(this) ? 999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockImplementation(function clientWidth() {
    return this.hasAttribute('data-fill-face') ? width : 0;
  });
}

const show = (props = {}) =>
  render(
    <MemoryRouter>
      <HouseChallengeFill {...CHALLENGE} {...props} />
    </MemoryRouter>,
  );
const ad = (container) => container.querySelector('a[data-house-card="challenges"]');
const text = (link, selector) => [...link.querySelectorAll(selector)].map((el) => el.textContent);

beforeEach(() => {
  vi.clearAllMocks();
});
afterEach(() => {
  vi.restoreAllMocks();
});

describe('HouseChallengeFill', () => {
  it('fills an upright box as a challenge’s ticket: its stub along the top, the hook, its fields, the race’s leaderboard and the button', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('column'));
    const link = ad(container);
    expect(link.getAttribute('href')).toBe('/challenges');
    expect(link.getAttribute('aria-label')).toBe(words.label);
    expect(link.getAttribute('data-house-look')).toBe('challenge');
    expect(link.style.getPropertyValue('--fill-s')).toBe('1');
    // Its own cream ground to the box's edges, the challenge's navy ticket on it in both modes
    expect(link.className).toContain('size-full');
    expect(link.className).toContain('bg-atlas-paper');
    const ticket = link.querySelector('.stub-ticket');
    expect(ticket.className).toContain('atlas-tokens-navy');
    expect(ticket.className).toContain('challenge-navy');
    expect(ticket.getAttribute('aria-hidden')).toBe('true');
    // The stub as the challenges list's: the chequered flag stamped, its number and a barcode
    const stub = link.querySelector('[data-challenge-stub]');
    expect(stub.getAttribute('data-challenge-stub')).toBe('top');
    expect(stub.querySelector('[data-challenge-flag] svg')).not.toBeNull();
    expect(stub.textContent).toContain('No. 01');
    expect(stub.querySelector('.atlas-barcode')).not.toBeNull();
    // The words, the status stamped beside the small title
    expect(link.querySelector('[data-fill-kicker]').textContent).toBe('From My Planet View');
    expect(link.querySelector('[data-challenge-status]').textContent).toBe('On now');
    expect(link.querySelector('[data-fill-hook]').textContent).toBe('Race your friends to new countries');
    expect(link.querySelector('[data-fill-info]').textContent).toBe(words.info);
    // Its fields, as a boarding pass's: what it counts, when, how many can be in it
    expect(text(link, '[data-challenge-field]')).toEqual(['CountsCountries been to', 'WhenThis year', 'PeopleUp to 50']);
    // The sample race: you first with gold, a friend catching up, a third with bronze
    const rows = [...link.querySelectorAll('[data-challenge-row]')];
    expect(rows.map((row) => row.getAttribute('data-challenge-row'))).toEqual(['gold', 'silver', 'bronze']);
    expect(text(link, '[data-challenge-name]')).toEqual(['You', 'Your best friend', 'Your sister']);
    expect(text(link, '[data-challenge-score]')).toEqual(['14', '12', '9']);
    expect(text(link, '[data-challenge-place]')).toEqual(['1st', '2nd', '3rd']);
    expect(rows[0].hasAttribute('data-you')).toBe(true);
    expect(rows[0].className).toContain('stub-ticket-you');
    expect(link.querySelector('[data-challenge-gain]').textContent).toBe('+2');
    expect(rows.every((row) => row.querySelector('img[data-medal-art]'))).toBe(true);
    // The button: the site's, the plane after its words
    const button = link.querySelector('[data-fill-cta]');
    expect(button.className).toContain('btn-atlas');
    expect(button.textContent).toBe('Start a challenge');
    expect(button.querySelector('svg')).not.toBeNull();
    expect(link.getAttribute('data-fill-level')).toBe('0');
  });

  it('fills a wide box as a row: the stub down the left, the words and button, the leaderboard beside them', async () => {
    measure({ width: 980, height: 560 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('row'));
    const link = ad(container);
    expect(link.querySelector('[data-challenge-stub]').getAttribute('data-challenge-stub')).toBe('side');
    expect(link.querySelector('[data-fill-face="board"] [data-challenge-board]').getAttribute('data-challenge-board')).toBe('wide');
    expect(link.querySelectorAll('[data-challenge-row]')).toHaveLength(3);
    expect(link.querySelector('[data-fill-face="words"] [data-fill-cta]')).not.toBeNull();
    expect(link.querySelector('[data-challenge-fields]')).not.toBeNull();
  });

  it('fills a phone on its side as a strip: the stub, the words, the podium’s medals, the button in its own stub', async () => {
    measure({ width: 860, height: 300 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('strip'));
    const link = ad(container);
    // No leaderboard rows: the podium, the winner in the middle
    expect(link.querySelector('[data-challenge-board]')).toBeNull();
    const places = [...link.querySelectorAll('[data-podium-place]')];
    expect(places.map((place) => place.getAttribute('data-podium-place'))).toEqual(['2', '1', '3']);
    expect(places.map((place) => place.querySelector('img').getAttribute('data-medal-art'))).toEqual(['silver', 'gold', 'bronze']);
    // The winner's medal the biggest
    const side = (place) => parseFloat(place.querySelector('span').style.width);
    expect(side(places[1])).toBeGreaterThan(side(places[0]));
    // The status and the button in the stub punched top and bottom
    const stub = link.querySelector('[data-fill-stub]');
    expect(stub.querySelector('[data-challenge-status]')).not.toBeNull();
    expect(stub.querySelector('[data-fill-cta]')).not.toBeNull();
    expect(link.querySelector('[data-fill-hook]').textContent).toBe(words.hook);
  });

  it('fills one list item as a slim ticket: the flag alone, the words, the podium and the button', async () => {
    measure({ width: 1198, height: 90 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('slim'));
    const link = ad(container);
    expect(link.querySelector('.stub-ticket').className).toContain('stub-ticket-slim');
    const stub = link.querySelector('[data-challenge-stub]');
    expect(stub.querySelector('[data-challenge-flag]')).not.toBeNull();
    expect(stub.textContent).not.toContain('No. 01');
    expect(link.querySelector('[data-challenge-status]')).toBeNull();
    expect(link.querySelectorAll('[data-podium-place]')).toHaveLength(3);
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('leaves parts out, least needed first, while the words don’t fit: the hook and the button always stay', async () => {
    measure({ width: 560, height: 760, overflowing: (el) => el.hasAttribute('data-fill-face') });
    const { container } = show();
    const drops = CHALLENGE_DROPS.column;
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe(String(drops.length)));
    const link = ad(container);
    for (const selector of ['[data-fill-kicker]', '[data-challenge-status]', '[data-challenge-fields]', '[data-challenge-board]', '[data-challenge-stub]', '[data-fill-info]']) {
      expect(link.querySelector(selector)).toBeNull();
    }
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('leaves out the third row before the leaderboard, and the leaderboard before what it is', async () => {
    // Overflowing while the third row or the fields show: those go, and the rest stays
    measure({ width: 560, height: 760, overflowing: (el) => el.hasAttribute('data-fill-face') && Boolean(el.querySelector('[data-challenge-row="bronze"]')) });
    const { container } = show();
    await waitFor(() => expect(ad(container).querySelectorAll('[data-challenge-row]')).toHaveLength(2));
    const link = ad(container);
    expect(link.getAttribute('data-fill-level')).toBe(String(CHALLENGE_DROPS.column.indexOf('third') + 1));
    expect(link.querySelector('[data-challenge-gain]')).toBeNull();
    expect(link.querySelector('[data-fill-kicker]')).not.toBeNull();
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
  });

  it('puts the scores under the names where beside them they’re squeezed, then leaves the leaderboard out', async () => {
    let squeezeCompact = false;
    measure({
      width: 360,
      height: 640,
      squeezed: (el) => el.hasAttribute('data-board-fit') && (el.closest('[data-challenge-board]')?.getAttribute('data-challenge-board') === 'wide' || squeezeCompact),
    });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-board')).toBe('compact'));
    const link = ad(container);
    // The score under the name, no gain beside it
    expect(text(link, '[data-challenge-count-line]')).toEqual(['14 countries', '12 countries', '9 countries']);
    expect(link.querySelector('[data-challenge-gain]')).toBeNull();
    expect(link.querySelector('[data-challenge-score]')).toBeNull();

    // Still squeezed: no leaderboard, the words and button stay
    squeezeCompact = true;
    const second = show();
    await waitFor(() => expect(ad(second.container).querySelector('[data-challenge-board]')).toBeNull());
    expect(ad(second.container).getAttribute('data-fill-board')).toBeNull();
    expect(ad(second.container).querySelector('[data-fill-hook]')).not.toBeNull();
  });

  it('takes the tight fit where the button is wider than its room (a phone’s album card, 180 wide), tighter still if it still is', async () => {
    measure({ width: 180, height: 280, button: 200 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-tight')).toBe('2'));
    // Its own words kept: the hook and button
    expect(ad(container).querySelector('[data-fill-cta]').textContent).toBe('Start a challenge');

    // A button that fits after the first step stops there
    vi.restoreAllMocks();
    measure({ width: 180, height: 280, button: (el) => (el.closest('[data-fill-tight]') ? 150 : 200) });
    const second = show();
    await waitFor(() => expect(ad(second.container).getAttribute('data-fill-tight')).toBe('1'));
  });

  it('tells analytics only which card was chosen, and calls `onOpen`', async () => {
    measure({ width: 560, height: 760 });
    const onOpen = vi.fn();
    const { container } = show({ onOpen });
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('column'));
    fireEvent.click(ad(container));
    expect(trackHouseCardChosen).toHaveBeenCalledWith('challenges');
    expect(onOpen).toHaveBeenCalledTimes(1);
  });

  it('is invisible until its box is measured, so it never shows a frame unfitted', () => {
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(() => ({ width: 0, height: 0, top: 0, left: 0, right: 0, bottom: 0, x: 0, y: 0 }));
    const { container } = show();
    expect(ad(container).className).toContain('invisible');
    expect(ad(container).hasAttribute('data-fill-layout')).toBe(false);
  });
});

describe('HouseCardTile filling a box with the challenges advert', () => {
  const draw = (props) =>
    render(
      <AuthContext.Provider value={{ user: null }}>
        <MemoryRouter>
          <HouseCardTile cardKey='challenges' href='/challenges' {...props} />
        </MemoryRouter>
      </AuthContext.Provider>,
    ).container.querySelector('a[data-house-card="challenges"]');

  it('draws it as a challenge’s ticket where it fills a box, and the navy banner where it doesn’t', () => {
    measure({ width: 560, height: 760 });
    const filled = draw({ fill: true, look: 'ticket' });
    expect(filled.className).toContain('challenge-fill');
    expect(filled.getAttribute('data-house-look')).toBe('challenge');
    expect(filled.querySelector('[data-fill-cta]').textContent).toBe('Start a challenge');
    const banner = draw({});
    expect(banner.className).not.toContain('challenge-fill');
    expect(banner.querySelector('[data-house-picture]')).not.toBeNull();
  });

  // 31 Dec 2026, the user, of its big mock-up: "just implement these two"
  it('is dealt into the boxes, a finished design', () => {
    expect(HOUSE_FILL_CARDS).toContain('challenges');
  });
});
