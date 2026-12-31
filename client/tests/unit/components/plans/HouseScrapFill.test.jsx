// Our scrapbook advert drawn as a page of the scrapbook's kraft journal, filling any box (31 Dec
// 2026, the user's wishes: each set of adverts its own look, and every advert fitting "any size the
// advert will appear in"): src/components/plans/HouseScrapFill.jsx
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseScrapFill from '@/components/plans/HouseScrapFill';
import { modelPlaces, SCRAP_DROPS, scrapPictureMin, scrapShows } from '@/utils/plans/houseScrapFit';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { AuthContext } from '@/auth/AuthContext';
import { HOUSE_CARDS, HOUSE_FILL_CARDS } from '@/utils/plans/houseCards';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));

const SCRAPBOOK = {
  cardKey: 'scrapbook',
  to: '/maps/m1/scrapbook',
  label: 'From My Planet View: A scrapbook of every landmark.',
  hook: HOUSE_CARDS.scrapbook.hook,
  info: HOUSE_CARDS.scrapbook.info,
  cta: HOUSE_CARDS.scrapbook.cta,
  ...HOUSE_CARDS.scrapbook.scrapFill(),
};

// jsdom lays nothing out: every part is the box's size unless `sizeOf` gives it another, and what
// overflows is said by the test (`overflowing`)
function measure({ width, height, overflowing = () => false, sizeOf = () => null }) {
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
    const size = sizeOf(this) ?? { width, height };
    return { ...size, top: 0, left: 0, right: size.width, bottom: size.height, x: 0, y: 0 };
  });
  vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockImplementation(function scrollHeight() {
    return overflowing(this) ? 999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockImplementation(function clientWidth() {
    return this.classList.contains('scrap-fill-pad') ? width : 0;
  });
}

const show = (card = SCRAPBOOK) =>
  render(
    <MemoryRouter>
      <HouseScrapFill {...card} />
    </MemoryRouter>,
  );
const ad = (container) => container.querySelector('a[data-house-card="scrapbook"]');
const face = (el) => el.classList.contains('scrap-fill-pad') && el.hasAttribute('data-fill-face');

afterEach(() => {
  vi.restoreAllMocks();
});

describe('HouseScrapFill', () => {
  it('fills a tall box as a column: the kraft page, its holes, the label, the hook, three models, the note card and the button', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('column'));
    const link = ad(container);
    expect(link.getAttribute('href')).toBe('/maps/m1/scrapbook');
    expect(link.getAttribute('aria-label')).toBe(SCRAPBOOK.label);
    expect(link.className).toContain('house-scrap');
    expect(link.className).toContain('size-full');
    expect(link.getAttribute('data-house-look')).toBe('scrap');
    expect(link.getAttribute('data-scrap-design')).toBe('journal');
    expect(link.style.getPropertyValue('--fill-s')).toBe('1');
    expect(link.querySelectorAll('.scrap-rings .scrap-ring')).toHaveLength(3);
    expect(link.querySelector('[data-fill-kicker]').textContent).toBe('From My Planet View');
    expect(link.querySelector('[data-fill-hook]').textContent).toBe('A scrapbook of every landmark');
    expect(link.querySelectorAll('[data-fill-picture] img.scrap-model')).toHaveLength(3);
    const note = link.querySelector('[data-fill-note]');
    expect(note.textContent).toContain('Good to know');
    expect(note.querySelector('[data-fill-info]').textContent).toBe(SCRAPBOOK.info);
    expect(note.querySelectorAll('[data-fill-points] > span')).toHaveLength(3);
    expect([...note.querySelectorAll('.scrap-fill-dt')].map((el) => el.textContent)).toEqual(['Books', 'Landmarks', 'Price']);
    expect(note.textContent).toContain('Free on every plan');
    const button = link.querySelector('[data-fill-cta]');
    expect(button.className).toContain('btn-atlas');
    expect(button.textContent).toBe('Open your scrapbook');
    expect(button.querySelector('svg')).not.toBeNull();
    expect(link.getAttribute('data-fill-level')).toBe('0');
  });

  it('fills a wide box as a row, the three models beside the words', async () => {
    measure({ width: 980, height: 560 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('row'));
    const link = ad(container);
    expect(link.querySelectorAll('[data-fill-picture] img')).toHaveLength(3);
    expect(link.querySelector('[data-fill-points]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('fills a phone on its side as a strip: one model, the hook over the button, the note card beside them without its points', async () => {
    measure({ width: 860, height: 300 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('strip'));
    const link = ad(container);
    expect(link.querySelectorAll('[data-fill-picture] img')).toHaveLength(1);
    expect(link.querySelector('[data-fill-note] [data-fill-info]')).not.toBeNull();
    expect(link.querySelector('[data-fill-points]')).toBeNull();
  });

  it('fills one list item as a slim one: one model, the hook over what it is, the button, no holes and no note card', async () => {
    measure({ width: 1198, height: 90 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('slim'));
    const link = ad(container);
    expect(link.querySelectorAll('[data-fill-picture] img')).toHaveLength(1);
    expect(link.querySelector('.scrap-rings')).toBeNull();
    expect(link.querySelector('[data-fill-note]')).toBeNull();
    expect(link.querySelector('[data-fill-info]').textContent).toBe(SCRAPBOOK.info);
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('leaves parts out, least needed first, while the words overflow, keeping the hook and the button, then the models', async () => {
    measure({ width: 236, height: 602, overflowing: face });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe('4'));
    const link = ad(container);
    for (const part of ['[data-fill-points]', '[data-fill-kicker]', '[data-fill-facts]', '[data-fill-info]', '[data-fill-note]']) expect(link.querySelector(part)).toBeNull();
    expect(link.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(link.querySelector('[data-fill-cta]')).not.toBeNull();
    await waitFor(() => expect(link.querySelector('[data-fill-picture]')).toBeNull());
  });

  it('gives the models the points\' room when they would be smaller than a stamp, then leaves them out, keeping the words', async () => {
    measure({ width: 360, height: 640, sizeOf: (el) => (el.hasAttribute('data-fill-picture') ? { width: 300, height: 40 } : null) });
    const { container } = show();
    const link = await waitFor(() => {
      const found = ad(container);
      expect(found.querySelector('[data-fill-picture]')).toBeNull();
      return found;
    });
    expect(link.getAttribute('data-fill-level')).toBe('1');
    expect(link.querySelector('[data-fill-points]')).toBeNull();
    expect(link.querySelector('[data-fill-info]')).not.toBeNull();
    expect(link.querySelector('[data-fill-facts]')).not.toBeNull();
  });

  it('takes the tight fit when the button is wider than its room, and puts its words on two lines if it still is', async () => {
    measure({ width: 180, height: 280, sizeOf: (el) => (el.hasAttribute('data-fill-cta') ? { width: 400, height: 40 } : null) });
    const { container } = show();
    await waitFor(() => expect(ad(container).hasAttribute('data-fill-wrap')).toBe(true));
    expect(ad(container).hasAttribute('data-fill-tight')).toBe(true);
  });

  it('keeps the button on one line when the tight fit is enough', async () => {
    // Tight, the button is narrower than its room
    measure({ width: 180, height: 280, sizeOf: (el) => (el.hasAttribute('data-fill-cta') ? { width: el.closest('[data-fill-tight]') ? 150 : 400, height: 40 } : null) });
    const { container } = show();
    await waitFor(() => expect(ad(container).hasAttribute('data-fill-tight')).toBe(true));
    expect(ad(container).hasAttribute('data-fill-wrap')).toBe(false);
  });
});

describe('the scrapbook advert\'s rules', () => {
  it('leaves out the points first and never the hook or the button', () => {
    expect(SCRAP_DROPS.column[0]).toBe('points');
    for (const drops of Object.values(SCRAP_DROPS)) {
      expect(drops).not.toContain('hook');
      expect(drops).not.toContain('cta');
    }
    expect(scrapShows('column', 0, 'points')).toBe(true);
    expect(scrapShows('column', 1, 'points')).toBe(false);
    expect(scrapShows('column', 1, 'info')).toBe(true);
    expect(scrapShows('slim', 2, 'info')).toBe(false);
  });

  it('places the middle model in front, the other two either side tucked under it, all inside the group', () => {
    const { aspect, places } = modelPlaces([
      { src: 'a', aspect: 1.5 },
      { src: 'b', aspect: 1 },
      { src: 'c', aspect: 1 },
    ]);
    expect(places.map((place) => place.model.src)).toEqual(['b', 'a', 'c']);
    expect(places[1].front).toBe(true);
    expect(places[0].x).toBe(0);
    expect(places[2].x + places[2].width).toBeCloseTo(1);
    expect(places[1].x).toBeLessThan(places[0].width);
    expect(aspect).toBeGreaterThan(1.5);
    expect(modelPlaces([{ src: 'a', aspect: 1.5 }]).aspect).toBeCloseTo(1.5);
  });

  it('wants the models at least a stamp\'s size, a list photo\'s in a slim one', () => {
    expect(scrapPictureMin(1)).toBe(96);
    expect(scrapPictureMin(0.62)).toBe(60);
    expect(scrapPictureMin(1, 'slim')).toBe(44);
  });
});

describe('HouseCardTile and the scrapbook advert', () => {
  const draw = (props) =>
    render(
      <AuthContext.Provider value={{ user: null }}>
        <MemoryRouter>
          <HouseCardTile cardKey='scrapbook' href='/maps/m1/scrapbook' {...props} />
        </MemoryRouter>
      </AuthContext.Provider>,
    );

  it('draws the scrapbook page filling its box, in the words for who is looking', () => {
    const link = draw({ fill: true, look: 'ticket', audience: 'visitor' }).container.querySelector('a[data-house-card="scrapbook"]');
    expect(link.className).toContain('house-scrap');
    expect(link.querySelector('[data-fill-cta]').textContent).toBe('Make your free map');
  });

  it('keeps its own look when not filling a box, and is dealt into the places sized to the boxes', () => {
    const link = draw().container.querySelector('a[data-house-card="scrapbook"]');
    expect(link.className).not.toContain('house-scrap');
    expect(HOUSE_FILL_CARDS).toContain('scrapbook');
  });
});
