// The passport advert drawn as a page of the passport book, filling any box (31 Dec 2026, the
// user's wishes: every advert fits "any size the advert will appear in"; each set its own look):
// src/components/plans/HousePassportFill.jsx and src/utils/plans/housePassportFit.js
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HousePassportFill from '@/components/plans/HousePassportFill';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { AuthContext } from '@/auth/AuthContext';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS, HOUSE_FILL_CARDS } from '@/utils/plans/houseCards';
import { PASSPORT_DROPS, SPREAD_MIN, passportFrame, passportPictureMin, passportStampsFit } from '@/utils/plans/housePassportFit';
import { stampLook } from '@/utils/passport/passportBook';
import { STAMP_GEOMETRY } from '@/utils/passport/stampShapes';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));

const PAGE = HOUSE_CARDS.passport.passportPage;
const PASSPORT = {
  cardKey: 'passport',
  to: '/maps/m1/passport',
  label: 'From My Planet View: A passport stamp for every country. Your map fills a passport with a stamp for each place you’ve been. Open your passport',
  hook: HOUSE_CARDS.passport.hook,
  info: HOUSE_CARDS.passport.info,
  cta: HOUSE_CARDS.passport.cta,
  ...PAGE,
};

// jsdom lays nothing out: the box (and every part not given its own) is `width` × `height`, each
// face as wide as the box, the button `button` wide; `overflowing` says which faces' words don't
// fit, `sizeOf` gives a part another size, `headSpill` makes the running head wider than its page
function measure({ width, height, button = 150, overflowing = () => false, sizeOf = () => null, headSpill = false }) {
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
    const size = sizeOf(this) ?? (this.hasAttribute('data-fill-cta') ? { width: button, height: 36 } : { width, height });
    return { ...size, top: 0, left: 0, right: size.width, bottom: size.height, x: 0, y: 0 };
  });
  vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockImplementation(function scrollHeight() {
    return this.hasAttribute('data-fill-face') && overflowing(this) ? 999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockImplementation(function clientWidth() {
    return this.hasAttribute('data-fill-face') ? width : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'scrollWidth', 'get').mockImplementation(function scrollWidth() {
    return headSpill && this.parentElement?.hasAttribute('data-fill-head') ? 999 : 0;
  });
}

const show = (props = {}) =>
  render(
    <MemoryRouter>
      <HousePassportFill {...PASSPORT} {...props} />
    </MemoryRouter>,
  );
const ad = (container) => container.querySelector('a[data-house-card="passport"]');
const shaped = async (container, shape) => {
  await waitFor(() => expect(ad(container).getAttribute('data-fill-shape')).toBe(shape));
  return ad(container);
};

afterEach(() => {
  vi.restoreAllMocks();
  vi.clearAllMocks();
});

describe('HousePassportFill', () => {
  it('fills a tall box as one page of the passport: the running head, the hook, its status line, what it is, the stamps, the points, the button, the page number', async () => {
    measure({ width: 360, height: 640 });
    const { container } = show();
    const link = await shaped(container, 'page');
    expect(link.getAttribute('data-fill-layout')).toBe('column');
    expect(link.getAttribute('href')).toBe('/maps/m1/passport');
    expect(link.getAttribute('aria-label')).toBe(PASSPORT.label);
    expect(link.getAttribute('data-house-look')).toBe('passport');
    // Its own ground to the box's edges: the Business cover round the light paper, on a light or a dark page
    for (const cls of ['size-full', 'overflow-hidden', 'passport-fill', 'passport-business', 'poster-look', '[color-scheme:light]']) expect(link.className).toContain(cls);
    expect(link.querySelector(':scope > .passport-board')).not.toBeNull();
    expect(link.querySelector('.passport-pages').className).toContain('bg-paper-cream');
    expect(link.querySelector('[data-fill-head]').textContent).toBe('My Planet View · Passport');
    expect(link.querySelector('[data-fill-hook]').textContent).toBe('A passport stamp for every country');
    expect(link.querySelector('[data-fill-hook]').className).toContain('font-travel');
    expect(link.querySelector('[data-fill-note]').textContent).toBe('Free on every plan');
    expect(link.querySelector('[data-fill-info]').textContent).toBe(PASSPORT.info);
    expect(link.querySelectorAll('[data-fill-points] > span')).toHaveLength(4);
    expect(link.querySelector('[data-fill-cta]').textContent).toBe('Open your passport');
    expect(link.querySelector('[data-fill-cta]').className).toContain('btn-atlas');
    expect(link.querySelector('[data-fill-cta] svg')).not.toBeNull();
    expect(link.querySelector('[data-fill-foot]').textContent).toBe('13');
    expect(link.querySelector('.passport-fold')).toBeNull();
    // Japan's entry stamp and its three landmarks', as the book prints them
    const picture = link.querySelector('[data-fill-picture]');
    await waitFor(() => expect(picture.querySelectorAll('[data-stamp-kind="landmark"]')).toHaveLength(3));
    expect(picture.querySelectorAll('[data-stamp-kind="entry"]')).toHaveLength(1);
    expect(link.getAttribute('data-fill-dropped')).toBe('');
    expect(link.hasAttribute('data-fill-tight')).toBe(false);
  });

  it('opens the book on a wide box: the running head and page numbers either side of the fold, the words on the left, the stamps on the right', async () => {
    measure({ width: 980, height: 560 });
    const { container } = show();
    const link = await shaped(container, 'spread');
    expect(link.style.getPropertyValue('--fill-s')).toBe('1');
    expect([...link.querySelector('[data-fill-head]').children].map((el) => el.textContent)).toEqual(['My Planet View', 'Passport']);
    expect([...link.querySelector('[data-fill-foot]').children].map((el) => el.textContent)).toEqual(['12', '13']);
    expect(link.querySelector('.passport-fold')).not.toBeNull();
    expect(link.querySelector('.passport-pages').className).toContain('bg-[length:50%_100%]');
    const words = link.querySelector('[data-fill-face="words"]');
    expect(words.querySelector('[data-fill-cta]')).not.toBeNull();
    expect(words.querySelector('[data-fill-points]')).not.toBeNull();
    expect(words.querySelector('[data-fill-picture]')).toBeNull();
    expect(link.querySelector('[data-fill-picture]')).not.toBeNull();
  });

  it('opens the book on a phone on its side: the words on the left, the stamps and the button on the right, no points', async () => {
    measure({ width: 860, height: 300 });
    const { container } = show();
    const link = await shaped(container, 'strip');
    const side = link.querySelector('[data-fill-face="side"]');
    expect(side.querySelector('[data-fill-picture]')).not.toBeNull();
    expect(side.querySelector('[data-fill-cta]')).not.toBeNull();
    expect(link.querySelector('[data-fill-face="words"] [data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-points]')).toBeNull();
  });

  it('draws one list item as the open book, no running head: the entry stamp and the hook, then what it is and the button', async () => {
    measure({ width: 1198, height: 90 });
    const { container } = show();
    const link = await shaped(container, 'slim');
    expect(link.getAttribute('data-fill-layout')).toBe('slim');
    expect(link.querySelector('[data-fill-head]')).toBeNull();
    expect(link.querySelector('[data-fill-foot]')).toBeNull();
    expect(link.querySelector('.passport-fold')).not.toBeNull();
    const words = link.querySelector('[data-fill-face="words"]');
    // The entry stamp alone, in room twice as wide as the page is tall (90, less the cover's edge and the room round it)
    expect(words.style.gridTemplateColumns).toBe('116px minmax(0px, 1fr)');
    await waitFor(() => expect(words.querySelectorAll('[data-stamp-kind="entry"]')).toHaveLength(1));
    expect(words.querySelectorAll('[data-stamp-kind="landmark"]')).toHaveLength(0);
    const side = link.querySelector('[data-fill-face="side"]');
    expect(side.querySelector('[data-fill-info]')).not.toBeNull();
    expect(side.querySelector('[data-fill-cta]')).not.toBeNull();
    expect(side.className).toContain('grid-cols-[minmax(0,1fr)_auto]');
  });

  it('keeps a box too narrow to open to one page on its side: the words and button, the stamps beside them', async () => {
    measure({ width: 423, height: 257 });
    const { container } = show();
    const link = await shaped(container, 'leaf');
    expect(link.getAttribute('data-fill-layout')).toBe('row');
    expect(link.querySelector('.passport-fold')).toBeNull();
    expect(link.querySelector('[data-fill-head]').textContent).toBe('My Planet View · Passport');
    const words = link.querySelector('[data-fill-face="words"]');
    expect(words.querySelector('[data-fill-picture]')).not.toBeNull();
    expect(words.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('leaves parts out, least needed first, while the words overflow, keeping the hook and the button', async () => {
    measure({ width: 236, height: 602, overflowing: () => true });
    const { container } = show();
    const link = await shaped(container, 'page');
    await waitFor(() => expect(link.getAttribute('data-fill-dropped')).toBe(PASSPORT_DROPS.page.words.join(' ')));
    expect(PASSPORT_DROPS.page.words).toEqual(['points', 'foot', 'note', 'picture', 'info', 'head']);
    for (const part of ['[data-fill-points]', '[data-fill-foot]', '[data-fill-note]', '[data-fill-picture]', '[data-fill-info]', '[data-fill-head]']) expect(link.querySelector(part)).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('gives the stamps a page’s room down to the smallest a stamp reads at, so the words lose their parts first', async () => {
    measure({ width: 336, height: 310 });
    const { container } = show();
    const link = await shaped(container, 'page');
    const face = link.querySelector('[data-fill-face="words"]');
    expect(face.style.gridTemplateRows).toContain(`minmax(${passportPictureMin(0.62, 'column')}px, ${Math.round(340 * 0.62)}px)`);
  });

  it('leaves out only the overflowing page’s own parts in a list item: what it is goes under the button first, then goes', async () => {
    measure({ width: 846, height: 90, overflowing: (face) => face.dataset.fillFace === 'side' });
    const { container } = show();
    const link = await shaped(container, 'slim');
    await waitFor(() => expect(link.getAttribute('data-fill-dropped')).toBe('info'));
    expect(link.querySelector('[data-fill-note]')).not.toBeNull();
    expect(link.querySelector('[data-fill-picture]')).not.toBeNull();
    expect(link.querySelector('[data-fill-face="side"] [data-fill-cta]')).not.toBeNull();
  });

  it('puts a list item’s line of what it is under its button when beside it the words don’t fit', async () => {
    let stacked = false;
    measure({
      width: 846,
      height: 90,
      overflowing: (face) => {
        if (face.dataset.fillFace !== 'side') return false;
        stacked = face.className.includes('content-center-safe');
        return !stacked;
      },
    });
    const { container } = show();
    const link = await shaped(container, 'slim');
    await waitFor(() => expect(stacked).toBe(true));
    expect(link.getAttribute('data-fill-dropped')).toBe('');
    expect(link.querySelector('[data-fill-face="side"] [data-fill-info]')).not.toBeNull();
  });

  it('fits a button too wide for its room tighter, then tighter still', async () => {
    measure({ width: 180, height: 280, button: 999 });
    const { container } = show();
    const link = await shaped(container, 'page');
    await waitFor(() => expect(link.getAttribute('data-fill-tight')).toBe('2'));
  });

  it('keeps the button’s size where it fits', async () => {
    measure({ width: 560, height: 760, button: 200 });
    const { container } = show();
    const link = await shaped(container, 'page');
    expect(link.hasAttribute('data-fill-tight')).toBe(false);
  });

  it('shortens the running head to the name when it’s wider than its page', async () => {
    measure({ width: 225, height: 329, headSpill: true });
    const { container } = show();
    const link = await shaped(container, 'page');
    await waitFor(() => expect(link.querySelector('[data-fill-head]').textContent).toBe('My Planet View'));
  });

  it('leaves the stamps out where they’d be smaller than a stamp reads at', async () => {
    measure({ width: 980, height: 560, sizeOf: (el) => (el.hasAttribute('data-fill-picture') ? { width: 300, height: 40 } : null) });
    const { container } = show();
    const link = await shaped(container, 'spread');
    await waitFor(() => expect(link.querySelector('[data-fill-picture]')).toBeNull());
    expect(link.getAttribute('data-fill-dropped')).toBe('picture');
  });

  it('tells analytics only which card was chosen', async () => {
    measure({ width: 360, height: 640 });
    const onOpen = vi.fn();
    const { container } = show({ onOpen });
    fireEvent.click(await shaped(container, 'page'));
    expect(trackHouseCardChosen).toHaveBeenCalledWith('passport');
    expect(onOpen).toHaveBeenCalled();
  });

  it('is what HouseCardTile draws for the passport filling a box, not the ticket; not filling, the passport page stays', async () => {
    measure({ width: 360, height: 640 });
    const draw = (props) =>
      render(
        <AuthContext.Provider value={{ user: null }}>
          <MemoryRouter>
            <HouseCardTile cardKey='passport' href='/maps/m1/passport' {...props} />
          </MemoryRouter>
        </AuthContext.Provider>,
      ).container.querySelector('a[data-house-card="passport"]');
    const filled = draw({ fill: true });
    expect(filled.className).toContain('passport-fill');
    expect(filled.className).not.toContain('house-fill');
    await waitFor(() => expect(filled.getAttribute('data-fill-shape')).toBe('page'));
    const natural = draw({});
    expect(natural.getAttribute('data-house-look')).toBe('passport');
    expect(natural.className).not.toContain('passport-fill');
    // In the places sized to the boxes (31 Dec 2026, the user: "yes the looks work for me")
    expect(HOUSE_FILL_CARDS).toContain('passport');
  });
});

describe('passportFrame', () => {
  it('picks one page, the open book, one page on its side or a list item from the box', () => {
    const shape = (w, h) => passportFrame(w, h).shape;
    expect(shape(360, 640)).toBe('page');
    expect(shape(336, 310)).toBe('page');
    expect(shape(980, 560)).toBe('spread');
    expect(shape(659, 439)).toBe('spread');
    expect(shape(506, 309)).toBe('leaf');
    expect(shape(180, 135)).toBe('leaf');
    expect(shape(860, 300)).toBe('strip');
    expect(shape(640, 220)).toBe('strip');
    expect(shape(1198, 90)).toBe('slim');
    expect(shape(576, 122)).toBe('slim');
    expect(shape(SPREAD_MIN - 1, 100)).toBe('slimLeaf');
    expect(passportFrame(0, 300)).toBeNull();
  });
});

describe('passportStampsFit', () => {
  const turned = (width, height, degrees) => {
    const angle = (Math.abs(degrees) * Math.PI) / 180;
    return { width: width * Math.cos(angle) + height * Math.sin(angle), height: width * Math.sin(angle) + height * Math.cos(angle) };
  };
  // Each stamp's box turned as the book turns it, inside the whole, and the whole inside the room
  const inside = (fit, room) => {
    expect(fit.width).toBeLessThanOrEqual(room.width);
    expect(fit.height).toBeLessThanOrEqual(room.height);
    for (const item of fit.stamps) {
      const look = stampLook(item.kind === 'entry' ? item.key : item.stamp.landmarkId);
      const g = item.kind === 'entry' ? { width: 280, height: 150 } : STAMP_GEOMETRY[look.shape];
      const height = (item.width * g.height) / g.width;
      const box = turned(item.width, height, look.tilt);
      const middle = { x: item.left + item.width / 2, y: item.top + height / 2 };
      expect(middle.x - box.width / 2).toBeGreaterThanOrEqual(-0.5);
      expect(middle.y - box.height / 2).toBeGreaterThanOrEqual(-0.5);
      expect(middle.x + box.width / 2).toBeLessThanOrEqual(fit.width + 0.5);
      expect(middle.y + box.height / 2).toBeLessThanOrEqual(fit.height + 0.5);
    }
  };

  it('sets the four stamps out the way that draws them biggest, each turned box inside the room', () => {
    for (const room of [
      { width: 480, height: 340 },
      { width: 200, height: 260 },
      { width: 420, height: 90 },
      { width: 290, height: 130 },
    ]) {
      const fit = passportStampsFit(room.width, room.height, 'JP', PAGE.stamps);
      expect(fit.stamps).toHaveLength(4);
      inside(fit, room);
    }
    expect(passportStampsFit(480, 340, 'JP', PAGE.stamps).arrangement).toBe('stack');
    expect(passportStampsFit(200, 260, 'JP', PAGE.stamps).arrangement).toBe('tall');
    expect(passportStampsFit(420, 90, 'JP', PAGE.stamps).arrangement).toBe('row');
  });

  it('draws the entry stamp alone where the landmarks would be too small to read, or when asked', () => {
    const small = passportStampsFit(150, 90, 'JP', PAGE.stamps);
    expect(small.arrangement).toBe('entry');
    expect(small.stamps.map((item) => item.kind)).toEqual(['entry']);
    inside(small, { width: 150, height: 90 });
    expect(passportStampsFit(480, 340, 'JP', PAGE.stamps, { entryOnly: true }).arrangement).toBe('entry');
  });

  it('has nothing to set out with no room', () => {
    expect(passportStampsFit(0, 100, 'JP', PAGE.stamps)).toBeNull();
  });
});
